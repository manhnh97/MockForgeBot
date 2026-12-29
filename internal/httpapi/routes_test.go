package httpapi

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"

	bankiban "github.com/jbub/banking/iban"
)

func TestIBANCountryMenuFake(t *testing.T) {
	h := testServer(t).Handler()

	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/api/v1/iban", strings.NewReader(`{"country_code":"DE","count":2}`)))
	if rec.Code != http.StatusOK {
		t.Fatalf("iban %d %s", rec.Code, rec.Body.String())
	}
	var ibanResp struct {
		Success bool     `json:"success"`
		IBANs   []string `json:"ibans"`
		Total   int      `json:"total"`
	}
	_ = json.Unmarshal(rec.Body.Bytes(), &ibanResp)
	if !ibanResp.Success || ibanResp.Total != 2 || len(ibanResp.IBANs) != 2 {
		t.Fatalf("%+v", ibanResp)
	}
	for _, number := range ibanResp.IBANs {
		if err := bankiban.Validate(number); err != nil {
			t.Fatal(number, err)
		}
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/api/v1/iban", strings.NewReader(`{"country_code":"US"}`)))
	if rec.Code != http.StatusBadRequest {
		t.Fatalf("us iban %d", rec.Code)
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/v1/country/VN", nil))
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"iso_code":"VN"`) {
		t.Fatalf("country %d %s", rec.Code, rec.Body.String())
	}
	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/v1/country/zzzz-not-a-country", nil))
	if rec.Code != http.StatusNotFound {
		t.Fatalf("country miss %d", rec.Code)
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodGet, "/api/v1/menu", nil))
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), "/api/v1/fake") {
		t.Fatalf("menu %d %s", rec.Code, rec.Body.String())
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/api/v1/fake", strings.NewReader(`{"country_code":"DE","seed":7}`)))
	if rec.Code != http.StatusOK {
		t.Fatalf("fake %d %s", rec.Code, rec.Body.String())
	}
	var fakeResp struct {
		Profile map[string]string `json:"profile"`
	}
	_ = json.Unmarshal(rec.Body.Bytes(), &fakeResp)
	for _, key := range []string{"country_iso_code", "country_name", "full_name", "city", "state_or_region", "gender", "birthday", "phone", "street_address", "postal_code"} {
		if fakeResp.Profile[key] == "" {
			t.Fatalf("missing %s in %+v", key, fakeResp.Profile)
		}
	}
	if fakeResp.Profile["country_iso_code"] != "DE" {
		t.Fatal(fakeResp.Profile["country_iso_code"])
	}

	rec = httptest.NewRecorder()
	h.ServeHTTP(rec, httptest.NewRequest(http.MethodPost, "/api/v1/fake", strings.NewReader(`{"country_code":"SB","seed":1}`)))
	if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), `"country_iso_code":"SB"`) {
		t.Fatalf("sb %d %s", rec.Code, rec.Body.String())
	}
}
