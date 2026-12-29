// Package profile builds fake identity fixtures for fit tests.
//
// Profiles are not real people. Card numbers are not produced here. Eighty-six
// countries use the tables extracted from the Python generators. Every other
// ISO code, including SB, uses the generic filler. The RNG is an argument so
// two requests never share one.
package profile

import (
	_ "embed"
	"encoding/json"
	"fmt"
	"math/rand/v2"
	"strings"
	"time"

	"github.com/brianvoe/gofakeit/v7"
	"github.com/manhnh97/MockForgeBot/internal/country"
	"github.com/nyaruka/phonenumbers"
)

//go:embed data/dedicated.json
var dedicatedJSON []byte

// Profile is the ten-field contract the Python API returns.
type Profile struct {
	CountryISO    string `json:"country_iso_code"`
	CountryName   string `json:"country_name"`
	FullName      string `json:"full_name"`
	City          string `json:"city"`
	StateOrRegion string `json:"state_or_region"`
	Gender        string `json:"gender"`
	Birthday      string `json:"birthday"`
	Phone         string `json:"phone"`
	StreetAddress string `json:"street_address"`
	PostalCode    string `json:"postal_code"`
}

type place struct {
	Region string `json:"region"`
	City   string `json:"city"`
	Street string `json:"street"`
	Postal any    `json:"postal"`
}

type table struct {
	Names  map[string][]string `json:"names"`
	Places []place             `json:"places"`
}

// Catalog is the dedicated country tables. SB is not in it.
type Catalog struct {
	tables map[string]table
}

// Load reads the embedded dedicated tables. SB is dropped even if present.
func Load() (*Catalog, error) {
	raw := map[string]table{}
	if err := json.Unmarshal(dedicatedJSON, &raw); err != nil {
		return nil, err
	}
	delete(raw, "SB")
	return &Catalog{tables: raw}, nil
}

// HasDedicated reports a country with its own table. SB is never dedicated.
func (c *Catalog) HasDedicated(iso string) bool {
	iso = country.Normalize(iso)
	if iso == "SB" {
		return false
	}
	_, ok := c.tables[iso]
	return ok
}

// Generate builds one profile. An unknown or SB code uses the generic filler.
func (c *Catalog) Generate(iso string, rng *rand.Rand, today time.Time) (Profile, error) {
	iso = country.Normalize(iso)
	if !country.ValidISO(iso) {
		return Profile{}, fmt.Errorf("unknown country %s", iso)
	}
	if rng == nil {
		rng = rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	}
	if today.IsZero() {
		today = time.Now()
	}
	if table, ok := c.tables[iso]; ok && iso != "SB" {
		return dedicated(iso, table, rng, today), nil
	}
	return generic(iso, rng, today), nil
}

func dedicated(iso string, table table, rng *rand.Rand, today time.Time) Profile {
	gender := "male"
	if rng.IntN(2) == 1 {
		gender = "female"
	}
	first := pick(rng, table.Names[gender])
	if first == "" {
		first = pick(rng, table.Names["male"])
	}
	last := pick(rng, table.Names["last"])
	if last == "" {
		last = pick(rng, table.Names["family"])
	}
	name := strings.TrimSpace(first + " " + last)
	if name == "" {
		name = fallbackName(rng, gender)
	}
	p := Profile{
		CountryISO:  iso,
		CountryName: country.Name(iso),
		FullName:    name,
		Gender:      gender,
		Birthday:    birthday(rng, today),
		Phone:       phone(rng, iso),
	}
	if len(table.Places) == 0 {
		fillAddress(&p, rng, iso)
		return p
	}
	row := table.Places[rng.IntN(len(table.Places))]
	p.City = row.City
	p.StateOrRegion = row.Region
	street := row.Street
	if street == "" {
		street = "Main"
	}
	p.StreetAddress = fmt.Sprintf("%d %s", 1+rng.IntN(220), street)
	p.PostalCode = postal(rng, row.Postal, iso)
	return p
}

func generic(iso string, rng *rand.Rand, today time.Time) Profile {
	gender := "male"
	if rng.IntN(2) == 1 {
		gender = "female"
	}
	p := Profile{
		CountryISO:  iso,
		CountryName: country.Name(iso),
		FullName:    fallbackName(rng, gender),
		Gender:      gender,
		Birthday:    birthday(rng, today),
		Phone:       phone(rng, iso),
	}
	fillAddress(&p, rng, iso)
	return p
}

func fillAddress(p *Profile, rng *rand.Rand, iso string) {
	f := gofakeit.NewFaker(rand.NewPCG(rng.Uint64(), rng.Uint64()), true)
	p.City = f.City()
	p.StateOrRegion = f.State()
	p.StreetAddress = f.Street()
	if p.PostalCode == "" {
		p.PostalCode = postal(rng, nil, iso)
	}
}

func fallbackName(rng *rand.Rand, gender string) string {
	f := gofakeit.NewFaker(rand.NewPCG(rng.Uint64(), rng.Uint64()), true)
	if gender == "female" {
		return f.Name()
	}
	return f.Name()
}

func pick(rng *rand.Rand, values []string) string {
	if len(values) == 0 {
		return ""
	}
	return values[rng.IntN(len(values))]
}

func birthday(rng *rand.Rand, today time.Time) string {
	age := 25 + rng.IntN(41)
	day := today.AddDate(-age, -rng.IntN(12), -rng.IntN(28))
	return day.Format("2006-01-02")
}

func phone(rng *rand.Rand, iso string) string {
	example := phonenumbers.GetExampleNumber(iso)
	if example == nil {
		return fmt.Sprintf("+%d%d", 1+rng.IntN(9), 100000000+rng.IntN(900000000))
	}
	national := phonenumbers.GetNationalSignificantNumber(example)
	digits := []rune(national)
	for i := range digits {
		if i < 3 {
			continue
		}
		digits[i] = rune('0' + rng.IntN(10))
	}
	parsed, err := phonenumbers.Parse(string(digits), iso)
	if err != nil || !phonenumbers.IsValidNumber(parsed) {
		return phonenumbers.Format(example, phonenumbers.INTERNATIONAL)
	}
	return phonenumbers.Format(parsed, phonenumbers.INTERNATIONAL)
}

func postal(rng *rand.Rand, value any, iso string) string {
	switch v := value.(type) {
	case nil:
		return digits(rng, 5)
	case float64:
		return formatPostal(int(v), iso)
	case string:
		if v == "" {
			return digits(rng, 5)
		}
		return v
	case []any:
		if len(v) == 0 {
			return digits(rng, 5)
		}
		if pair, ok := v[0].([]any); ok && len(pair) == 2 {
			lo, lok := num(pair[0])
			hi, hok := num(pair[1])
			if lok && hok && hi >= lo {
				return formatPostal(lo+rng.IntN(hi-lo+1), iso)
			}
		}
		if _, ok := num(v[0]); ok {
			n, _ := num(v[rng.IntN(len(v))])
			return formatPostal(n, iso)
		}
	}
	return digits(rng, 5)
}

func formatPostal(n int, iso string) string {
	width := 5
	switch iso {
	case "LU", "AT", "BE", "CH", "DK", "NO", "HU", "SI", "LI":
		width = 4
	}
	if n > 99999 {
		width = 6
	} else if n > 0 && n < 1000 {
		width = 4
	}
	return fmt.Sprintf("%0*d", width, n)
}

func num(v any) (int, bool) {
	switch n := v.(type) {
	case float64:
		return int(n), true
	case int:
		return n, true
	default:
		return 0, false
	}
}

func digits(rng *rand.Rand, n int) string {
	b := make([]byte, n)
	for i := range b {
		b[i] = byte('0' + rng.IntN(10))
	}
	return string(b)
}
