# MockForgeBot

A Telegram bot for generating realistic fake user profiles, credit cards, IBANs, and BIN information using AI-powered data generation.

## Features

- **User Profile Generation** (`/fake`): Generate realistic fake user profiles with names, addresses, phone numbers, emails, and more
- **Credit Card Generation** (`/gen`): Generate valid credit card numbers with BIN patterns
- **BIN Information Lookup** (`/bin`): Look up Bank Identification Number information
- **IBAN Generation** (`/iban`): Generate valid IBANs for different countries
- **AI-Powered**: Uses Ollama with qwen2.5:7b model for realistic data generation
- **Country-Specific**: Supports country-specific formats for addresses, phone numbers, and postal codes

## Requirements

- Python 3.11+
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Telegram API ID and Hash (from [my.telegram.org](https://my.telegram.org))
- Ollama server with qwen2.5:7b model (or compatible model)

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
```bash
docker-compose up -d
```

### Manual Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables (or create `.env` file):
```bash
export TELEGRAM_API_ID=your_api_id
export TELEGRAM_API_HASH=your_api_hash
export TELEGRAM_BOT_TOKEN=your_bot_token
export AI_BASE_URL=http://localhost:11434
export AI_MODEL=qwen2.5:7b
export ADMIN_IDS=123456789
```

3. Run the bot:
```bash
cd app
python bot.py
```

## Configuration

### Environment Variables

#### Required
- `TELEGRAM_API_ID`: Your Telegram API ID
- `TELEGRAM_API_HASH`: Your Telegram API Hash
- `TELEGRAM_BOT_TOKEN`: Your Telegram bot token

#### Optional - AI/Ollama Configuration
- `AI_BASE_URL`: Ollama server URL (default: `http://192.100.50.101:11434`)
- `AI_MODEL`: Model name to use (default: `testdata-de-runtime`)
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

**Examples:**
- `/fake US` - Generate US profile
- `/fake VN` - Generate Vietnam profile
- `/fake DE` - Generate Germany profile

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
│   ├── data_generator.py     # Data generation functions
│   ├── formatter.py          # Output formatting
│   ├── identity_tracker.py   # Identity uniqueness tracking
│   ├── logger_config.py      # Logging configuration
│   ├── system_prompts.py     # AI system prompts
│   ├── user_prompts.py       # AI user prompts
│   └── data/
│       ├── phone_formats.py
│       ├── postal_formats.py
│       └── street_names.py
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

### Key Components

- **bot.py**: Main Telegram bot handler with command processors
- **ai_client.py**: Handles communication with Ollama API
- **data_generator.py**: Generates fake data (phones, addresses, cards, etc.)
- **system_prompts.py**: System-level prompts for AI behavior control
- **user_prompts.py**: User-level prompts for specific data generation tasks

## Development

### Code Quality

The project follows Python best practices:
- Type hints where applicable
- Comprehensive error handling
- Structured logging
- Modular architecture
- Clear separation of concerns

### Logging

Logs are written to `app/logs/bot_YYYYMMDD.log` with DEBUG level. Console output shows WARNING and above.

### Testing

To test the bot locally:
1. Ensure Ollama is running with the specified model
2. Set up environment variables
3. Run `python app/bot.py`
4. Test commands via Telegram

## Security Notes

- This bot generates **fake/test data only** for testing and development purposes
- Generated credit card numbers are not valid for real transactions
- Do not use generated data for fraudulent purposes
- Keep your `.env` file secure and never commit it to version control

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
