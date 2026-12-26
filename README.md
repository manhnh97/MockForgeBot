# MockForgeBot

A Telegram bot for generating realistic fake user profiles, credit cards, IBANs, and BIN information using AI-powered data generation.

## Features

- **User Profile Generation** (`/fake`): Generate realistic fake user profiles with names, addresses, phone numbers, emails, and more
- **Credit Card Generation** (`/gen`): Generate valid credit card numbers with BIN patterns
- **BIN Information Lookup** (`/bin`): Look up Bank Identification Number information
- **IBAN Generation** (`/iban`): Generate valid IBANs for different countries
- **249 Country Support**: A profile for every ISO country. Dedicated generators cover 70+ countries; the rest use country calling codes, published phone patterns, and local name and place lists
- **Deterministic Generation**: Seed-based generation for reproducible results
- **Schema-Valid Data**: All generated data follows country-specific validation rules
- **REST API**: FastAPI-based REST API for programmatic access (bots, web apps, etc.)
- **Telegram Bot**: Original Telegram bot interface (optional)

## Requirements

- Python 3.11+
- For Telegram Bot: Telegram Bot Token, API ID and Hash (optional)
- For API Mode: No additional requirements (can run standalone)

## Installation

### Using Docker (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd MockForgeBot
```

2. Create a `.env` file in the root directory:
```env
# Required: Telegram Bot Configuration
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_BOT_TOKEN=your_bot_token

# Optional: AI/Ollama Configuration
AI_BASE_URL=http://192.100.50.101:11434
AI_MODEL=qwen2.5:7b
AI_TIMEOUT=90

# Optional: Admin Configuration
ADMIN_IDS=123456789,987654321

# Optional: Bot Configuration
DEFAULT_BOT_USERNAME=@ccmkay_bot
BOT_SESSION_NAME=mock_forge_bot

# Optional: Logging Configuration
LOG_LEVEL=DEBUG
LOG_DIR=logs
```

3. Build and run with Docker Compose:

**Option A: Run both API and Telegram Bot (default)**
```bash
docker-compose up -d
```

**Option B: Run API only**
```bash
docker-compose -f docker-compose.api-only.yml up -d
```

**Option C: Run Telegram Bot only**
```bash
docker-compose -f docker-compose.bot-only.yml up -d
```

**Access the API:**
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Manual Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Set environment variables for Telegram Bot (or create `.env` file):
```bash
export TELEGRAM_API_ID=your_api_id
export TELEGRAM_API_HASH=your_api_hash
export TELEGRAM_BOT_TOKEN=your_bot_token
export ADMIN_IDS=123456789
```

3. Run the API server:
```bash
# Using the standalone script
python run_api.py

# Or using uvicorn directly
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

4. (Optional) Run the Telegram bot:
```bash
cd app
python bot.py
```

## API Mode

The application can run as a REST API server, allowing bots and other clients to connect via HTTP.

### Quick Start (API Mode)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the API server:
```bash
python run_api.py
```

3. Access the API:
- API: http://localhost:8000
- Interactive Docs (Swagger): http://localhost:8000/docs
- Alternative Docs (ReDoc): http://localhost:8000/redoc

### API Endpoints

- `POST /api/v1/fake` - Generate fake user profile
- `POST /api/v1/gen` - Generate credit card numbers
- `GET /api/v1/bin/{bin_code}` - Look up BIN information
- `POST /api/v1/iban` - Generate IBANs
- `GET /api/v1/country/{search_term}` - Look up country information
- `GET /api/v1/menu` - List all available endpoints

See [API.md](API.md) for detailed API documentation.

## Configuration

### Environment Variables

#### Required
- `TELEGRAM_API_ID`: Your Telegram API ID
- `TELEGRAM_API_HASH`: Your Telegram API Hash
- `TELEGRAM_BOT_TOKEN`: Your Telegram bot token

#### Optional - AI/Ollama Configuration
- `AI_BASE_URL`: Ollama server URL (default: `http://192.100.50.101:11434`)
- `AI_MODEL`: Model name to use (default: `qwen2.5:7b`)
- `AI_TIMEOUT`: Request timeout in seconds (default: `90`)

#### Optional - Bot Configuration
- `DEFAULT_BOT_USERNAME`: Default bot username fallback (default: `@ccmkay_bot`)
- `BOT_SESSION_NAME`: Pyrogram session name (default: `mock_forge_bot`)

#### Optional - Admin Configuration
- `ADMIN_IDS`: Comma-separated list of admin user IDs (e.g., `123456789,987654321`)

#### Optional - Logging Configuration
- `LOG_LEVEL`: Logging level (default: `DEBUG`)
- `LOG_DIR`: Directory for log files (default: `logs`)

## Usage

### Commands

#### `/fake <COUNTRY_CODE>`
Generate a fake user profile for the specified country.

**Supported Countries:** Any ISO 3166-1 alpha-2 code. Dedicated generators cover US, GB, DE, FR, IT, ES, CA, AU, BR, CN, JP, KR, IN, VN, TH, SG, MY, PH, ID, NL, BE, CH, AT, PL, CZ, SE, NO, DK, FI, PT, GR, IE, NZ, ZA, MX, AR, CL, CO, PE, AE, SA, TR, IL, and 40+ more. Every other code still returns a profile: a real calling-code phone number, a local name and city where one is listed, and `N/A` for phones or postcodes a country does not use.

**Examples:**
- `/fake US` - Generate US profile
- `/fake VN` - Generate Vietnam profile
- `/fake DE` - Generate Germany profile
- `/fake GB` - Generate UK profile

#### `/gen <BIN> [quantity]`
Generate credit card numbers with the specified BIN.

**Examples:**
- `/gen 415231` - Generate 10 cards (default)
- `/gen 415231 20` - Generate 20 cards
- `/gen 412236xxxx|xx|2025|xxx 15` - Full format with quantity

#### `/bin <6-digit>`
Look up BIN information.

**Example:**
- `/bin 412236`

#### `/iban <COUNTRY_CODE>`
Generate an IBAN for the specified country.

**Example:**
- `/iban DE` - Generate German IBAN
- `/iban NL` - Generate Netherlands IBAN
- `/iban GB` - Generate UK IBAN

#### `/me`
Show your Telegram profile information.

#### `/menu`
Display all available commands.

## Architecture

### Project Structure

```
MockForgeBot/
├── app/
│   ├── __init__.py
│   ├── bot.py                 # Main bot handler
│   ├── ai_client.py          # Ollama API client
│   ├── config.py             # Configuration management
│   ├── formatter.py          # Output formatting
│   ├── iban_service.py       # IBAN generation service
│   ├── identity_tracker.py   # Identity uniqueness tracking
│   ├── logger_config.py      # Logging configuration
│   ├── system_prompts.py      # AI system prompts
│   ├── user_prompts.py       # AI user prompts
│   ├── data_generator/       # Country-specific data generators
│   │   ├── __init__.py
│   │   ├── base.py           # Base generator utilities
│   │   ├── us_generator.py   # US data generator
│   │   ├── gb_generator.py   # UK data generator
│   │   ├── de_generator.py   # Germany data generator
│   │   ├── ...               # 70+ country generators
│   │   └── [country]_generator.py
│   ├── data/                 # Data files
│   │   ├── phone_formats.py
│   │   ├── postal_formats.py
│   │   ├── street_names.py
│   │   ├── local_names.py    # Names for countries without a locale
│   │   └── local_places.py   # Cities for countries without a locale
│   ├── logs/                 # Log files (gitignored)
│   └── utils/                # Utility modules
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .gitignore
└── README.md
```

### Key Components

- **bot.py**: Main Telegram bot handler with command processors
- **ai_client.py**: Handles communication with Ollama API
- **data_generator/**: Country-specific data generation modules
  - **base.py**: Base utilities and shared functions (BIN lookup, card generation)
  - **Country generators**: 70+ country-specific generators (us_generator.py, gb_generator.py, etc.)
  - Each generator provides deterministic, schema-valid data for its country
- **iban_service.py**: IBAN generation and validation service
- **formatter.py**: Output formatting for Telegram messages
- **identity_tracker.py**: Tracks generated identities to ensure uniqueness
- **system_prompts.py**: System-level prompts for AI behavior control
- **user_prompts.py**: User-level prompts for specific data generation tasks

## Development

### Data Generator Module

The `app/data_generator/` module contains country-specific generators:

- **Base Module** (`base.py`): Provides shared utilities including:
  - BIN database and lookup functions
  - Credit card number generation (Luhn algorithm)
  - Country name mapping
  - Common validation utilities

- **Country Generators**: Each country has its own generator file (e.g., `us_generator.py`, `gb_generator.py`):
  - Deterministic generation (seed-based for reproducibility)
  - Country-specific validation rules
  - Schema-valid data (addresses, phone numbers, postal codes)
  - Administrative hierarchy consistency (state → city → postal code)

- **Generator Functions**: Each generator exports:
  - `generate_[country]_profile(seed=None)`: Generate a complete profile
  - `validate_[country]_profile(profile)`: Validate generated profile
  - Country-specific constants (postal code ranges, area codes, etc.)

### Code Quality

The project follows Python best practices:
- Type hints where applicable
- Comprehensive error handling
- Structured logging
- Modular architecture
- Clear separation of concerns
- Country-isolated generators (no cross-country data mixing)

### Logging

Logs are written to `app/logs/bot_YYYYMMDD.log` with DEBUG level. Console output shows WARNING and above.

### Testing

To test the bot locally:
1. Ensure Ollama is running with the specified model
2. Set up environment variables
3. Run `python app/bot.py`
4. Test commands via Telegram

## Security Notes

- This bot generates **synthetic data only** for testing and development purposes
- Generated credit card numbers are not valid for real transactions
- Generated profiles use clearly synthetic patterns (tagged names, synthetic addresses)
- Do not use generated data for fraudulent purposes
- Keep your `.env` file secure and never commit it to version control
- Session files (`.session`) are gitignored for security

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing style and conventions
- Type hints are added for new functions
- Error handling is comprehensive
- Documentation is updated

## Support

For issues or questions, please open an issue on the repository.
