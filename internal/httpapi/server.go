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

	"math/rand/v2"

	"github.com/go-chi/chi/v5"
	"github.com/go-chi/chi/v5/middleware"
	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/card"
	"github.com/manhnh97/MockForgeBot/internal/country"
	"github.com/manhnh97/MockForgeBot/internal/iban"
	"github.com/manhnh97/MockForgeBot/internal/profile"
)

// Server is the HTTP API.
type Server struct {
	log      *slog.Logger
	index    *bin.Index
	profiles *profile.Catalog
	now      func() time.Time
}

// New builds a server. index may be empty but must not be nil.
func New(log *slog.Logger, index *bin.Index) *Server {
	if log == nil {
		log = slog.Default()
	}
	if index == nil {
		index = &bin.Index{}
	}
	catalog, err := profile.Load()
	if err != nil {
		log.Error("profile catalog", "err", err.Error())
		catalog = &profile.Catalog{}
	}
	return &Server{log: log, index: index, profiles: catalog, now: time.Now}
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
	r.Post("/api/v1/iban", s.iban)
	r.Get("/api/v1/country/{search_term}", s.country)
	r.Get("/api/v1/menu", s.menu)
	r.Post("/api/v1/fake", s.fake)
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

type ibanBody struct {
	CountryCode string `json:"country_code"`
	Count       *int   `json:"count"`
}

func (s *Server) iban(w http.ResponseWriter, r *http.Request) {
	var body ibanBody
	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
		writeError(w, http.StatusBadRequest, "Invalid JSON body")
		return
	}
	code := country.Normalize(body.CountryCode)
	if len(code) != 2 {
		writeError(w, http.StatusBadRequest, "country_code must be an ISO 3166-1 alpha-2 code")
		return
	}
	count := 1
	if body.Count != nil {
		count = *body.Count
	}
	if count < 1 || count > 100 {
		writeError(w, http.StatusBadRequest, "count must be between 1 and 100")
		return
	}
	rng := rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	values := make([]string, 0, count)
	for range count {
		number, err := iban.Generate(rng, code)
		if err != nil {
			writeError(w, http.StatusBadRequest, "IBAN is not available for "+code)
			return
		}
		values = append(values, number)
	}
	writeJSON(w, http.StatusOK, map[string]any{
		"success":      true,
		"country_code": code,
		"ibans":        values,
		"total":        len(values),
	})
}

func (s *Server) country(w http.ResponseWriter, r *http.Request) {
	term := chi.URLParam(r, "search_term")
	hits, ok := country.Search(term)
	if !ok {
		writeError(w, http.StatusNotFound, "Country not found")
		return
	}
	list := make([]map[string]string, 0, len(hits))
	for _, hit := range hits {
		list = append(list, map[string]string{
			"iso_code": hit.ISO,
			"name":     hit.Name,
			"flag":     hit.Flag,
		})
	}
	writeJSON(w, http.StatusOK, map[string]any{
		"success":   true,
		"query":     term,
		"countries": list,
		"total":     len(list),
	})
}

func (s *Server) menu(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]any{
		"success": true,
		"endpoints": map[string]any{
			"health":  map[string]string{"method": "GET", "path": "/api/v1/health", "description": "API health check and system status"},
			"fake":    map[string]string{"method": "POST", "path": "/api/v1/fake", "description": "Generate fake user profile"},
			"gen":     map[string]string{"method": "POST", "path": "/api/v1/gen", "description": "Generate test card numbers"},
			"bin":     map[string]string{"method": "GET", "path": "/api/v1/bin/{bin_code}", "description": "Look up a BIN prefix"},
			"iban":    map[string]string{"method": "POST", "path": "/api/v1/iban", "description": "Generate test IBANs"},
			"country": map[string]string{"method": "GET", "path": "/api/v1/country/{search_term}", "description": "Search countries by code or name"},
			"menu":    map[string]string{"method": "GET", "path": "/api/v1/menu", "description": "List available endpoints"},
		},
	})
}

type fakeBody struct {
	CountryCode string `json:"country_code"`
	Seed        *int64 `json:"seed"`
}

func (s *Server) fake(w http.ResponseWriter, r *http.Request) {
	var body fakeBody
	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
		writeError(w, http.StatusBadRequest, "Invalid JSON body")
		return
	}
	code := body.CountryCode
	if strings.EqualFold(strings.TrimSpace(code), "random") || strings.TrimSpace(code) == "" {
		all := country.All()
		if len(all) == 0 {
			writeError(w, http.StatusBadRequest, "country_code is required")
			return
		}
		code = all[rand.IntN(len(all))]
	}
	code = country.Normalize(code)
	if !country.ValidISO(code) {
		writeError(w, http.StatusBadRequest, "country_code must be an ISO 3166-1 alpha-2 code or random")
		return
	}
	var rng *rand.Rand
	if body.Seed != nil {
		rng = rand.New(rand.NewPCG(uint64(*body.Seed), uint64(*body.Seed)))
	} else {
		rng = rand.New(rand.NewPCG(rand.Uint64(), rand.Uint64()))
	}
	if s.profiles == nil {
		writeError(w, http.StatusInternalServerError, "profile catalog unavailable")
		return
	}
	generated, err := s.profiles.Generate(code, rng, s.now())
	if err != nil {
		writeError(w, http.StatusBadRequest, err.Error())
		return
	}
	writeJSON(w, http.StatusOK, map[string]any{
		"success": true,
		"profile": generated,
	})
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
