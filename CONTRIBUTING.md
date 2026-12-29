# Contributing

MockForgeBot generates fake identities, test card numbers, and test IBANs so other projects can be fit-tested. The numbers are format-valid fixtures. They are not for live payments, and this project does not check cards or verify identities.

Be considerate, assume good faith, and keep discussion on the change.

## Help that is useful

- A dedicated country table for a country that still uses the generic filler. The dedicated tables are `internal/profile/data/dedicated.json`. SB has no table and must stay generic.
- A failing test for a BIN or IBAN edge case.
- A correction to the docs.

Please do not add live-payment, KYC, or card-checking features.

## Set up

`go.mod` requires Go 1.27. Copy `.env.example` to `.env` and fill in your own values. Never commit `.env`.

```bash
cp .env.example .env
go test ./...
```

## Propose a change

Fork the repository, branch from `master`, and open a pull request. Do not push to `master`. Keep one concern per pull request, and run `go test ./...` before you open it.

## What a good pull request looks like

- A short title.
- A note saying what changed and why.
- Tests for the behavior you changed.
- No secrets and no new Python.

## Review

Manhihi reviews pull requests. There is no promised response time.
