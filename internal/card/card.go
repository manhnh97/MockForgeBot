// Package card builds format-valid test card numbers.
//
// The numbers pass the Luhn check and follow the BIN|MM|YYYY|CVV pattern
// language used by the API. They are fixtures for fit-testing other
// projects. They are not for live payments, and this package does not
// talk to a gateway, an issuer, or an account.
package card

import (
	"fmt"
	"math/rand/v2"
	"strconv"
	"strings"
	"time"
	"unicode"
)

const (
	// PANLength is the fixed primary-account length this API returns.
	PANLength = 16
	// BodyLength is the PAN without the Luhn digit.
	BodyLength = 15
	// BINLength is the prefix stored on each generated card.
	BINLength = 6

	minQuantity = 1
	maxQuantity = 1000
)

// Card is one generated fixture.
type Card struct {
	PAN         string
	ExpiryMonth string
	ExpiryYear  string
	CVV         string
	BIN         string
}

// Batch is the result of one generation call.
type Batch struct {
	Cards     []Card
	BinPrefix string // set for a single pattern
	Bins      []string
	Multi     bool
}

// CheckDigit returns the Luhn digit for a digit string that does not yet
// include it. The walk matches the Python helper: from the right, the
// rightmost body digit is doubled.
func CheckDigit(body string) (string, error) {
	digits := onlyDigits(body)
	if digits == "" {
		return "", fmt.Errorf("card body has no digits")
	}
	total := 0
	for i, ch := range reverse(digits) {
		d := int(ch - '0')
		if i%2 == 0 {
			d *= 2
			if d > 9 {
				d -= 9
			}
		}
		total += d
	}
	return strconv.Itoa((10 - (total % 10)) % 10), nil
}

// Valid reports whether pan passes the Luhn checksum.
// Spaces and hyphens are ignored, matching the Python validator.
func Valid(pan string) bool {
	digits := onlyDigits(pan)
	if digits == "" {
		return false
	}
	total := 0
	for i, ch := range reverse(digits) {
		d := int(ch - '0')
		if i%2 == 1 {
			d *= 2
			if d > 9 {
				d -= 9
			}
		}
		total += d
	}
	return total%10 == 0
}

// Generate builds count Luhn-valid 16-digit numbers from binPattern.
// Digits are kept, x and X become random digits, and every other character
// is skipped. The pattern contributes at most 15 digits; the rest of the
// body is random, and position 16 is always the check digit.
func Generate(binPattern string, count int, rng *rand.Rand) ([]string, error) {
	if count < 0 {
		return nil, fmt.Errorf("negative card count")
	}
	if rng == nil {
		rng = rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	}
	pattern := binPattern
	if len(pattern) > PANLength {
		pattern = pattern[:PANLength]
	}
	out := make([]string, 0, count)
	for range count {
		body := make([]byte, 0, BodyLength)
		for i := 0; i < len(pattern) && len(body) < BodyLength; i++ {
			ch := pattern[i]
			switch {
			case ch == 'x' || ch == 'X':
				body = append(body, byte('0'+rng.IntN(10)))
			case ch >= '0' && ch <= '9':
				body = append(body, ch)
			}
		}
		for len(body) < BodyLength {
			body = append(body, byte('0'+rng.IntN(10)))
		}
		check, err := CheckDigit(string(body))
		if err != nil {
			return nil, err
		}
		out = append(out, string(body)+check)
	}
	return out, nil
}

// Request is the JSON body of POST /api/v1/gen.
type Request struct {
	Bin      *string
	Bins     []string
	Pattern  *string
	Quantity *int
	Now      time.Time
	RNG      *rand.Rand
}

// FromRequest applies the Python /gen rules and returns the cards.
func FromRequest(req Request) (Batch, error) {
	qty := 10
	if req.Quantity != nil {
		qty = *req.Quantity
	}
	if qty < minQuantity || qty > maxQuantity {
		return Batch{}, fmt.Errorf("quantity must be between %d and %d", minQuantity, maxQuantity)
	}
	rng := req.RNG
	if rng == nil {
		rng = rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	}
	now := req.Now
	if now.IsZero() {
		now = time.Now()
	}

	if len(req.Bins) > 0 {
		return fromBins(req.Bins, qty, rng, now)
	}
	if req.Bin == nil || strings.TrimSpace(*req.Bin) == "" {
		return Batch{}, errMissingBIN
	}
	return fromSingle(strings.TrimSpace(*req.Bin), req.Pattern, qty, rng, now)
}

// MissingBIN reports whether err is the "no bin and no bins" failure.
func MissingBIN(err error) bool {
	return err == errMissingBIN
}

var errMissingBIN = fmt.Errorf("either 'bin' or 'bins' must be provided")

func fromBins(bins []string, qty int, rng *rand.Rand, now time.Time) (Batch, error) {
	var pans []string
	for _, raw := range bins {
		input := strings.TrimSpace(raw)
		if input == "" || !isDigitsAndX(input) {
			continue
		}
		if !isBINOnly(input) && !isCardPattern(input) {
			continue
		}
		cards, err := Generate(padPattern(input), qty, rng)
		if err != nil {
			return Batch{}, err
		}
		pans = append(pans, cards...)
	}
	if len(pans) == 0 {
		return Batch{}, fmt.Errorf("no valid BINs found")
	}
	out := make([]Card, 0, len(pans))
	binSet := []string{}
	have := map[string]struct{}{}
	for _, pan := range pans {
		month, year := expiry(rng, now)
		out = append(out, Card{
			PAN:         pan,
			ExpiryMonth: month,
			ExpiryYear:  year,
			CVV:         cvv(rng),
			BIN:         pan[:BINLength],
		})
		b := pan[:BINLength]
		if _, ok := have[b]; !ok {
			have[b] = struct{}{}
			binSet = append(binSet, b)
		}
	}
	return Batch{Cards: out, Bins: binSet, Multi: true}, nil
}

func fromSingle(bin string, patternField *string, qty int, rng *rand.Rand, now time.Time) (Batch, error) {
	var pattern string
	switch {
	case isBINOnly(bin):
		pattern = padPattern(bin) + "|xx|xxxx|xxx"
	case strings.Contains(bin, "|"):
		pattern = bin
	case isCardPattern(bin):
		pattern = padPattern(bin) + "|xx|xxxx|xxx"
	default:
		if patternField != nil && strings.TrimSpace(*patternField) != "" {
			pattern = strings.TrimSpace(*patternField)
		} else {
			pattern = bin + "|xx|xxxx|xxx"
		}
	}

	binPattern := pattern
	mm, yyyy, cvvPat := "xx", "xxxx", "xxx"
	if strings.Contains(pattern, "|") {
		parts := strings.Split(pattern, "|")
		if len(parts) != 4 {
			return Batch{}, fmt.Errorf("invalid pattern format. Must be: BIN|MM|YYYY|CVV")
		}
		binPattern, mm, yyyy, cvvPat = parts[0], parts[1], parts[2], parts[3]
	}

	pans, err := Generate(binPattern, qty, rng)
	if err != nil {
		return Batch{}, err
	}
	cards := make([]Card, 0, len(pans))
	for _, pan := range pans {
		month, year := applyExpiry(mm, yyyy, rng, now)
		cards = append(cards, Card{
			PAN:         pan,
			ExpiryMonth: month,
			ExpiryYear:  year,
			CVV:         applyCVV(cvvPat, rng),
			BIN:         pan[:BINLength],
		})
	}
	return Batch{Cards: cards, BinPrefix: extractPrefix(binPattern)}, nil
}

func applyExpiry(mm, yyyy string, rng *rand.Rand, now time.Time) (string, string) {
	defM, defY := expiry(rng, now)
	month := defM
	if !wildcard(mm, "xx", "xxxx") {
		if n, err := strconv.Atoi(mm); err == nil {
			month = fmt.Sprintf("%02d", n)
		}
	}
	year := defY
	if !wildcard(yyyy, "xxxx", "xx") {
		if n, err := strconv.Atoi(yyyy); err == nil {
			year = strconv.Itoa(n)
		}
	}
	return month, year
}

func applyCVV(pattern string, rng *rand.Rand) string {
	if wildcard(pattern, "xxx", "xx", "xxxx") {
		return cvv(rng)
	}
	n, err := strconv.Atoi(pattern)
	if err != nil {
		return cvv(rng)
	}
	return fmt.Sprintf("%03d", n)
}

func wildcard(value string, names ...string) bool {
	if value == "" {
		return true
	}
	low := strings.ToLower(value)
	for _, name := range names {
		if low == name {
			return true
		}
	}
	return false
}

func expiry(rng *rand.Rand, now time.Time) (string, string) {
	month := 1 + rng.IntN(12)
	year := now.Year() + rng.IntN(6) // today through today+5
	return fmt.Sprintf("%02d", month), strconv.Itoa(year)
}

func cvv(rng *rand.Rand) string {
	return strconv.Itoa(100 + rng.IntN(900))
}

func padPattern(input string) string {
	if len(input) >= PANLength {
		return input[:PANLength]
	}
	return input + strings.Repeat("x", PANLength-len(input))
}

func isBINOnly(text string) bool {
	if len(text) < BINLength || len(text) > 15 {
		return false
	}
	for _, r := range text {
		if !unicode.IsDigit(r) {
			return false
		}
	}
	return true
}

func isCardPattern(text string) bool {
	if len(text) < BINLength || !isDigitsAndX(text) {
		return false
	}
	return strings.ContainsAny(text, "xX")
}

func isDigitsAndX(text string) bool {
	if text == "" {
		return false
	}
	for _, r := range text {
		if !unicode.IsDigit(r) && r != 'x' && r != 'X' {
			return false
		}
	}
	return true
}

func extractPrefix(pattern string) string {
	digits := onlyDigits(pattern)
	if len(digits) >= BINLength {
		return digits[:BINLength]
	}
	return digits + strings.Repeat("0", BINLength-len(digits))
}

func onlyDigits(s string) string {
	var b strings.Builder
	for _, r := range s {
		if r >= '0' && r <= '9' {
			b.WriteRune(r)
		}
	}
	return b.String()
}

func reverse(s string) string {
	r := []rune(s)
	for i, j := 0, len(r)-1; i < j; i, j = i+1, j-1 {
		r[i], r[j] = r[j], r[i]
	}
	return string(r)
}
