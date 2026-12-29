// Package config loads process settings from the environment.
//
// String() never includes a DSN or a token. Callers must not log the
// Config value itself.
package config

import (
	"fmt"
	"strings"

	"github.com/caarlos0/env/v11"
	"github.com/joho/godotenv"
)

// Config is the slice of settings this process reads.
type Config struct {
	Addr        string `env:"ADDR" envDefault:":8000"`
	DatabaseURL string `env:"DATABASE_URL"`
	LogLevel    string `env:"LOG_LEVEL" envDefault:"INFO"`
	CSVPath     string `env:"BIN_CSV_PATH" envDefault:"app/bin-list-data.csv"`
}

// Load reads an optional .env file, then the process environment.
// A missing .env file is ignored. Values already set in the process win,
// so a shell DATABASE_URL is not replaced by the file.
func Load() (Config, error) {
	// Load does not override variables already set in the process.
	_ = godotenv.Load()
	cfg, err := env.ParseAs[Config]()
	if err != nil {
		return Config{}, fmt.Errorf("parse env: %w", err)
	}
	cfg.Addr = normalizeAddr(cfg.Addr)
	cfg.LogLevel = strings.ToUpper(strings.TrimSpace(cfg.LogLevel))
	if cfg.LogLevel == "" {
		cfg.LogLevel = "INFO"
	}
	return cfg, nil
}

func normalizeAddr(addr string) string {
	addr = strings.TrimSpace(addr)
	if addr == "" {
		return ":8000"
	}
	if !strings.Contains(addr, ":") {
		return ":" + addr
	}
	return addr
}

// String is safe to log. It reports whether a database URL is set,
// never the URL.
func (c Config) String() string {
	return fmt.Sprintf("addr=%s log_level=%s csv=%s database_configured=%t", c.Addr, c.LogLevel, c.CSVPath, c.DatabaseURL != "")
}
