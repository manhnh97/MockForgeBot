package iban

import (
	"math/rand/v2"
	"testing"

	bankiban "github.com/jbub/banking/iban"
)

func TestGenerateCheckDigits(t *testing.T) {
	rng := rand.New(rand.NewPCG(1, 2))
	for _, iso := range []string{"DE", "FR"} {
		number, err := Generate(rng, iso)
		if err != nil {
			t.Fatal(iso, err)
		}
		if err := bankiban.Validate(number); err != nil {
			t.Fatalf("%s %s: %v", iso, number, err)
		}
		if number[:2] != iso {
			t.Fatal(number)
		}
	}
}

func TestUnsupported(t *testing.T) {
	_, err := Generate(rand.New(rand.NewPCG(1, 2)), "US")
	if err == nil {
		t.Fatal("US has no IBAN")
	}
	if _, ok := err.(ErrUnsupported); !ok {
		t.Fatalf("%T %v", err, err)
	}
}
