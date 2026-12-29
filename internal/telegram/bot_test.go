package telegram

import (
	"context"
	"errors"
	"strings"
	"testing"

	"github.com/go-telegram/bot/models"
	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/card"
)

type fakeIBAN struct{}

func (fakeIBAN) IBANs(_ context.Context, code string, count int) ([]string, error) {
	if code == "ZZ" {
		return nil, errors.New("unsupported")
	}
	out := make([]string, count)
	for i := range out {
		out[i] = code + "00TEST"
	}
	return out, nil
}

func TestParseGenAndIBAN(t *testing.T) {
	patterns, count := parseGen([]string{"415231,412236"})
	if count != 10 || strings.Join(patterns, ",") != "415231,412236" {
		t.Fatalf("default: %v %d", patterns, count)
	}
	_, count = parseGen([]string{"415231xxxx|xx|2025|xxx", "0"})
	if count != 1 {
		t.Fatalf("clamped quantity %d", count)
	}
	if patterns, _ := parseGen([]string{"not-a-bin"}); len(patterns) != 0 {
		t.Fatal(patterns)
	}

	codes, count := parseIBAN([]string{"de, nl,de", "2"})
	if count != 2 || strings.Join(codes, ",") != "DE,NL,DE" {
		t.Fatalf("%v %d", codes, count)
	}
	_, count = parseIBAN([]string{"DE", "999"})
	if count != 50 {
		t.Fatalf("iban limit %d", count)
	}
}

func TestCardExportThreshold(t *testing.T) {
	if exportCards(99) || !exportCards(100) {
		t.Fatal("threshold boundary")
	}
	inline, exported := (&Services{}).generate([]string{"415231", "99"}), (&Services{}).generate([]string{"415231", "100"})
	if len(inline.files) != 0 || len(inline.lines) < 100 || !strings.Contains(strings.Join(inline.lines, "\n"), "BIN: 415231") {
		t.Fatalf("inline files=%d lines=%d", len(inline.files), len(inline.lines))
	}
	if len(exported.lines) != 0 || len(exported.files) != 1 || strings.Count(exported.files[0].data, "\n") != 99 {
		t.Fatalf("%+v", exported.files)
	}
	for line := range strings.SplitSeq(exported.files[0].data, "\n") {
		fields := strings.Split(line, "|")
		if len(fields) != 4 || len(fields[0]) != 16 || !card.Valid(fields[0]) {
			t.Fatalf("bad fixture line %q", line)
		}
	}
}

func TestMissingTokenRejectedWithoutPrintingIt(t *testing.T) {
	const secret = "not a token"
	err := Run(t.Context(), secret, nil, Services{}, nil)
	if err == nil || !strings.Contains(err.Error(), "TELEGRAM_BOT_TOKEN") || strings.Contains(err.Error(), secret) {
		t.Fatal(err)
	}
	if err := ValidateToken(""); err == nil || strings.Contains(err.Error(), secret) {
		t.Fatal(err)
	}
}

func TestCommandRouting(t *testing.T) {
	csv := "BIN,Brand,Type,Issuer,isoCode2,CountryName\n415231,VISA,CREDIT,Example Bank,US,United States\n"
	index, err := bin.LoadCSVReader(strings.NewReader(csv))
	if err != nil {
		t.Fatal(err)
	}
	svc := Services{BINs: index, IBAN: fakeIBAN{}}
	user := &models.User{ID: 7, FirstName: "Ada", Username: "ada"}
	msg := func(text string) *models.Message { return &models.Message{Text: text, From: user} }

	if got := svc.command(t.Context(), "/bin", []string{"415231"}, msg("/bin")); !strings.Contains(strings.Join(got.lines, "\n"), "Example Bank") || !got.notify {
		t.Fatal(got)
	}
	if got := svc.command(t.Context(), "/menu", nil, msg("/menu")); !strings.Contains(strings.Join(got.lines, "\n"), "/fake") || got.notify {
		t.Fatal(got)
	}
	if got := svc.command(t.Context(), "/me", nil, msg("/me")); !strings.Contains(strings.Join(got.lines, "\n"), "ID: 7") {
		t.Fatal(got)
	}
	if got := svc.command(t.Context(), "/iban", []string{"de,zz", "2"}, msg("/iban")); strings.Count(strings.Join(got.lines, "\n"), "DE00TEST") != 2 || !strings.Contains(strings.Join(got.lines, "\n"), "ZZ: unavailable") {
		t.Fatal(got)
	}
	if got := svc.command(t.Context(), "/fake", []string{"US"}, msg("/fake")); !strings.Contains(strings.Join(got.lines, "\n"), "not available") {
		t.Fatal(got)
	}
	if got := svc.command(t.Context(), "/country", []string{"US"}, msg("/country")); !strings.Contains(strings.Join(got.lines, "\n"), "not available") {
		t.Fatal(got)
	}
}
