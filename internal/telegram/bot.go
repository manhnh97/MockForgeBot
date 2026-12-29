package telegram

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"slices"
	"strconv"
	"strings"
	"time"

	tg "github.com/go-telegram/bot"
	"github.com/go-telegram/bot/models"
	"github.com/manhnh97/MockForgeBot/internal/bin"
	"github.com/manhnh97/MockForgeBot/internal/card"
)

const exportThreshold = 100

// Providers return display-ready profile/country text or individual IBAN values.
type ProfileGenerator interface {
	Profile(context.Context, string) (string, error)
}
type IBANGenerator interface {
	IBANs(context.Context, string, int) ([]string, error)
}
type CountryLookup interface {
	Country(context.Context, string) (string, error)
}

type Services struct {
	BINs      *bin.Index
	Profiles  ProfileGenerator
	IBAN      IBANGenerator
	Countries CountryLookup
}

func ValidateToken(token string) error {
	id, secret, found := strings.Cut(strings.TrimSpace(token), ":")
	if !found || !digits(id) || secret == "" {
		return errors.New("TELEGRAM_BOT_TOKEN is required")
	}
	return nil
}

func Run(ctx context.Context, token string, admins []int64, svc Services, log *slog.Logger) error {
	if err := ValidateToken(token); err != nil {
		return err
	}
	if log == nil {
		log = slog.New(slog.DiscardHandler)
	}
	var username string
	b, err := tg.New(strings.TrimSpace(token), tg.WithErrorsHandler(func(error) {
		// Transport errors can include the token in the API URL.
		log.Warn("Telegram Bot API request failed")
	}), tg.WithDefaultHandler(func(ctx context.Context, b *tg.Bot, u *models.Update) {
		m := u.Message
		if m == nil {
			return
		}
		fields := strings.Fields(m.Text)
		if len(fields) == 0 || !strings.HasPrefix(fields[0], "/") {
			return
		}
		name, target, addressed := strings.Cut(strings.ToLower(fields[0]), "@")
		if addressed && !strings.EqualFold(target, username) {
			return
		}
		result := svc.command(ctx, name, fields[1:], m)
		if len(result.lines) == 0 && len(result.files) == 0 {
			return
		}
		replyTo := &models.ReplyParameters{MessageID: m.ID}
		_, _ = b.SendChatAction(ctx, &tg.SendChatActionParams{ChatID: m.Chat.ID, Action: models.ChatActionTyping})
		for _, text := range messageChunks(result.lines) {
			_, err := b.SendMessage(ctx, &tg.SendMessageParams{ChatID: m.Chat.ID, Text: text, ReplyParameters: replyTo})
			if err != nil {
				log.Warn("Telegram reply failed")
				return
			}
		}
		for _, f := range result.files {
			_, err := b.SendDocument(ctx, &tg.SendDocumentParams{ChatID: m.Chat.ID, Document: &models.InputFileUpload{Filename: f.name, Data: strings.NewReader(f.data)}, Caption: f.caption, ReplyParameters: replyTo})
			if err != nil {
				log.Warn("Telegram file reply failed")
				return
			}
		}
		if result.notify && m.From != nil && !slices.Contains(admins, m.From.ID) {
			for _, id := range admins {
				_, err := b.SendMessage(ctx, &tg.SendMessageParams{ChatID: id, Text: fmt.Sprintf("Command: %s\nFrom: %s (ID %d)", name, userName(m.From), m.From.ID)})
				if err != nil {
					log.Warn("Telegram admin notification failed")
				}
			}
		}
	}))
	if err != nil {
		return errors.New("could not initialize Telegram bot")
	}
	me, err := b.GetMe(ctx)
	if err != nil {
		return errors.New("could not identify Telegram bot")
	}
	username = me.Username
	b.Start(ctx)
	return nil
}

type file struct{ name, data, caption string }
type reply struct {
	lines  []string
	files  []file
	notify bool
}

func text(s string) reply    { return reply{lines: strings.Split(s, "\n")} }
func success(s string) reply { r := text(s); r.notify = true; return r }

const menu = "📜 Quick Menu\n\n💳 BIN: /bin 412236\n🔐 Test cards: /gen 415231 10\n🏦 Test IBANs: /iban DE,NL 2\n📍 Fake profile: /fake US\n🌍 Country: /country US\n👤 Me: /me\n\nCards per BIN: 1–1000; file export above 100."

func (s Services) command(ctx context.Context, name string, args []string, m *models.Message) reply {
	switch name {
	case "/menu":
		return text(menu)
	case "/me":
		u := m.From
		if u == nil {
			return text("Unable to get user information.")
		}
		r := success(fmt.Sprintf("👤 Profile Info\n\nID: %d\nName: %s", u.ID, userName(u)))
		if u.Username != "" {
			r.lines = append(r.lines, "Username: @"+u.Username)
		}
		if u.LanguageCode != "" {
			r.lines = append(r.lines, "Language: "+u.LanguageCode)
		}
		return r
	case "/bin":
		if len(args) == 0 || len(args[0]) != 6 || !digits(args[0]) {
			return text("Usage: /bin 412236 (exactly six digits)")
		}
		return success("💳 BIN Information\n\n" + s.binInfo(args[0]))
	case "/gen":
		return s.generate(args)
	case "/fake":
		if len(args) == 0 {
			return text("Usage: /fake US (two-letter country code)")
		}
		code := normalizeCode(args[0])
		if !isoShape(code) {
			return text("Invalid country code. Example: /fake US")
		}
		if s.Profiles == nil {
			return text("Profile generation is not available yet.")
		}
		out, err := s.Profiles.Profile(ctx, code)
		if err != nil {
			return text("Could not generate a profile for that country.")
		}
		return success(out)
	case "/country":
		if len(args) == 0 {
			return text("Usage: /country US or /country United States")
		}
		if s.Countries == nil {
			return text("Country lookup is not available yet.")
		}
		out, err := s.Countries.Country(ctx, strings.Join(args, " "))
		if err != nil {
			return text("Country not found.")
		}
		return success(out)
	case "/iban":
		return s.ibans(ctx, args)
	}
	return reply{}
}

func userName(u *models.User) string {
	if name := strings.TrimSpace(u.FirstName + " " + u.LastName); name != "" {
		return name
	}
	return "User"
}

func digits(s string) bool {
	if s == "" {
		return false
	}
	for _, r := range s {
		if r < '0' || r > '9' {
			return false
		}
	}
	return true
}

func quantity(args []string, fallback, limit int) int {
	if len(args) < 2 {
		return fallback
	}
	n, err := strconv.Atoi(args[1])
	if err != nil {
		return fallback
	}
	return max(1, min(n, limit))
}

func parseGen(args []string) ([]string, int) {
	if len(args) == 0 {
		return nil, 10
	}
	input := args[0]
	count := quantity(args, 10, 1000)
	if strings.Contains(input, "|") {
		fields := strings.Split(input, "|")
		if len(fields) == 4 && panPattern(fields[0], false) {
			return []string{input}, count
		}
		return nil, count
	}
	var accepted []string
	for _, item := range strings.Split(input, ",") {
		if panPattern(item, true) && (!strings.Contains(input, ",") || strings.Trim(item, "xX") != "") {
			accepted = append(accepted, item)
		}
	}
	return accepted, count
}

func panPattern(s string, bare bool) bool {
	if s == "" || (bare && (len(s) < 6 || (digits(s) && len(s) > 15))) {
		return false
	}
	for _, r := range s {
		if (r < '0' || r > '9') && r != 'x' && r != 'X' {
			return false
		}
	}
	return true
}

func exportCards(count int) bool { return count >= exportThreshold }

func (s Services) generate(args []string) reply {
	patterns, count := parseGen(args)
	if len(patterns) == 0 {
		return text("Usage: /gen BIN[,BIN...] [quantity] or /gen BIN|MM|YYYY|CVV [quantity]")
	}
	start := time.Now()
	r := success("🎲 Generate Test Cards")
	if exportCards(count) {
		r.lines = nil
	}
	for i, p := range patterns {
		batch, err := card.FromRequest(card.Request{Bin: &p, Quantity: &count})
		if err != nil {
			return text("Could not generate cards. Check the pattern.")
		}
		lines := make([]string, 0, len(batch.Cards))
		for _, c := range batch.Cards {
			lines = append(lines, strings.Join([]string{c.PAN, c.ExpiryMonth, c.ExpiryYear, c.CVV}, "|"))
		}
		if exportCards(count) {
			r.files = append(r.files, file{fmt.Sprintf("bin_%s_%s_%d.txt", batch.BinPrefix, start.Format("20060102_150405"), i+1), strings.Join(lines, "\n"), fmt.Sprintf("Generated %d test cards • BIN: %s", len(lines), batch.BinPrefix)})
		} else {
			r.lines = append(r.lines, lines...)
			if len(patterns) == 1 {
				r.lines = append(r.lines, "", s.binInfo(batch.BinPrefix))
			}
		}
	}
	return r
}

func (s Services) binInfo(prefix string) string {
	info, _ := s.BINs.Lookup(prefix)
	val := func(s string) string {
		if s == "" {
			return "Unknown"
		}
		return s
	}
	return fmt.Sprintf("BIN: %s\nType: %s\nNetwork: %s\nBank: %s\nCountry: %s (%s)", prefix, val(info.Type), val(info.Network), val(info.Bank), val(info.Country), val(info.CountryCode))
}

func parseIBAN(args []string) ([]string, int) {
	count := quantity(args, 1, 50)
	var codes []string
	if len(args) == 0 {
		return codes, count
	}
	for _, code := range strings.Split(args[0], ",") {
		if code = strings.ToUpper(strings.TrimSpace(code)); code != "" {
			codes = append(codes, code)
		}
		if len(codes) == 10 {
			break
		}
	}
	return codes, count
}

func normalizeCode(code string) string {
	code = strings.ToUpper(code)
	if code == "UK" {
		return "GB"
	}
	return code
}

func isoShape(code string) bool {
	return len(code) == 2 && code[0] >= 'A' && code[0] <= 'Z' && code[1] >= 'A' && code[1] <= 'Z'
}

func (s Services) ibans(ctx context.Context, args []string) reply {
	codes, count := parseIBAN(args)
	if len(codes) == 0 {
		return text("Usage: /iban COUNTRY[,COUNTRY...] [count], e.g. /iban DE,NL 2")
	}
	if s.IBAN == nil {
		return text("IBAN generation is not available yet.")
	}
	r := success("🏦 Test IBANs")
	var issues []string
	for _, raw := range codes {
		code := normalizeCode(raw)
		if !isoShape(code) {
			issues = append(issues, raw+": invalid ISO code")
			continue
		}
		values, err := s.IBAN.IBANs(ctx, code, count)
		if err != nil {
			issues = append(issues, code+": unavailable")
			continue
		}
		for _, value := range values {
			r.lines = append(r.lines, code+" "+value)
		}
	}
	if len(issues) > 0 {
		r.lines = append(r.lines, "", "⚠️ Issues")
		r.lines = append(r.lines, issues...)
	}
	return r
}

func messageChunks(lines []string) []string {
	// Stay below Telegram's message limit even with multibyte text.
	const limit = 4000
	var chunks []string
	var current strings.Builder
	flush := func() {
		if current.Len() == 0 {
			return
		}
		chunks = append(chunks, current.String())
		current.Reset()
	}
	for _, line := range lines {
		if current.Len() > 0 && current.Len()+1+len(line) > limit {
			flush()
		}
		if current.Len() > 0 {
			current.WriteByte('\n')
		}
		for _, r := range line {
			if current.Len() >= limit-3 {
				flush()
			}
			current.WriteRune(r)
		}
	}
	flush()
	return chunks
}
