package profile

import (
	"math/rand/v2"
	"testing"
	"time"
)

func TestDedicatedAndGeneric(t *testing.T) {
	cat, err := Load()
	if err != nil {
		t.Fatal(err)
	}
	if !cat.HasDedicated("DE") || cat.HasDedicated("SB") {
		t.Fatal("DE should be dedicated and SB generic")
	}
	today := time.Date(2026, 6, 1, 0, 0, 0, 0, time.UTC)
	de, err := cat.Generate("DE", rand.New(rand.NewPCG(1, 2)), today)
	if err != nil {
		t.Fatal(err)
	}
	if de.CountryISO != "DE" || de.FullName == "" || de.City == "" || len(de.Birthday) != 10 || de.Phone == "" {
		t.Fatalf("%+v", de)
	}
	sb, err := cat.Generate("SB", rand.New(rand.NewPCG(3, 4)), today)
	if err != nil {
		t.Fatal(err)
	}
	if sb.CountryISO != "SB" || sb.FullName == "" || sb.City == "" {
		t.Fatalf("%+v", sb)
	}
	if _, err := cat.Generate("ZZ", rand.New(rand.NewPCG(1, 1)), today); err == nil {
		t.Fatal("ZZ should fail")
	}
}

func TestSeedStable(t *testing.T) {
	cat, err := Load()
	if err != nil {
		t.Fatal(err)
	}
	today := time.Date(2026, 6, 1, 0, 0, 0, 0, time.UTC)
	a, _ := cat.Generate("VN", rand.New(rand.NewPCG(9, 9)), today)
	b, _ := cat.Generate("VN", rand.New(rand.NewPCG(9, 9)), today)
	if a != b {
		t.Fatalf("seed drifted\n%+v\n%+v", a, b)
	}
}
