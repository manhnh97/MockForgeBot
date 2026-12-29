// Package iban builds format-valid International Bank Account Numbers.
//
// Values are test fixtures. They are not accounts and must not be sent to a
// payment network. The BBAN layout comes from github.com/jbub/banking.
// A country missing from that registry is unsupported.
package iban

import (
	"math/rand/v2"
	"strings"

	"github.com/jbub/banking/bban"
	"github.com/jbub/banking/country"
	"github.com/jbub/banking/iban"
)

// ErrUnsupported is returned when the registry has no BBAN layout.
type ErrUnsupported struct{ ISO string }

func (e ErrUnsupported) Error() string { return "unsupported country for IBAN: " + e.ISO }

// Generate returns a compact IBAN whose check digits pass mod-97.
func Generate(rng *rand.Rand, iso string) (string, error) {
	iso = strings.ToUpper(strings.TrimSpace(iso))
	structure, ok := country.GetBbanStructure(iso)
	if !ok || structure.Length() == 0 {
		return "", ErrUnsupported{ISO: iso}
	}
	for attempt := 0; attempt < 40; attempt++ {
		body := randomBBAN(rng, structure)
		number := iso + "00" + body
		check := mod97Check(number)
		candidate := iso + check + body
		if iban.Validate(candidate) == nil {
			return candidate, nil
		}
	}
	return "", ErrUnsupported{ISO: iso}
}

func randomBBAN(rng *rand.Rand, structure bban.Structure) string {
	var b strings.Builder
	for _, part := range structure.Parts() {
		chunk := make([]byte, part.Length)
		for i := range chunk {
			chunk[i] = byte('0' + rng.IntN(10))
		}
		if !part.Validate(string(chunk)) {
			for i := range chunk {
				chunk[i] = byte('A' + rng.IntN(26))
			}
		}
		if !part.Validate(string(chunk)) {
			for i := range chunk {
				chunk[i] = '0'
			}
		}
		b.Write(chunk)
	}
	return b.String()
}

// mod97Check is the ISO 13616 check, computed as 98 - (BBAN+country+00) mod 97.
func mod97Check(number string) string {
	rearranged := number[4:] + number[:4]
	var total int
	for _, r := range rearranged {
		switch {
		case r >= '0' && r <= '9':
			total = (total*10 + int(r-'0')) % 97
		case r >= 'A' && r <= 'Z':
			n := int(r-'A') + 10
			total = (total*10 + n/10) % 97
			total = (total*10 + n%10) % 97
		}
	}
	check := 98 - total
	return string([]byte{byte('0' + check/10), byte('0' + check%10)})
}
