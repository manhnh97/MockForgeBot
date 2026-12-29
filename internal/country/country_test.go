package country

import "testing"

func TestSearchHitAndMiss(t *testing.T) {
	hits, ok := Search("VN")
	if !ok || len(hits) != 1 || hits[0].ISO != "VN" || hits[0].Name == "" || hits[0].Flag == "" {
		t.Fatalf("%+v ok=%v", hits, ok)
	}
	hits, ok = Search("united")
	if !ok || len(hits) == 0 || len(hits) > 20 {
		t.Fatalf("name search %+v ok=%v", hits, ok)
	}
	if _, ok = Search("zzzz-not-a-country"); ok {
		t.Fatal("expected a miss")
	}
}

func TestAlias(t *testing.T) {
	if Normalize("UK") != "GB" || !ValidISO("UK") {
		t.Fatal(Normalize("UK"), ValidISO("UK"))
	}
}
