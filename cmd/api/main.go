// Command api serves the first slice of the MockForgeBot HTTP API.
//
// It does not replace the Python service. Profiles, IBANs, country search,
// and the Telegram bot are not registered.
package main

import (
	"context"
	"errors"
	"log/slog"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/config"
	"github.com/manhnh97/MockForgeBot/internal/httpapi"
)

func main() {
	log := slog.New(slog.NewTextHandler(os.Stderr, &slog.HandlerOptions{Level: slog.LevelInfo}))
	if err := run(log); err != nil {
		log.Error("api exited", "err", err.Error())
		os.Exit(1)
	}
}

func run(log *slog.Logger) error {
	cfg, err := config.Load()
	if err != nil {
		return err
	}
	log = withLevel(cfg.LogLevel)
	log.Info("config loaded", "settings", cfg.String())

	index, err := bin.LoadCSV(cfg.CSVPath)
	if err != nil {
		return err
	}
	log.Info("bin csv loaded", "prefixes", index.Len())

	if cfg.MongoURI != "" {
		ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
		err := index.ApplyMongo(ctx, cfg.MongoURI, cfg.MongoDatabase, cfg.MongoBins)
		cancel()
		if err != nil {
			log.Warn("mongodb unavailable, continuing with csv")
		} else {
			log.Info("bin index includes mongodb overrides", "prefixes", index.Len())
		}
	}

	srv := httpapi.New(log, index)
	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()
	log.Info("listening", "addr", cfg.Addr)
	if err := httpapi.ListenAndServe(ctx, cfg.Addr, srv.Handler(), log); err != nil && !errors.Is(err, context.Canceled) {
		return err
	}
	return nil
}

func withLevel(level string) *slog.Logger {
	var lvl slog.Level
	switch level {
	case "DEBUG":
		lvl = slog.LevelDebug
	case "WARN", "WARNING":
		lvl = slog.LevelWarn
	case "ERROR":
		lvl = slog.LevelError
	default:
		lvl = slog.LevelInfo
	}
	return slog.New(slog.NewTextHandler(os.Stderr, &slog.HandlerOptions{Level: lvl}))
}
