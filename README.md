# MockForgeBot

A Go service that generates fake identities, test card numbers, IBANs, and BIN lookups for fit-testing other projects. Nothing it returns is a real customer or a payable instrument.

## Run

`go.mod` requires Go 1.27.

Copy the template before the bot or Compose, then fill `TELEGRAM_BOT_TOKEN` and `MONGODB_URI` in `.env`. `.env` is never committed.

```bash
cp .env.example .env
go run ./cmd/api
```

The API listens on `:8000`. Docker publishes that as host port `8080` (`API_PORT`). Callers use `http://192.100.60.104:8080`.

```bash
docker compose up --build
```

Compose starts the API, the Telegram bot, and MongoDB. An empty `MONGODB_URI` serves the CSV only.

## Environment

| Name | Meaning |
|---|---|
| `ADDR` | Listen address. Default `:8000`. |
| `BIN_CSV_PATH` | BIN CSV. Default `app/bin-list-data.csv`. |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARN`, or `ERROR`. |
| `MONGODB_URI` | Optional. When set and reachable, the `bins` collection replaces CSV rows for those prefixes once, before listen. When unset or down, the process logs one line without the URI and serves the CSV. |
| `MONGODB_DATABASE` | Default `mockforge`. |
| `MONGODB_BIN_COLLECTION` | Default `bins`. |
| `TELEGRAM_BOT_TOKEN` | Required for `cmd/bot` only. Bot API, not MTProto. |
| `ADMIN_IDS` | Comma-separated Telegram user ids that receive command metadata. |

A bins document is `{bin, type, network, bank, country, country_code}`. `bin_prefix` is accepted as an alias of `bin`. A local `.env` is loaded when present and is not committed. Variables already set in the process win.

## HTTP routes

| Method and path | What it does |
|---|---|
| `GET /` | Service name, version, and the endpoint index. |
| `GET /api/v1/health` | `200`. Process is up. `checks.bin_index_size` is the number of loaded prefixes. |
| `GET /api/v1/bin/{bin_code}` | `400` unless the code is 6 digits, `404` when the prefix is absent, otherwise `200` with `bin`, `type`, `network`, `bank`, `country`, `country_code`, `flag_emoji`, `updated_at`. |
| `POST /api/v1/gen` | `bin`, `bins`, or a `BIN|MM|YYYY|CVV` pattern. Quantity default 10, min 1, max 1000. PAN is 16 digits and the Luhn digit overwrites position 16. |
| `POST /api/v1/fake` | `country_code` (ISO alpha-2 or `random`) and optional `seed`. Returns the ten profile fields. |
| `POST /api/v1/iban` | `country_code` and optional `count` (1-100). `400` when the country has no IBAN. |
| `GET /api/v1/country/{search_term}` | Exact alpha-2, otherwise a name substring, at most 20 hits. `404` when nothing matches. |
| `GET /api/v1/menu` | The endpoint list. |

Eighty-six countries use dedicated name and place tables. Every other ISO country, including SB, uses the generic filler. Output is not seeded to match the old Python process.

## Telegram bot

`cmd/bot` is a second process. It uses the Bot API only. `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` are read for compatibility and are not used.

| Command | What it does |
|---|---|
| `/menu` | Command list. |
| `/bin 412236` | BIN lookup. |
| `/gen 415231 10` | Test cards. A file is returned above 100. |
| `/iban DE,NL 2` | Test IBANs. |
| `/fake US` | Fake profile. |
| `/country US` | Country search. |
| `/me` | Caller id. |

## Test

```bash
go test ./...
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Useful help is a dedicated country table for a country that still uses the generic filler, a failing test for a BIN or IBAN edge case, and a doc correction.
