// Package bin holds the in-memory BIN prefix index.
//
// Rows come from the existing CSV and, when MongoDB is reachable, from the
// bins collection. A document replaces the CSV row for the same prefix.
// Lookup after startup is the map only. Issuer phone numbers and URLs are
// not stored: the API does not serve them.
//
// Document shape in the bins collection (extra fields are ignored):
//
//	{
//	  "bin": "457173",
//	  "type": "DEBIT",
//	  "network": "VISA",
//	  "bank": "VESTJYSK BANK A/S",
//	  "country": "Denmark",
//	  "country_code": "DK"
//	}
//
// "bin_prefix" is accepted as an alias of "bin". updated_at, when present
// and a BSON datetime, is returned as updated_at. Phone and URL fields are
// never decoded.
package bin

import (
	"bufio"
	"context"
	"encoding/csv"
	"errors"
	"fmt"
	"io"
	"os"
	"strings"
	"time"

	"go.mongodb.org/mongo-driver/v2/bson"
	"go.mongodb.org/mongo-driver/v2/mongo"
	"go.mongodb.org/mongo-driver/v2/mongo/options"
)

// Info is the subset of a BIN row the HTTP API returns.
type Info struct {
	Type        string
	Network     string
	Bank        string
	Country     string
	CountryCode string
	UpdatedAt   *time.Time
}

// Index is a read-only prefix map after Load returns.
type Index struct {
	byPrefix map[string]Info
}

// Len is the number of loaded prefixes.
func (idx *Index) Len() int {
	if idx == nil {
		return 0
	}
	return len(idx.byPrefix)
}

// Lookup returns the row for a 6-digit prefix.
func (idx *Index) Lookup(prefix string) (Info, bool) {
	if idx == nil {
		return Info{}, false
	}
	info, ok := idx.byPrefix[prefix]
	return info, ok
}

// LoadCSV reads the BIN list. The first row is a header.
// Columns used: BIN, Brand, Type, Issuer, isoCode2, CountryName.
func LoadCSV(path string) (*Index, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, fmt.Errorf("open bin csv: %w", err)
	}
	defer f.Close()
	return LoadCSVReader(f)
}

// LoadCSVReader parses a BIN CSV from r. Tests use it with a small fixture.
func LoadCSVReader(r io.Reader) (*Index, error) {
	cr := csv.NewReader(bufio.NewReaderSize(r, 1<<20))
	cr.ReuseRecord = true
	header, err := cr.Read()
	if err != nil {
		return nil, fmt.Errorf("read bin csv header: %w", err)
	}
	col := map[string]int{}
	for i, name := range header {
		col[strings.ToLower(strings.TrimSpace(name))] = i
	}
	need := []string{"bin", "brand", "type", "issuer", "isocode2", "countryname"}
	for _, name := range need {
		if _, ok := col[name]; !ok {
			return nil, fmt.Errorf("bin csv missing column %s", name)
		}
	}
	idx := &Index{byPrefix: make(map[string]Info, 400_000)}
	for {
		rec, err := cr.Read()
		if errors.Is(err, io.EOF) {
			break
		}
		if err != nil {
			return nil, fmt.Errorf("read bin csv: %w", err)
		}
		prefix := digits6(field(rec, col["bin"]))
		if prefix == "" {
			continue
		}
		idx.byPrefix[prefix] = Info{
			Type:        strings.TrimSpace(field(rec, col["type"])),
			Network:     strings.TrimSpace(field(rec, col["brand"])),
			Bank:        strings.TrimSpace(field(rec, col["issuer"])),
			Country:     strings.TrimSpace(field(rec, col["countryname"])),
			CountryCode: strings.ToUpper(strings.TrimSpace(field(rec, col["isocode2"]))),
		}
	}
	return idx, nil
}

func field(rec []string, i int) string {
	if i < 0 || i >= len(rec) {
		return ""
	}
	return rec[i]
}

func digits6(raw string) string {
	var b strings.Builder
	for _, r := range raw {
		if r >= '0' && r <= '9' {
			b.WriteRune(r)
			if b.Len() == 6 {
				break
			}
		}
	}
	if b.Len() != 6 {
		return ""
	}
	return b.String()
}

// document is one bins-collection override. Issuer phone and URL are not fields.
type document struct {
	Bin         string     `bson:"bin"`
	BinPrefix   string     `bson:"bin_prefix"`
	Type        string     `bson:"type"`
	Network     string     `bson:"network"`
	Bank        string     `bson:"bank"`
	Country     string     `bson:"country"`
	CountryCode string     `bson:"country_code"`
	UpdatedAt   *time.Time `bson:"updated_at"`
}

// ApplyDocuments replaces CSV rows with the given override documents.
// A document whose prefix is not six digits is skipped. This is the path
// tests use, and the path ApplyMongo uses after it has read the collection.
func (idx *Index) ApplyDocuments(docs []document) error {
	if idx == nil {
		return fmt.Errorf("nil bin index")
	}
	if idx.byPrefix == nil {
		idx.byPrefix = map[string]Info{}
	}
	for _, doc := range docs {
		prefix := digits6(doc.Bin)
		if prefix == "" {
			prefix = digits6(doc.BinPrefix)
		}
		if prefix == "" {
			continue
		}
		idx.byPrefix[prefix] = Info{
			Type:        doc.Type,
			Network:     doc.Network,
			Bank:        doc.Bank,
			Country:     doc.Country,
			CountryCode: strings.ToUpper(strings.TrimSpace(doc.CountryCode)),
			UpdatedAt:   doc.UpdatedAt,
		}
	}
	return nil
}

// ApplyMongo connects, reads the bins collection once, and applies those
// documents onto the CSV index. The URI is not included in returned errors.
// An empty collection is success. Callers must not invoke this per request.
func (idx *Index) ApplyMongo(ctx context.Context, uri, database, collection string) error {
	if idx == nil {
		return fmt.Errorf("nil bin index")
	}
	if strings.TrimSpace(uri) == "" {
		return fmt.Errorf("mongodb uri is empty")
	}
	if database == "" {
		database = "mockforge"
	}
	if collection == "" {
		collection = "bins"
	}
	opts := options.Client().ApplyURI(uri).SetServerSelectionTimeout(2 * time.Second)
	client, err := mongo.Connect(opts)
	if err != nil {
		return fmt.Errorf("connect mongodb: %w", scrub(err))
	}
	defer func() {
		dctx, cancel := context.WithTimeout(context.Background(), time.Second)
		defer cancel()
		_ = client.Disconnect(dctx)
	}()
	if err := client.Ping(ctx, nil); err != nil {
		return fmt.Errorf("ping mongodb: %w", scrub(err))
	}
	cursor, err := client.Database(database).Collection(collection).Find(ctx, bson.D{})
	if err != nil {
		return fmt.Errorf("find bins: %w", scrub(err))
	}
	defer cursor.Close(ctx)
	var docs []document
	if err := cursor.All(ctx, &docs); err != nil {
		return fmt.Errorf("decode bins: %w", scrub(err))
	}
	return idx.ApplyDocuments(docs)
}

// scrub drops URL userinfo so a driver error cannot carry a password.
func scrub(err error) error {
	if err == nil {
		return nil
	}
	msg := err.Error()
	if i := strings.Index(msg, "://"); i >= 0 {
		rest := msg[i+3:]
		if at := strings.Index(rest, "@"); at >= 0 {
			msg = msg[:i+3] + "***@" + rest[at+1:]
		}
	}
	return errors.New(msg)
}
