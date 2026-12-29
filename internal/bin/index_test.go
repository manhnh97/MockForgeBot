package bin

import (
	"strings"
	"testing"
	"time"
)

func TestLoadCSV(t *testing.T) {
	const sample = "BIN,Brand,Type,Category,Issuer,IssuerPhone,IssuerUrl,isoCode2,isoCode3,CountryName\n" +
		"457173,VISA/DANKORT,DEBIT,CLASSIC,VESTJYSK BANK A/S,123,http://example,DK,DNK,DENMARK\n" +
		"625814,CHINA UNION PAY,CREDIT,BUSINESS,\"SAMSUNG CARD CO., LTD.\",, ,KR,KOR,\"KOREA, REPUBLIC OF\"\n" +
		"12,NOPE,CREDIT,X,BANK,,,US,USA,UNITED STATES\n"
	idx, err := LoadCSVReader(strings.NewReader(sample))
	if err != nil {
		t.Fatal(err)
	}
	if idx.Len() != 2 {
		t.Fatalf("len = %d", idx.Len())
	}
	info, ok := idx.Lookup("457173")
	if !ok {
		t.Fatal("missing 457173")
	}
	if info.Network != "VISA/DANKORT" || info.Type != "DEBIT" || info.Bank != "VESTJYSK BANK A/S" || info.CountryCode != "DK" || info.Country != "DENMARK" {
		t.Fatalf("%+v", info)
	}
	info, ok = idx.Lookup("625814")
	if !ok || info.Bank != "SAMSUNG CARD CO., LTD." || info.Country != "KOREA, REPUBLIC OF" {
		t.Fatalf("%+v ok=%v", info, ok)
	}
	if _, ok := idx.Lookup("000000"); ok {
		t.Fatal("unknown prefix should miss")
	}
}

func TestApplyDocumentsOverridesCSV(t *testing.T) {
	const sample = "BIN,Brand,Type,Category,Issuer,IssuerPhone,IssuerUrl,isoCode2,isoCode3,CountryName\n" +
		"457173,VISA/DANKORT,DEBIT,CLASSIC,VESTJYSK BANK A/S,,,DK,DNK,DENMARK\n" +
		"625814,CHINA UNION PAY,CREDIT,BUSINESS,SAMSUNG,,,KR,KOR,KOREA\n"
	idx, err := LoadCSVReader(strings.NewReader(sample))
	if err != nil {
		t.Fatal(err)
	}
	when := time.Date(2026, 12, 29, 12, 0, 0, 0, time.UTC)
	err = idx.ApplyDocuments([]document{
		{
			Bin:         "457173",
			Type:        "CREDIT",
			Network:     "VISA",
			Bank:        "OVERRIDE BANK",
			Country:     "Denmark",
			CountryCode: "dk",
			UpdatedAt:   &when,
		},
		{BinPrefix: "999999", Type: "DEBIT", Network: "LOCAL", Bank: "NEW BANK", Country: "Testland", CountryCode: "ZZ"},
		{Bin: "12", Bank: "too short"},
		{Bin: "625814", Type: "CREDIT", Network: "CHINA UNION PAY", Bank: "SAMSUNG", Country: "KOREA", CountryCode: "KR"},
	})
	if err != nil {
		t.Fatal(err)
	}
	got, ok := idx.Lookup("457173")
	if !ok || got.Bank != "OVERRIDE BANK" || got.Type != "CREDIT" || got.Network != "VISA" || got.CountryCode != "DK" {
		t.Fatalf("override not applied: %+v ok=%v", got, ok)
	}
	if got.UpdatedAt == nil || !got.UpdatedAt.Equal(when) {
		t.Fatalf("updated_at %+v", got.UpdatedAt)
	}
	added, ok := idx.Lookup("999999")
	if !ok || added.Bank != "NEW BANK" || added.CountryCode != "ZZ" {
		t.Fatalf("new prefix %+v ok=%v", added, ok)
	}
	kept, ok := idx.Lookup("625814")
	if !ok || kept.Bank != "SAMSUNG" || kept.CountryCode != "KR" {
		t.Fatalf("second override %+v", kept)
	}
	if _, ok := idx.Lookup("000012"); ok {
		t.Fatal("short prefix must be skipped")
	}
	if idx.Len() != 3 {
		t.Fatalf("len %d", idx.Len())
	}
}
