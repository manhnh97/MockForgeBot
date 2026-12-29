package card

import (
	"math/rand/v2"
	"strconv"
	"testing"
	"time"
)

func TestLuhnKnownVectors(t *testing.T) {
	if !Valid("4242 4242-4242 4242") {
		t.Fatal("formatted 4242...4242 should pass Luhn")
	}
	if Valid("4242424242424243") {
		t.Fatal("4242...4243 should fail Luhn")
	}
	digit, err := CheckDigit("424242424242424")
	if err != nil {
		t.Fatal(err)
	}
	if digit != "2" {
		t.Fatalf("check digit = %s, want 2", digit)
	}
	if !Valid("424242424242424" + digit) {
		t.Fatal("body plus check digit should be valid")
	}
	if Valid("") || Valid("---") {
		t.Fatal("empty input should fail")
	}
}

func TestPatternPaddingAndOverwrite(t *testing.T) {
	rng := rand.New(rand.NewPCG(1, 2))
	now := time.Date(2026, 12, 29, 0, 0, 0, 0, time.UTC)
	bin := "457173"
	qty := 3
	batch, err := FromRequest(Request{Bin: &bin, Quantity: &qty, Now: now, RNG: rng})
	if err != nil {
		t.Fatal(err)
	}
	if len(batch.Cards) != 3 {
		t.Fatalf("count = %d", len(batch.Cards))
	}
	if batch.BinPrefix != "457173" {
		t.Fatalf("prefix = %s", batch.BinPrefix)
	}
	for _, c := range batch.Cards {
		if len(c.PAN) != 16 {
			t.Fatalf("pan length %d", len(c.PAN))
		}
		if c.PAN[:6] != "457173" {
			t.Fatalf("pan %s does not keep BIN", c.PAN)
		}
		if !Valid(c.PAN) {
			t.Fatalf("pan %s fails Luhn", c.PAN)
		}
		if c.PAN[15:16] == "0" && !Valid(c.PAN) {
			t.Fatal("check digit was not applied")
		}
	}

	// A caller-supplied 16th digit is overwritten by the Luhn digit.
	fixed := "4571731111111117"
	one := 1
	batch, err = FromRequest(Request{Bin: &fixed, Quantity: &one, Now: now, RNG: rng})
	if err != nil {
		t.Fatal(err)
	}
	pan := batch.Cards[0].PAN
	if pan[:15] != "457173111111111" {
		t.Fatalf("body changed: %s", pan)
	}
	if pan[15:] == "7" && !Valid(pan) {
		t.Fatal("kept an invalid 16th digit")
	}
	if !Valid(pan) {
		t.Fatal(pan)
	}

	// x placeholders are filled, and non-digit noise is skipped.
	pattern := "4571x3xxxx-xx"
	rng = rand.New(rand.NewPCG(9, 9))
	pans, err := Generate(pattern, 1, rng)
	if err != nil {
		t.Fatal(err)
	}
	if pans[0][:4] != "4571" || pans[0][5] != '3' {
		t.Fatalf("pattern not applied: %s", pans[0])
	}
	if !Valid(pans[0]) || len(pans[0]) != 16 {
		t.Fatalf("bad pan %s", pans[0])
	}
}

func TestQuantityBounds(t *testing.T) {
	bin := "457173"
	now := time.Date(2026, 12, 29, 0, 0, 0, 0, time.UTC)
	rng := rand.New(rand.NewPCG(1, 1))
	for _, q := range []int{0, 1001, -1} {
		qty := q
		_, err := FromRequest(Request{Bin: &bin, Quantity: &qty, Now: now, RNG: rng})
		if err == nil {
			t.Fatalf("quantity %d should fail", q)
		}
	}
	qty := 1
	batch, err := FromRequest(Request{Bin: &bin, Quantity: &qty, Now: now, RNG: rng})
	if err != nil {
		t.Fatal(err)
	}
	if len(batch.Cards) != 1 {
		t.Fatalf("got %d", len(batch.Cards))
	}
	_, err = FromRequest(Request{Now: now, RNG: rng})
	if !MissingBIN(err) {
		t.Fatalf("missing bin err = %v", err)
	}
}

func TestFixedExpiryAndCVV(t *testing.T) {
	pattern := "625814xxxxxx|12|2030|123"
	one := 2
	now := time.Date(2026, 12, 29, 0, 0, 0, 0, time.UTC)
	batch, err := FromRequest(Request{
		Bin:      &pattern,
		Quantity: &one,
		Now:      now,
		RNG:      rand.New(rand.NewPCG(3, 4)),
	})
	if err != nil {
		t.Fatal(err)
	}
	if len(batch.Cards) != 2 {
		t.Fatalf("count %d", len(batch.Cards))
	}
	yearNow := now.Year()
	for _, c := range batch.Cards {
		if c.ExpiryMonth != "12" || c.ExpiryYear != "2030" || c.CVV != "123" {
			t.Fatalf("pattern fields not fixed: %+v", c)
		}
		if c.PAN[:6] != "625814" || !Valid(c.PAN) {
			t.Fatalf("pan %s", c.PAN)
		}
	}

	open := "625814"
	batch, err = FromRequest(Request{
		Bin:      &open,
		Quantity: &one,
		Now:      now,
		RNG:      rand.New(rand.NewPCG(5, 6)),
	})
	if err != nil {
		t.Fatal(err)
	}
	for _, c := range batch.Cards {
		month, _ := strconv.Atoi(c.ExpiryMonth)
		year, _ := strconv.Atoi(c.ExpiryYear)
		cvv, _ := strconv.Atoi(c.CVV)
		if month < 1 || month > 12 {
			t.Fatalf("month %s", c.ExpiryMonth)
		}
		if year < yearNow || year > yearNow+5 {
			t.Fatalf("year %s", c.ExpiryYear)
		}
		if cvv < 100 || cvv > 999 || len(c.CVV) != 3 {
			t.Fatalf("cvv %s", c.CVV)
		}
	}
}

func TestInvalidPattern(t *testing.T) {
	bad := "457173|12|2030"
	_, err := FromRequest(Request{Bin: &bad, Now: time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC), RNG: rand.New(rand.NewPCG(1, 1))})
	if err == nil {
		t.Fatal("expected pattern error")
	}
}

func TestMultiBIN(t *testing.T) {
	one := 1
	batch, err := FromRequest(Request{
		Bins:     []string{"457173", "not-a-bin", "625814xxxxxx"},
		Quantity: &one,
		Now:      time.Date(2026, 12, 29, 0, 0, 0, 0, time.UTC),
		RNG:      rand.New(rand.NewPCG(7, 8)),
	})
	if err != nil {
		t.Fatal(err)
	}
	if !batch.Multi || len(batch.Cards) != 2 {
		t.Fatalf("batch %+v", batch)
	}
	if len(batch.Bins) != 2 {
		t.Fatalf("bins %v", batch.Bins)
	}
}
