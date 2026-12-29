# MockForgeBot Go API (first slice)

This is the start of the Go rewrite. It does **not** replace the Python API. `docker-compose.yml` is still the Python service with Postgres. It is not switched to Go or to MongoDB. Do not point production callers at this process until a later slice says so.

Card numbers from `POST /api/v1/gen` are format-valid test fixtures (Luhn, 16 digits). They are not for live payments.

## Run

From the repository root, with Go 1.23 or newer:

```bash
go run ./cmd/api
```

The process listens on `:8000`. It reads `app/bin-list-data.csv` (the file already in the repo; it is not copied). Override the path with `BIN_CSV_PATH`.

Optional environment:

| Name | Meaning |
|---|---|
| `ADDR` | Listen address. Default `:8000`. |
| `BIN_CSV_PATH` | BIN CSV. Default `app/bin-list-data.csv`. |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARN`, or `ERROR`. |
| `MONGODB_URI` | If set and MongoDB is reachable, documents in the bins collection override the CSV for that prefix at startup. If unset or unreachable, the process logs one line without the URI and keeps the CSV. Lookups stay on the in-memory map. |
| `MONGODB_DATABASE` | Database name. Default `mockforge`. |
| `MONGODB_BIN_COLLECTION` | Collection name. Default `bins`. |

A bins document is `{bin, type, network, bank, country, country_code}`. `bin_prefix` is accepted as an alias of `bin`. Issuer phone and URL are not stored.

A local `.env` is loaded when present and is not committed. Variables already set in the process win.

## Routes in this slice

| Method and path | What it does |
|---|---|
| `GET /` | Same JSON keys as the Python root (`name`, `version`, `description`, `docs`, `health`, `endpoints`). |
| `GET /api/v1/health` | `200`. Process is up. `checks.bin_index_size` is the number of loaded prefixes. Does not generate a profile. |
| `GET /api/v1/bin/{bin_code}` | `400` unless the code is 6 digits, `404` when the prefix is absent, `200` with `success`, `bin`, `type`, `network`, `bank`, `country`, `country_code`, `flag_emoji`, `updated_at`. Issuer phone and URL are not served. |
| `POST /api/v1/gen` | `bin`, `bins`, or `BIN\|MM\|YYYY\|CVV`. Quantity default 10, min 1, max 1000. PAN is 16 digits; the Luhn digit overwrites position 16. `execution_time` is seconds spent generating. |

Errors use `{"success": false, "error": "...", "detail": null}`.

Not registered yet (chi returns 404): `/api/v1/fake`, `/api/v1/iban`, `/api/v1/country/{search_term}`, `/api/v1/menu`, and `PUT` / `DELETE /api/v1/bin`. No Telegram process.

## Layout

```
cmd/api                 HTTP server
internal/config         env and godotenv
internal/httpapi        chi routes
internal/card           Luhn and the pattern language
internal/bin            CSV index and optional MongoDB override
```

```bash
go test ./...
```

## Not in this slice

Profiles, IBAN, country search, the bot, and BIN create/delete stay in Python. Output is not seeded to match Python.
