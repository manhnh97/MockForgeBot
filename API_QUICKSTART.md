# Quick Start Guide - FastAPI Mode

## Installation

```bash
pip install -r requirements.txt
```

## Running the API

### Option 1: Using the standalone script
```bash
python run_api.py
```

### Option 2: Using uvicorn directly
```bash
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### Option 3: With auto-reload (development)
```bash
python run_api.py --reload
```

## Access the API

Once running, visit:
- **API Root**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Quick Test

```bash
# Generate a fake profile
curl -X POST "http://localhost:8000/api/v1/fake" \
  -H "Content-Type: application/json" \
  -d '{"country_code": "US"}'

# Generate credit cards
curl -X POST "http://localhost:8000/api/v1/gen" \
  -H "Content-Type: application/json" \
  -d '{"bin": "415231", "quantity": 5}'

# Look up BIN
curl "http://localhost:8000/api/v1/bin/412236"

# Generate IBANs
curl -X POST "http://localhost:8000/api/v1/iban" \
  -H "Content-Type: application/json" \
  -d '{"country_codes": ["DE", "NL"], "count": 2}'
```

## Bot Integration

Your bot can now connect to the API instead of using Telegram directly:

```python
import requests

# Generate profile
response = requests.post(
    "http://localhost:8000/api/v1/fake",
    json={"country_code": "US"}
)
profile = response.json()["data"]
print(f"Name: {profile['full_name']}")
print(f"Email: {profile['email']}")
```

See [API.md](API.md) for complete documentation.

