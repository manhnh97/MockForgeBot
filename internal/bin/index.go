// Package bin holds the in-memory BIN prefix index.
//
// Rows come from the existing CSV and, when Postgres is reachable, from
// bin_info. A database row replaces the CSV row for the same prefix.
// Issuer phone numbers and URLs are not stored: the API does not serve them.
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

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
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

// ApplyDB loads bin_info and lets each row override the CSV prefix.
// A missing table is not an error: the CSV index is left unchanged.
// The DSN is never logged by this function.
func (idx *Index) ApplyDB(ctx context.Context, dsn string) error {
	if idx == nil {
		return fmt.Errorf("nil bin index")
	}
	conn, err := pgx.Connect(ctx, dsn)
	if err != nil {
		return fmt.Errorf("connect postgres: %w", scrub(err))
	}
	defer conn.Close(ctx)

	rows, err := conn.Query(ctx, `
		SELECT bin_prefix, type, network, bank, country, country_code, updated_at
		FROM bin_info`)
	if err != nil {
		if isUndefinedTable(err) {
			return nil
		}
		return fmt.Errorf("query bin_info: %w", scrub(err))
	}
	defer rows.Close()

	for rows.Next() {
		var prefix, typ, network, bank, country, code string
		var updated *time.Time
		if err := rows.Scan(&prefix, &typ, &network, &bank, &country, &code, &updated); err != nil {
			return fmt.Errorf("scan bin_info: %w", err)
		}
		prefix = digits6(prefix)
		if prefix == "" {
			continue
		}
		idx.byPrefix[prefix] = Info{
			Type:        typ,
			Network:     network,
			Bank:        bank,
			Country:     country,
			CountryCode: strings.ToUpper(strings.TrimSpace(code)),
			UpdatedAt:   updated,
		}
	}
	if err := rows.Err(); err != nil {
		return fmt.Errorf("read bin_info: %w", scrub(err))
	}
	return nil
}

func isUndefinedTable(err error) bool {
	var pgErr *pgconn.PgError
	if errors.As(err, &pgErr) && pgErr.Code == "42P01" {
		return true
	}
	msg := strings.ToLower(err.Error())
	return strings.Contains(msg, "42p01") || strings.Contains(msg, "does not exist")
}

// scrub drops anything that looks like a URL userinfo, so a wrapped
// driver error cannot carry a password into a log line.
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
