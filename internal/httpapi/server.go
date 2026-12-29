// Package httpapi serves the first slice of the MockForgeBot HTTP API.
//
// Card numbers in responses are format-valid test fixtures, not instruments
// for live payments.
package httpapi

import (
	"context"
	"encoding/json"
	"errors"
	"log/slog"
	"net/http"
	"strings"
	"time"
	"unicode"

	"github.com/go-chi/chi/v5"
	"github.com/go-chi/chi/v5/middleware"
	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/card"
)

// Server is the HTTP API.
type Server struct {
	log   *slog.Logger
	index *bin.Index
	now   func() time.Time
}

// New builds a server. index may be empty but must not be nil.
func New(log *slog.Logger, index *bin.Index) *Server {
	if log == nil {
		log = slog.Default()
	}
	if index == nil {
		index = &bin.Index{}
	}
	return &Server{log: log, index: index, now: time.Now}
}

// Handler returns the route table. Unimplemented routes are not registered.
func (s *Server) Handler() http.Handler {
	r := chi.NewRouter()
	r.Use(middleware.RequestID)
	r.Use(middleware.RealIP)
	r.Use(s.recover)
	r.Get("/", s.root)
	r.Get("/api/v1/health", s.health)
	r.Get("/api/v1/bin/{bin_code}", s.lookupBIN)
	r.Post("/api/v1/gen", s.generate)
	return r
}

func (s *Server) root(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]any{
		"name":        "MockForgeBot API",
		"version":     "1.0.0",
		"description": "REST API for generating fake user profiles, credit cards, IBANs, and BIN information",
		"docs":        "/docs",
		"health":      "/api/v1/health",
		"endpoints": map[string]string{
			"health":      "GET /api/v1/health",
			"fake":        "POST /api/v1/fake",
			"fake_random": "GET/POST /api/v1/fake/random",
			"gen":         "POST /api/v1/gen",
			"bin":         "GET /api/v1/bin/{bin_code}",
			"iban":        "POST /api/v1/iban",
			"country":     "GET /api/v1/country/{search_term}",
			"menu":        "GET /api/v1/menu",
		},
	})
}

func (s *Server) health(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]any{
		"status": "up",
		"checks": map[string]any{
			"bin_index_loaded": s.index != nil,
			"bin_index_size":   s.index.Len(),
		},
	})
}

func (s *Server) lookupBIN(w http.ResponseWriter, r *http.Request) {
	code := strings.TrimSpace(chi.URLParam(r, "bin_code"))
	if !exactDigits(code, 6) {
		writeError(w, http.StatusBadRequest, "BIN must be exactly 6 digits. Received: "+code)
		return
	}
	info, ok := s.index.Lookup(code)
	if !ok {
		writeError(w, http.StatusNotFound, "BIN not found")
		return
	}
	body := map[string]any{
		"success":      true,
		"bin":          code,
		"type":         info.Type,
		"network":      info.Network,
		"bank":         info.Bank,
		"country":      info.Country,
		"country_code": info.CountryCode,
		"flag_emoji":   flagEmoji(info.CountryCode),
		"updated_at":   nil,
	}
	if info.UpdatedAt != nil {
		body["updated_at"] = info.UpdatedAt.UTC().Format(time.RFC3339Nano)
	}
	writeJSON(w, http.StatusOK, body)
}

type genBody struct {
	Bin      *string  `json:"bin"`
	Bins     []string `json:"bins"`
	Pattern  *string  `json:"pattern"`
	Quantity *int     `json:"quantity"`
}

func (s *Server) generate(w http.ResponseWriter, r *http.Request) {
	var body genBody
	dec := json.NewDecoder(r.Body)
	if err := dec.Decode(&body); err != nil {
		writeError(w, http.StatusBadRequest, "Invalid JSON body")
		return
	}
	if body.Quantity != nil && (*body.Quantity < 1 || *body.Quantity > 1000) {
		writeError(w, http.StatusBadRequest, "quantity must be between 1 and 1000")
		return
	}
	start := time.Now()
	batch, err := card.FromRequest(card.Request{
		Bin:      body.Bin,
		Bins:     body.Bins,
		Pattern:  body.Pattern,
		Quantity: body.Quantity,
		Now:      s.now(),
	})
	elapsed := time.Since(start).Seconds()
	if err != nil {
		msg := err.Error()
		if card.MissingBIN(err) {
			msg = "Either 'bin' or 'bins' must be provided"
		}
		writeError(w, http.StatusBadRequest, msg)
		return
	}
	cards := make([]map[string]string, 0, len(batch.Cards))
	for _, c := range batch.Cards {
		cards = append(cards, map[string]string{
			"card":         c.PAN,
			"expiry_month": c.ExpiryMonth,
			"expiry_year":  c.ExpiryYear,
			"cvv":          c.CVV,
			"bin":          c.BIN,
		})
	}
	resp := map[string]any{
		"success":        true,
		"cards":          cards,
		"total":          len(cards),
		"execution_time": elapsed,
	}
	if batch.Multi {
		resp["bins"] = batch.Bins
		resp["bin_prefix"] = nil
	} else {
		resp["bin_prefix"] = batch.BinPrefix
		resp["bins"] = nil
	}
	writeJSON(w, http.StatusOK, resp)
}

func (s *Server) recover(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				s.log.Error("request panic", "method", r.Method, "path", r.URL.Path)
				writeError(w, http.StatusInternalServerError, "Internal server error")
			}
		}()
		next.ServeHTTP(w, r)
	})
}

func writeError(w http.ResponseWriter, status int, message string) {
	writeJSON(w, status, map[string]any{
		"success": false,
		"error":   message,
		"detail":  nil,
	})
}

func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	_ = enc.Encode(body)
}

func exactDigits(s string, n int) bool {
	if len(s) != n {
		return false
	}
	for _, r := range s {
		if !unicode.IsDigit(r) {
			return false
		}
	}
	return true
}

func flagEmoji(code string) string {
	code = strings.ToUpper(strings.TrimSpace(code))
	if len(code) != 2 {
		return ""
	}
	for _, r := range code {
		if r < 'A' || r > 'Z' {
			return ""
		}
	}
	const offset = 127397
	return string([]rune{rune(code[0]) + offset, rune(code[1]) + offset})
}

// ListenAndServe starts the API and returns when ctx is cancelled.
func ListenAndServe(ctx context.Context, addr string, handler http.Handler, log *slog.Logger) error {
	srv := &http.Server{
		Addr:              addr,
		Handler:           handler,
		ReadHeaderTimeout: 5 * time.Second,
	}
	errc := make(chan error, 1)
	go func() {
		errc <- srv.ListenAndServe()
	}()
	select {
	case <-ctx.Done():
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancel()
		_ = srv.Shutdown(shutdownCtx)
		return nil
	case err := <-errc:
		if errors.Is(err, http.ErrServerClosed) {
			return nil
		}
		if log != nil {
			log.Error("http server stopped")
		}
		return err
	}
}
