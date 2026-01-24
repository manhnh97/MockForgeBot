# Generating Fake Data for Random Countries

This guide explains how to generate fake user profiles for random countries from another VPS or server.

## Overview

The MockForgeBot API now supports generating fake profiles for random countries. You can use this feature in three ways:

1. **Dedicated Random Endpoint**: `/api/v1/fake/random` (recommended)
2. **Using "random" as country_code**: `/api/v1/fake` with `country_code: "random"`
3. **Client-side random selection**: Get list of countries and randomly select one

## Method 1: Dedicated Random Endpoint (Recommended)

### GET Request

```bash
# Simple random country
curl "http://your-vps-ip:8000/api/v1/fake/random"

# With seed for deterministic results
curl "http://your-vps-ip:8000/api/v1/fake/random?seed=12345"
```

### POST Request

```bash
# Simple random country
curl -X POST "http://your-vps-ip:8000/api/v1/fake/random" \
  -H "Content-Type: application/json"

# With seed for deterministic results
curl -X POST "http://your-vps-ip:8000/api/v1/fake/random" \
  -H "Content-Type: application/json" \
  -d '{"seed": 12345}'
```

### Python Example

```python
import requests

# Your VPS API endpoint
API_URL = "http://your-vps-ip:8000/api/v1/fake/random"

# Generate random country profile
response = requests.post(API_URL)
profile = response.json()

print(f"Country: {profile['country_name']} ({profile['country_code']})")
print(f"Name: {profile['data']['full_name']}")
print(f"Email: {profile['data']['email']}")
print(f"Phone: {profile['data']['phone']}")
print(f"Address: {profile['data']['street_address']}")
print(f"City: {profile['data']['city']}")
print(f"Postal Code: {profile['data']['postal_code']}")
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

const API_URL = 'http://your-vps-ip:8000/api/v1/fake/random';

// Generate random country profile
axios.post(API_URL)
  .then(response => {
    const profile = response.data;
    console.log(`Country: ${profile.country_name} (${profile.country_code})`);
    console.log(`Name: ${profile.data.full_name}`);
    console.log(`Email: ${profile.data.email}`);
    console.log(`Phone: ${profile.data.phone}`);
  })
  .catch(error => {
    console.error('Error:', error.message);
  });
```

## Method 2: Using "random" as Country Code

You can also use the standard `/api/v1/fake` endpoint with `country_code: "random"`:

```bash
# GET request
curl "http://your-vps-ip:8000/api/v1/fake?country_code=random"

# POST request
curl -X POST "http://your-vps-ip:8000/api/v1/fake" \
  -H "Content-Type: application/json" \
  -d '{"country_code": "random"}'
```

### Python Example

```python
import requests

API_URL = "http://your-vps-ip:8000/api/v1/fake"

response = requests.post(API_URL, json={"country_code": "random"})
profile = response.json()
print(profile)
```

## Method 3: Client-Side Random Selection

If you want more control, you can fetch the list of supported countries and randomly select one:

```python
import requests
import random

API_BASE = "http://your-vps-ip:8000"

# Get all supported countries (using country lookup endpoint)
# Note: You can also use pycountry library locally
supported_countries = [
    "US", "GB", "FR", "DE", "JP", "CN", "IN", "BR", "MX", "CA",
    "AU", "KR", "ES", "IT", "NL", "SE", "NO", "DK", "FI", "PL",
    # ... all ISO 3166-1 alpha-2 codes are supported
]

# Randomly select a country
random_country = random.choice(supported_countries)

# Generate profile
response = requests.post(
    f"{API_BASE}/api/v1/fake",
    json={"country_code": random_country}
)
profile = response.json()
print(f"Randomly selected: {profile['country_name']}")
```

## Setting Up the API on Your VPS

### 1. Install Dependencies

```bash
# On your VPS
cd /path/to/MockForgeBot
pip install -r requirements.txt
```

### 2. Run the API Server

```bash
# Basic run (accessible from anywhere)
python run_api.py --host 0.0.0.0 --port 8000

# Or with uvicorn directly
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### 3. Configure Firewall

```bash
# Allow port 8000 (adjust based on your firewall)
sudo ufw allow 8000/tcp
# or
sudo iptables -A INPUT -p tcp --dport 8000 -j ACCEPT
```

### 4. Test from Another Server

```bash
# From another VPS or your local machine
curl "http://your-vps-ip:8000/api/v1/fake/random"
```

## Response Format

All endpoints return the same response format:

```json
{
  "success": true,
  "data": {
    "country_iso_code": "FR",
    "country_name": "France",
    "full_name": "Jean Dupont",
    "email": "jean.dupont@example.com",
    "city": "Paris",
    "state_or_region": "Île-de-France",
    "gender": "male",
    "birthday": "1985-05-15",
    "phone": "+33123456789",
    "street_address": "123 Rue de la République",
    "postal_code": "75001"
  },
  "country_code": "FR",
  "country_name": "France"
}
```

## Using with Seed for Deterministic Results

If you provide a `seed` parameter, the same seed will always generate the same random country and profile:

```python
import requests

API_URL = "http://your-vps-ip:8000/api/v1/fake/random"

# Same seed = same country and profile
response1 = requests.post(API_URL, json={"seed": 42})
response2 = requests.post(API_URL, json={"seed": 42})

# Both will return the same country and profile data
assert response1.json() == response2.json()
```

## Docker Deployment

If you're using Docker, update your `docker-compose.yml`:

```yaml
services:
  api:
    build: .
    command: uvicorn app.api:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
```

Then deploy:

```bash
docker-compose up -d
```

## Security Considerations

1. **Firewall**: Only expose the API to trusted IPs if possible
2. **Rate Limiting**: Consider adding rate limiting for production use
3. **Authentication**: Add API keys or OAuth2 for production deployments
4. **HTTPS**: Use a reverse proxy (nginx/traefik) with SSL certificates

## Example: Batch Generation

Generate multiple random country profiles:

```python
import requests
import time

API_URL = "http://your-vps-ip:8000/api/v1/fake/random"

profiles = []
for i in range(10):
    response = requests.post(API_URL)
    if response.status_code == 200:
        profiles.append(response.json())
        print(f"Generated profile {i+1}: {response.json()['country_name']}")
    time.sleep(0.1)  # Rate limiting

print(f"\nGenerated {len(profiles)} profiles from {len(set(p['country_code'] for p in profiles))} different countries")
```

## Troubleshooting

### Connection Refused

- Check if the API is running: `ps aux | grep uvicorn`
- Verify firewall rules: `sudo ufw status`
- Check if the port is listening: `netstat -tulpn | grep 8000`

### CORS Issues

If calling from a browser, you may need to add CORS middleware:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Supported Countries

The API supports all ISO 3166-1 alpha-2 country codes (249+ countries). Some countries have specialized generators with country-specific formatting, while others use a generic generator that still produces valid data.

Common countries with specialized generators include:
- US, GB, FR, DE, JP, CN, IN, BR, MX, CA, AU, KR, ES, IT, NL, and 50+ more

All other countries are supported via the generic generator.
