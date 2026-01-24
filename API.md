# MockForgeBot API Documentation

REST API for generating fake user profiles, credit cards, IBANs, and BIN information.

## Quick Start

### Running the API Server

```bash
# Using the standalone script
python run_api.py

# Using uvicorn directly
uvicorn app.api:app --host 0.0.0.0 --port 8000

# With auto-reload for development
python run_api.py --reload

# Custom host and port
python run_api.py --host 127.0.0.1 --port 8080
```

### API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Endpoints

### 1. Generate Fake Profile

**POST** `/api/v1/fake`  
**GET** `/api/v1/fake?country_code=US`

Generate a fake user profile for the specified country.

**Request Body:**
```json
{
  "country_code": "US",  // or "random" for random country
  "seed": 12345  // optional, for deterministic generation
}
```

**Query Parameters (GET):**
- `country_code`: ISO 3166-1 alpha-2 country code (e.g., "US", "FR", "JP") or "random"
- `seed`: Optional integer for deterministic generation

**Response:**
```json
{
  "success": true,
  "data": {
    "country_iso_code": "US",
    "country_name": "United States",
    "full_name": "John Doe",
    "email": "john.doe@example.com",
    "city": "New York",
    "state_or_region": "New York",
    "gender": "male",
    "birthday": "1985-05-15",
    "phone": "+12125551234",
    "street_address": "123 Main St",
    "postal_code": "10001"
  },
  "country_code": "US",
  "country_name": "United States"
}
```

**Example:**
```bash
# Generate profile for specific country
curl -X POST "http://localhost:8000/api/v1/fake" \
  -H "Content-Type: application/json" \
  -d '{"country_code": "US"}'

# Generate profile for random country
curl -X POST "http://localhost:8000/api/v1/fake" \
  -H "Content-Type: application/json" \
  -d '{"country_code": "random"}'

# GET method with random country
curl "http://localhost:8000/api/v1/fake?country_code=random"
```

### 1a. Generate Random Country Profile

**GET** `/api/v1/fake/random`  
**POST** `/api/v1/fake/random`

Generate a fake user profile for a randomly selected country. This is a convenience endpoint that automatically selects a random country from all supported countries.

**Query Parameters (GET):**
- `seed`: Optional integer for deterministic generation

**Request Body (POST):**
```json
{
  "seed": 12345  // optional, for deterministic generation
}
```

**Response:**
Same format as `/api/v1/fake` endpoint.

**Example:**
```bash
# GET request
curl "http://localhost:8000/api/v1/fake/random"

# POST request
curl -X POST "http://localhost:8000/api/v1/fake/random" \
  -H "Content-Type: application/json"

# With seed
curl -X POST "http://localhost:8000/api/v1/fake/random" \
  -H "Content-Type: application/json" \
  -d '{"seed": 12345}'
```

### 2. Generate Test Cards

**POST** `/api/v1/gen`

Generate test credit card numbers with BIN pattern.

**Request Body:**
```json
{
  "bin": "415231",
  "quantity": 10,
  "pattern": "415231xxxx|xx|2025|xxx"  // optional
}
```

**Or for multiple BINs:**
```json
{
  "bins": ["415231", "412236", "625814"],
  "quantity": 10
}
```

**Response:**
```json
{
  "success": true,
  "cards": [
    {
      "card": "4152311234567890",
      "expiry_month": "12",
      "expiry_year": "2025",
      "cvv": "123",
      "bin": "415231"
    }
  ],
  "total": 10,
  "bin_prefix": "415231",
  "execution_time": 0.05
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/gen" \
  -H "Content-Type: application/json" \
  -d '{"bin": "415231", "quantity": 10}'
```

### 3. Look up BIN Information

**GET** `/api/v1/bin/{bin_code}`

Look up BIN (Bank Identification Number) information.

**Path Parameters:**
- `bin_code`: 6-digit BIN code

**Response:**
```json
{
  "success": true,
  "bin": "412236",
  "type": "Credit",
  "network": "Visa",
  "level": "Classic",
  "bank": "Chase Bank",
  "country": "United States",
  "country_code": "US",
  "flag_emoji": "🇺🇸"
}
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/bin/412236"
```

### 4. Generate IBANs

**POST** `/api/v1/iban`

Generate IBANs for one or multiple country codes.

**Request Body:**
```json
{
  "country_codes": ["DE", "NL", "GB"],
  "count": 2
}
```

**Response:**
```json
{
  "success": true,
  "ibans": [
    {
      "iso": "DE",
      "iban": "DE89370400440532013000",
      "country_name": "Germany",
      "flag": "🇩🇪"
    }
  ],
  "errors": []
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/iban" \
  -H "Content-Type: application/json" \
  -d '{"country_codes": ["DE", "NL"], "count": 2}'
```

### 5. Look up Country Information

**GET** `/api/v1/country/{search_term}`

Look up country information by name or ISO code.

**Path Parameters:**
- `search_term`: Country name or ISO code

**Response:**
```json
{
  "success": true,
  "search_term": "US",
  "results": [
    {
      "iso_code": "US",
      "country_name": "United States",
      "flag_emoji": "🇺🇸"
    }
  ],
  "count": 1
}
```

**Example:**
```bash
curl "http://localhost:8000/api/v1/country/US"
curl "http://localhost:8000/api/v1/country/United%20States"
```

### 6. Get API Menu

**GET** `/api/v1/menu`

Get list of all available API endpoints.

**Response:**
```json
{
  "success": true,
  "endpoints": {
            "fake": {
                "method": "POST/GET",
                "path": "/api/v1/fake",
                "description": "Generate fake user profile (supports 'random' as country_code)"
            },
            "fake_random": {
                "method": "GET/POST",
                "path": "/api/v1/fake/random",
                "description": "Generate fake user profile for random country"
            },
    ...
  }
}
```

## Error Responses

All endpoints return errors in the following format:

```json
{
  "success": false,
  "error": "Error message",
  "detail": "Additional error details (optional)"
}
```

**HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found
- `500`: Internal Server Error

## Supported Countries

The API supports 70+ countries for profile generation. See the main README for the complete list.

## Rate Limiting

Currently, there is no rate limiting implemented. Consider implementing rate limiting in production environments.

## Authentication

Currently, the API does not require authentication. Consider adding API keys or OAuth2 for production use.

## Examples

### Python Example

```python
import requests

# Generate a fake profile
response = requests.post(
    "http://localhost:8000/api/v1/fake",
    json={"country_code": "US"}
)
profile = response.json()
print(profile["data"]["full_name"])

# Generate credit cards
response = requests.post(
    "http://localhost:8000/api/v1/gen",
    json={"bin": "415231", "quantity": 5}
)
cards = response.json()
for card in cards["cards"]:
    print(f"{card['card']}|{card['expiry_month']}|{card['expiry_year']}|{card['cvv']}")
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

// Generate a fake profile
const response = await axios.post('http://localhost:8000/api/v1/fake', {
  country_code: 'US'
});
console.log(response.data.data.full_name);

// Generate credit cards
const cardsResponse = await axios.post('http://localhost:8000/api/v1/gen', {
  bin: '415231',
  quantity: 5
});
cardsResponse.data.cards.forEach(card => {
  console.log(`${card.card}|${card.expiry_month}|${card.expiry_year}|${card.cvv}`);
});
```

## Docker

The API can be run in Docker. Update the Dockerfile or docker-compose.yml to use the API entry point:

```yaml
# docker-compose.yml
services:
  api:
    build: .
    command: uvicorn app.api:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
```

