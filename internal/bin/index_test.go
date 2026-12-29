package bin

import (
	"strings"
	"testing"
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
