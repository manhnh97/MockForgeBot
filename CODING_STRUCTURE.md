# MockForgeBot - Coding Structure Documentation

## Overview

MockForgeBot is a Python application that generates realistic fake user profiles, credit cards, IBANs, and BIN information. It supports 70+ countries with country-specific data generators and provides both a REST API and Telegram bot interface.

## Repository Structure

```
MockForgeBot/
├── app/                          # Main application package
│   ├── __init__.py              # Package initialization
│   ├── main.py                   # FastAPI entry point
│   ├── api.py                    # FastAPI REST API endpoints
│   ├── bot.py                    # Telegram bot implementation
│   ├── config.py                 # Configuration management
│   ├── logger_config.py          # Logging setup
│   ├── formatter.py              # Data formatting utilities
│   ├── identity_tracker.py       # Email/name tracking (no reuse)
│   ├── iban_service.py          # IBAN generation service
│   ├── ai_client.py             # AI client (deprecated/optional)
│   │
│   ├── data_generator/          # Data generation package
│   │   ├── __init__.py          # Package exports & routing
│   │   ├── base.py              # Common utilities & base functions
│   │   ├── us_generator.py      # US-specific generator
│   │   ├── vn_generator.py      # Vietnam-specific generator
│   │   ├── kr_generator.py      # South Korea-specific generator
│   │   ├── jp_generator.py      # Japan-specific generator
│   │   ├── gb_generator.py      # UK-specific generator
│   │   └── [70+ country generators]  # Country-specific modules
│   │
│   ├── data/                    # Static data & format templates
│   │   ├── __init__.py
│   │   ├── iban_formats.py      # IBAN format definitions
│   │   ├── phone_formats.py     # Phone number format templates
│   │   ├── postal_formats.py    # Postal code format templates
│   │   └── street_names.py      # Street name datasets
│   │
│   └── utils/                    # Utility modules
│       ├── __init__.py
│       └── country.py           # Country code utilities
│
├── run_api.py                    # Standalone API server script
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Docker Compose configuration
├── README.md                     # Main documentation
├── API.md                        # API documentation
├── API_QUICKSTART.md            # Quick start guide
└── POSTMAN.md                    # Postman collection info
```

## Architecture Layers

### 1. Entry Points

#### API Server (`app/api.py` + `run_api.py`)
- **FastAPI** application with REST endpoints
- Endpoints: `/api/v1/fake`, `/api/v1/gen`, `/api/v1/bin`, `/api/v1/iban`, `/api/v1/country`
- Pydantic models for request/response validation
- Runs on port 8000 (configurable)

#### Telegram Bot (`app/bot.py`)
- **Pyrogram**-based Telegram bot
- Commands: `/fake`, `/gen`, `/bin`, `/iban`, `/country`, `/menu`
- Handles file exports for large datasets
- Requires Telegram API credentials

### 2. Core Services

#### Data Generation (`app/data_generator/`)
- **Base Module** (`base.py`): Common utilities, validation, formatting
  - Name generation (Mimesis/Faker)
  - Phone validation (phonenumbers library)
  - Email generation with identity tracking
  - Credit card generation (Luhn algorithm)
  - Birthday generation & validation
  - Gender inference from names

- **Country Generators** (`*_generator.py`): 70+ country-specific modules
  - Each implements `generate_XX_profile()` function
  - Country-isolated data (no mixing regions/cities)
  - Deterministic via seed (reproducible)
  - Schema-validated output
  - Examples: `us_generator.py`, `vn_generator.py`, `kr_generator.py`

- **Router** (`__init__.py`): Routes ISO codes to appropriate generators
  - Dictionary-based mapping for performance
  - Falls back to generic generator for unmapped countries

#### IBAN Service (`app/iban_service.py`)
- Uses `schwifty` library for IBAN generation
- Validates country codes
- Returns formatted IBAN with country info

#### Identity Tracker (`app/identity_tracker.py`)
- Prevents email/name reuse within requests
- Domain rotation for email generation
- Singleton pattern for global state

### 3. Data Layer

#### Static Data (`app/data/`)
- **Format Templates**: Country-specific format definitions
  - `phone_formats.py`: Phone number patterns
  - `postal_formats.py`: Postal code patterns
  - `iban_formats.py`: IBAN format rules
  - `street_names.py`: Street name datasets

### 4. Utilities

#### Configuration (`app/config.py`)
- Centralized config from environment variables
- Validates required settings
- Defaults for optional settings

#### Logging (`app/logger_config.py`)
- Structured logging setup
- File-based logging with rotation
- Configurable log levels

#### Country Utilities (`app/utils/country.py`)
- ISO code validation & normalization
- Country flag emoji lookup
- Country name resolution

#### Formatter (`app/formatter.py`)
- Profile data formatting for display
- HTML/Telegram formatting

## Design Patterns

### 1. Country-Isolated Generation
- Each country generator maintains its own administrative hierarchy
- No cross-country data mixing (e.g., US city with UK postcode)
- Ensures geographic consistency

### 2. Deterministic Generation
- Seed-based random generation
- Same seed + country = same output
- Useful for testing and reproducibility

### 3. Schema Validation
- Each generator includes validation functions
- Validates: names, addresses, postal codes, phones, birthdays
- Country-specific validation rules

### 4. Modular Architecture
- Country generators are independent modules
- Easy to add new countries
- Base utilities shared across all generators

### 5. Optional Dependencies
- Graceful degradation when libraries unavailable
- Try/except blocks for optional imports
- Fallback to simpler implementations

## Import Organization

### Standard Import Order (PEP 8)
1. **Standard library imports** (alphabetically)
   ```python
   import random
   import re
   from datetime import date
   from typing import Dict, Any
   ```

2. **Third-party imports**
   ```python
   import pycountry
   from fastapi import FastAPI
   ```

3. **Local application imports**
   ```python
   from .base import get_country_name
   from data_generator import generate_python_fields
   ```

### Import Rules
- All imports at the top of files
- No imports inside functions (except try/except for optional deps)
- Grouped with blank lines between groups
- Alphabetical within groups

## Code Quality Standards

### Type Hints
- All functions use type hints
- Optional parameters use `Optional[Type]`
- Return types specified

### Documentation
- Module docstrings describe purpose
- Function docstrings with Args/Returns/Raises
- Inline comments for complex logic

### Error Handling
- Specific exception types
- Graceful fallbacks for optional features
- User-friendly error messages

### Constants
- Magic numbers extracted to named constants
- Module-level constants in UPPER_CASE
- Private constants prefixed with `_`

## Data Flow

### Profile Generation Flow
```
User Request (API/Bot)
    ↓
Router (__init__.py)
    ↓
Country Generator (e.g., us_generator.py)
    ↓
Base Utilities (base.py)
    ↓
Static Data (data/*.py)
    ↓
Validation
    ↓
Formatted Response
```

### Example: US Profile Generation
1. Request: `POST /api/v1/fake` with `{"country": "US"}`
2. Router: `generate_python_fields("US")` → `generate_us_profile()`
3. Generator: Uses `uszipcode` library or synthetic data
4. Base: Generates name, email, phone using base utilities
5. Validation: `_validate_us_profile()` checks all fields
6. Response: Formatted profile dictionary

## Testing Considerations

### Deterministic Testing
- Use fixed seeds for reproducible tests
- Reference dates for age calculations
- Country-specific validation rules

### Validation Testing
- Test all validation functions
- Edge cases (empty strings, None, invalid formats)
- Country-specific format requirements

## Deployment

### Docker
- Multi-stage builds for optimization
- Separate services for API and Bot
- Volume mounts for logs and data

### Environment Variables
- Required: Telegram credentials (for bot)
- Optional: Log level, admin IDs, custom settings
- Loaded via `.env` file or environment

## Extension Points

### Adding a New Country
1. Create `app/data_generator/XX_generator.py`
2. Implement `generate_XX_profile()` function
3. Add validation function `_validate_XX_profile()`
4. Register in `__init__.py` router
5. Add format templates in `app/data/` if needed

### Adding a New Feature
1. Add base utility in `base.py` if shared
2. Add country-specific logic in generators
3. Add API endpoint in `api.py`
4. Add bot command in `bot.py`
5. Update documentation

## Key Dependencies

### Core
- `fastapi`: REST API framework
- `pyrogram`: Telegram bot framework
- `pydantic`: Data validation
- `pycountry`: Country code utilities

### Data Generation
- `mimesis`: Primary name/address generation
- `faker`: Fallback name/address generation
- `phonenumbers`: Phone validation
- `schwifty`: IBAN generation
- `pgeocode`: Postal code validation (optional)
- `uszipcode`: US ZIP code data (optional)

### Utilities
- `python-dotenv`: Environment variable loading
- `pandas`: Data handling (optional)

## File Naming Conventions

- **Generators**: `{country_code}_generator.py` (e.g., `us_generator.py`)
- **Functions**: `generate_{country_code}_profile()`
- **Constants**: `{COUNTRY_CODE}_POSTCODE_RANGES` (UPPER_SNAKE_CASE)
- **Private functions**: `_validate_{country_code}_profile()` (leading underscore)

## Best Practices

1. **Country Isolation**: Never mix data from different countries
2. **Determinism**: Use seeds for reproducible generation
3. **Validation**: Always validate generated data
4. **Error Handling**: Graceful degradation, clear error messages
5. **Documentation**: Document country-specific rules
6. **Testing**: Test validation functions thoroughly
7. **Performance**: Use caching for expensive operations
8. **Security**: Never generate real-looking sensitive data

