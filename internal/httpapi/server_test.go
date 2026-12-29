package httpapi

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strconv"
	"sync"
	"testing"
	"time"

	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/card"
)

func testServer(t *testing.T) *Server {
	t.Helper()
	const sample = "BIN,Brand,Type,Category,Issuer,IssuerPhone,IssuerUrl,isoCode2,isoCode3,CountryName\n" +
		"457173,VISA/DANKORT,DEBIT,CLASSIC,VESTJYSK BANK A/S,,,DK,DNK,DENMARK\n" +
		"625814,CHINA UNION PAY,CREDIT,BUSINESS,\"SAMSUNG CARD CO., LTD.\",,,KR,KOR,\"KOREA, REPUBLIC OF\"\n"
	idx, err := bin.LoadCSVReader(bytes.NewReader([]byte(sample)))
	if err != nil {
		t.Fatal(err)
	}
	s := New(nil, idx)
	s.now = func() time.Time { return time.Date(2026, 12, 29, 0, 0, 0, 0, time.UTC) }
	return s
}

func TestRootAndHealth(t *testing.T) {
	s := testServer(t)
	h := s.Handler()

	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/", nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("root status %d", rec.Code)
	}
	var root map[string]any
	if err := json.Unmarshal(rec.Body.Bytes(), &root); err != nil {
		t.Fatal(err)
	}
	for _, key := range []string{"name", "version", "description", "docs", "health", "endpoints"} {
		if _, ok := root[key]; !ok {
			t.Fatalf("missing root key %s", key)
		}
	}
	if root["name"] != "MockForgeBot API" || root["version"] != "1.0.0" || root["health"] != "/api/v1/health" {
		t.Fatalf("root %#v", root)
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/v1/health", nil))
	if rec.Code != http.StatusOK {
		t.Fatalf("health %d %s", rec.Code, rec.Body.String())
	}
	var health struct {
		Status string         `json:"status"`
		Checks map[string]any `json:"checks"`
	}
	if err := json.Unmarshal(rec.Body.Bytes(), &health); err != nil {
		t.Fatal(err)
	}
	if health.Status != "up" {
		t.Fatalf("status %s", health.Status)
	}
	if health.Checks["bin_index_size"].(float64) != 2 {
		t.Fatalf("size %#v", health.Checks)
	}
}

func TestBINStatuses(t *testing.T) {
	h := testServer(t).Handler()
	cases := []struct {
		path   string
		status int
	}{
		{"/api/v1/bin/12", http.StatusBadRequest},
		{"/api/v1/bin/45717", http.StatusBadRequest},
		{"/api/v1/bin/abcdef", http.StatusBadRequest},
		{"/api/v1/bin/000000", http.StatusNotFound},
		{"/api/v1/bin/457173", http.StatusOK},
		{"/api/v1/bin/625814", http.StatusOK},
	}
	for _, tc := range cases {
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, tc.path, nil))
		if rec.Code != tc.status {
			t.Fatalf("%s status %d body %s", tc.path, rec.Code, rec.Body.String())
		}
		var body map[string]any
		if err := json.Unmarshal(rec.Body.Bytes(), &body); err != nil {
			t.Fatal(err)
		}
		if tc.status != http.StatusOK {
			if body["success"] != false || body["detail"] != nil || body["error"] == "" {
				t.Fatalf("error envelope %#v", body)
			}
			continue
		}
		for _, key := range []string{"success", "bin", "type", "network", "bank", "country", "country_code", "flag_emoji", "updated_at"} {
			if _, ok := body[key]; !ok {
				t.Fatalf("%s missing %s in %#v", tc.path, key, body)
			}
		}
		if _, ok := body["issuer_phone"]; ok {
			t.Fatal("must not serve issuer phone")
		}
	}

	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/v1/bin/457173", nil))
	var body map[string]any
	_ = json.Unmarshal(rec.Body.Bytes(), &body)
	if body["network"] != "VISA/DANKORT" || body["bank"] != "VESTJYSK BANK A/S" || body["country_code"] != "DK" || body["type"] != "DEBIT" {
		t.Fatalf("%#v", body)
	}
	if body["flag_emoji"] != flagEmoji("DK") {
		t.Fatalf("flag %v", body["flag_emoji"])
	}
}

func TestGenTenValidAndBounds(t *testing.T) {
	h := testServer(t).Handler()

	rec := postJSON(h, "/api/v1/gen", map[string]any{"bin": "457173"})
	if rec.Code != http.StatusOK {
		t.Fatalf("gen %d %s", rec.Code, rec.Body.String())
	}
	var resp struct {
		Success       bool    `json:"success"`
		Total         int     `json:"total"`
		BinPrefix     string  `json:"bin_prefix"`
		ExecutionTime float64 `json:"execution_time"`
		Cards         []struct {
			Card        string `json:"card"`
			ExpiryMonth string `json:"expiry_month"`
			ExpiryYear  string `json:"expiry_year"`
			CVV         string `json:"cvv"`
			BIN         string `json:"bin"`
		} `json:"cards"`
	}
	if err := json.Unmarshal(rec.Body.Bytes(), &resp); err != nil {
		t.Fatal(err)
	}
	if !resp.Success || resp.Total != 10 || len(resp.Cards) != 10 || resp.BinPrefix != "457173" {
		t.Fatalf("%+v", resp)
	}
	if resp.ExecutionTime < 0 {
		t.Fatalf("execution_time %v", resp.ExecutionTime)
	}
	for _, c := range resp.Cards {
		if len(c.Card) != 16 || !card.Valid(c.Card) || c.Card[:6] != "457173" || c.BIN != "457173" {
			t.Fatalf("bad card %+v", c)
		}
		if len(c.ExpiryMonth) != 2 || len(c.ExpiryYear) != 4 || len(c.CVV) != 3 {
			t.Fatalf("shape %+v", c)
		}
		year, _ := strconv.Atoi(c.ExpiryYear)
		if year < 2026 || year > 2031 {
			t.Fatalf("year %s", c.ExpiryYear)
		}
	}

	for _, body := range []map[string]any{
		{},
		{"quantity": 10},
		{"bins": []string{}},
	} {
		rec = postJSON(h, "/api/v1/gen", body)
		assertError(t, rec, http.StatusBadRequest, "Either 'bin' or 'bins' must be provided")
	}
	rec = postJSON(h, "/api/v1/gen", map[string]any{"bin": "457173", "quantity": 0})
	assertError(t, rec, http.StatusBadRequest, "quantity must be between 1 and 1000")
	rec = postJSON(h, "/api/v1/gen", map[string]any{"bin": "457173", "quantity": 1001})
	assertError(t, rec, http.StatusBadRequest, "quantity must be between 1 and 1000")

	rec = postJSON(h, "/api/v1/gen", map[string]any{"bin": "625814xxxxxx|12|2030|123", "quantity": 1})
	if rec.Code != http.StatusOK {
		t.Fatal(rec.Body.String())
	}
	var fixed struct {
		Cards []struct {
			Card        string `json:"card"`
			ExpiryMonth string `json:"expiry_month"`
			ExpiryYear  string `json:"expiry_year"`
			CVV         string `json:"cvv"`
		} `json:"cards"`
	}
	_ = json.Unmarshal(rec.Body.Bytes(), &fixed)
	if fixed.Cards[0].ExpiryMonth != "12" || fixed.Cards[0].ExpiryYear != "2030" || fixed.Cards[0].CVV != "123" {
		t.Fatalf("%+v", fixed.Cards[0])
	}
	if !card.Valid(fixed.Cards[0].Card) {
		t.Fatal(fixed.Cards[0].Card)
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPut, "/api/v1/bin/457173", nil))
	if rec.Code != http.StatusNotFound && rec.Code != http.StatusMethodNotAllowed {
		t.Fatalf("unimplemented route status %d", rec.Code)
	}
}

func TestParallelGen(t *testing.T) {
	h := testServer(t).Handler()
	var wg sync.WaitGroup
	errc := make(chan string, 50)
	for i := 0; i < 50; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			rec := postJSON(h, "/api/v1/gen", map[string]any{"bin": "457173", "quantity": 10})
			if rec.Code != http.StatusOK {
				errc <- rec.Body.String()
				return
			}
			var resp struct {
				Cards []struct {
					Card string `json:"card"`
				} `json:"cards"`
			}
			if err := json.Unmarshal(rec.Body.Bytes(), &resp); err != nil {
				errc <- err.Error()
				return
			}
			if len(resp.Cards) != 10 {
				errc <- "short batch"
			}
			for _, c := range resp.Cards {
				if !card.Valid(c.Card) {
					errc <- c.Card
				}
			}
		}()
	}
	wg.Wait()
	close(errc)
	for msg := range errc {
		t.Error(msg)
	}
}

func postJSON(h http.Handler, path string, body any) *httptest.ResponseRecorder {
	raw, _ := json.Marshal(body)
	req := httptest.NewRequest(http.MethodPost, path, bytes.NewReader(raw))
	req.Header.Set("Content-Type", "application/json")
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, req)
	return rec
}

func assertError(t *testing.T, rec *httptest.ResponseRecorder, status int, msg string) {
	t.Helper()
	if rec.Code != status {
		t.Fatalf("status %d body %s", rec.Code, rec.Body.String())
	}
	var body struct {
		Success bool    `json:"success"`
		Error   string  `json:"error"`
		Detail  *string `json:"detail"`
	}
	if err := json.Unmarshal(rec.Body.Bytes(), &body); err != nil {
		t.Fatal(err)
	}
	if body.Success || body.Detail != nil || body.Error != msg {
		t.Fatalf("envelope %+v", body)
	}
}
