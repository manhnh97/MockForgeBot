package bin

import (
	"os"
	"testing"
)

func TestRealCSV(t *testing.T) {
	path := os.Getenv("BIN_CSV_PATH")
	if path == "" {
		path = "../../app/bin-list-data.csv"
	}
	if _, err := os.Stat(path); err != nil {
		t.Skip(err)
	}
	idx, err := LoadCSV(path)
	if err != nil {
		t.Fatal(err)
	}
	if idx.Len() < 300_000 {
		t.Fatalf("prefixes = %d", idx.Len())
	}
	dk, ok := idx.Lookup("457173")
	if !ok || dk.CountryCode != "DK" || dk.Bank == "" || dk.Network == "" {
		t.Fatalf("457173 %+v ok=%v", dk, ok)
	}
	kr, ok := idx.Lookup("625814")
	if !ok || kr.CountryCode != "KR" || kr.Type == "" {
		t.Fatalf("625814 %+v ok=%v", kr, ok)
	}
	if _, ok := idx.Lookup("000000"); ok {
		t.Fatal("000000 should be absent")
	}
}
