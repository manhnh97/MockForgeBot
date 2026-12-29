package main

import (
	"context"
	"fmt"
	"math/rand/v2"
	"strings"
	"time"

	"github.com/manhnh97/MockForgeBot/internal/country"
	"github.com/manhnh97/MockForgeBot/internal/iban"
	"github.com/manhnh97/MockForgeBot/internal/profile"
)

// profiles adapts the shared catalog to the bot's display-text interface.
type profiles struct{ catalog *profile.Catalog }

func (p profiles) Profile(_ context.Context, code string) (string, error) {
	if p.catalog == nil {
		return "", fmt.Errorf("profile catalog unavailable")
	}
	rng := rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	generated, err := p.catalog.Generate(code, rng, time.Now())
	if err != nil {
		return "", err
	}
	return fmt.Sprintf("Country: %s (%s)\nName: %s\nGender: %s\nBirthday: %s\nPhone: %s\nAddress: %s\nCity: %s\nRegion: %s\nPostal: %s",
		generated.CountryName, generated.CountryISO, generated.FullName, generated.Gender, generated.Birthday,
		generated.Phone, generated.StreetAddress, generated.City, generated.StateOrRegion, generated.PostalCode), nil
}

// ibans adapts the shared IBAN generator.
type ibans struct{}

func (ibans) IBANs(_ context.Context, code string, count int) ([]string, error) {
	rng := rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	out := make([]string, 0, count)
	for range count {
		number, err := iban.Generate(rng, code)
		if err != nil {
			return nil, err
		}
		out = append(out, number)
	}
	return out, nil
}

// countries adapts the shared country search.
type countries struct{}

func (countries) Country(_ context.Context, term string) (string, error) {
	hits, ok := country.Search(term)
	if !ok {
		return "", fmt.Errorf("country not found")
	}
	lines := make([]string, 0, len(hits))
	for _, hit := range hits {
		lines = append(lines, fmt.Sprintf("%s %s (%s)", hit.Flag, hit.Name, hit.ISO))
	}
	return strings.Join(lines, "\n"), nil
}
