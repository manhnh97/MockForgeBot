package main

import (
	"context"
	"errors"
	"log/slog"
	"os"
	"os/signal"
	"slices"
	"strconv"
	"strings"
	"syscall"
	"time"

	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/config"
	"github.com/manhnh97/MockForgeBot/internal/profile"
	"github.com/manhnh97/MockForgeBot/internal/telegram"
)

func main() {
	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()
	if err := run(ctx); err != nil {
		slog.Error("bot exited", "error", err)
		os.Exit(1)
	}
}

func run(ctx context.Context) error {
	cfg, err := config.Load()
	if err != nil {
		return errors.New("could not load configuration")
	}
	token := os.Getenv("TELEGRAM_BOT_TOKEN")
	if err := telegram.ValidateToken(token); err != nil {
		return err
	}
	// Read legacy settings without requiring or using them for Bot API auth.
	_, _ = os.LookupEnv("TELEGRAM_API_ID")
	_, _ = os.LookupEnv("TELEGRAM_API_HASH")
	var admins []int64
	for _, field := range strings.Split(os.Getenv("ADMIN_IDS"), ",") {
		if id, err := strconv.ParseInt(strings.TrimSpace(field), 10, 64); err == nil && id > 0 && !slices.Contains(admins, id) {
			admins = append(admins, id)
		}
	}
	index, err := bin.LoadCSV(cfg.CSVPath)
	if err != nil {
		return errors.New("could not load BIN CSV")
	}
	if cfg.MongoURI != "" {
		loadCtx, cancel := context.WithTimeout(ctx, 3*time.Second)
		err := index.ApplyMongo(loadCtx, cfg.MongoURI, cfg.MongoDatabase, cfg.MongoBins)
		cancel()
		if err != nil {
			slog.Warn("mongodb unavailable, continuing with csv")
		}
	}
	catalog, err := profile.Load()
	if err != nil {
		return errors.New("could not load profile catalog")
	}
	return telegram.Run(ctx, token, admins, telegram.Services{
		BINs:      index,
		Profiles:  profiles{catalog: catalog},
		IBAN:      ibans{},
		Countries: countries{},
	}, slog.Default())
}
