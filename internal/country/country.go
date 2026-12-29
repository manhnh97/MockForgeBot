// Package country looks up ISO 3166-1 names and flag emoji.
//
// Search follows the Python route: a two-letter code is an exact alpha-2
// hit, anything else is a case-insensitive substring of the country name,
// capped at 20 results. UK, EN, and SU are the same aliases Python accepts.
package country

import (
	"strings"
	"unicode"

	"github.com/biter777/countries"
)

const maxResults = 20

// Info is one country search hit.
type Info struct {
	ISO  string
	Name string
	Flag string
}

var aliases = map[string]string{
	"UK": "GB",
	"EN": "GB",
	"SU": "RU",
}

// Normalize applies the Python aliases and returns an uppercased code.
func Normalize(code string) string {
	code = strings.ToUpper(strings.TrimSpace(code))
	if mapped, ok := aliases[code]; ok {
		return mapped
	}
	return code
}

// ValidISO reports a two-letter code that this dataset knows.
func ValidISO(code string) bool {
	code = Normalize(code)
	if len(code) != 2 || !isAlpha(code) {
		return false
	}
	info := countries.ByName(code).Info()
	return info != nil && info.Alpha2 == code
}

// Name returns the English country name, or the code when it is unknown.
func Name(code string) string {
	code = Normalize(code)
	info := countries.ByName(code).Info()
	if info == nil || info.Name == "" {
		return code
	}
	return info.Name
}

// Flag is the regional-indicator emoji for a two-letter code.
func Flag(code string) string {
	code = Normalize(code)
	if len(code) != 2 {
		return ""
	}
	return string([]rune{rune(code[0]) + 127397, rune(code[1]) + 127397})
}

// All returns every ISO alpha-2 code in the dataset.
func All() []string {
	all := countries.AllInfo()
	out := make([]string, 0, len(all))
	for _, info := range all {
		if info == nil || len(info.Alpha2) != 2 {
			continue
		}
		out = append(out, info.Alpha2)
	}
	return out
}

// Search matches an alpha-2 code exactly, otherwise a name substring.
// The boolean is false when nothing matches.
func Search(term string) ([]Info, bool) {
	term = strings.TrimSpace(term)
	if len(term) == 2 && isAlpha(term) {
		code := Normalize(term)
		info := countries.ByName(code).Info()
		if info != nil && info.Alpha2 == code {
			return []Info{{ISO: code, Name: info.Name, Flag: Flag(code)}}, true
		}
	}
	needle := strings.ToLower(term)
	if needle == "" {
		return nil, false
	}
	var hits []Info
	for _, info := range countries.AllInfo() {
		if info == nil || len(info.Alpha2) != 2 {
			continue
		}
		if strings.Contains(strings.ToLower(info.Name), needle) {
			hits = append(hits, Info{ISO: info.Alpha2, Name: info.Name, Flag: Flag(info.Alpha2)})
			if len(hits) == maxResults {
				break
			}
		}
	}
	if len(hits) == 0 {
		mapped := Normalize(strings.ToUpper(term))
		if mapped != strings.ToUpper(term) {
			info := countries.ByName(mapped).Info()
			if info != nil && info.Alpha2 == mapped {
				hits = append(hits, Info{ISO: mapped, Name: info.Name, Flag: Flag(mapped)})
			}
		}
	}
	return hits, len(hits) > 0
}

func isAlpha(s string) bool {
	for _, r := range s {
		if !unicode.IsLetter(r) {
			return false
		}
	}
	return s != ""
}
