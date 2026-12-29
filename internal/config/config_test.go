package config

import (
	"strings"
	"testing"
)

func TestStringOmitsSecrets(t *testing.T) {
	cfg := Config{
		Addr:          ":8000",
		MongoURI:      "mongodb://user:secret-token@db:27017/mockforge",
		MongoDatabase: "mockforge",
		MongoBins:     "bins",
		LogLevel:      "INFO",
		CSVPath:       "app/bin-list-data.csv",
	}
	got := cfg.String()
	if strings.Contains(got, "secret-token") || strings.Contains(got, "mongodb://") {
		t.Fatalf("String leaked the URI: %s", got)
	}
	if !strings.Contains(got, "mongodb_configured=true") || !strings.Contains(got, "database=mockforge") {
		t.Fatalf("String = %s", got)
	}
	empty := Config{Addr: ":8000", LogLevel: "INFO", CSVPath: "app/bin-list-data.csv"}
	if !strings.Contains(empty.String(), "mongodb_configured=false") {
		t.Fatal(empty.String())
	}
}

func TestNormalizeAddr(t *testing.T) {
	if normalizeAddr("") != ":8000" {
		t.Fatal(normalizeAddr(""))
	}
	if normalizeAddr("8000") != ":8000" {
		t.Fatal(normalizeAddr("8000"))
	}
	if normalizeAddr("127.0.0.1:8000") != "127.0.0.1:8000" {
		t.Fatal(normalizeAddr("127.0.0.1:8000"))
	}
}
