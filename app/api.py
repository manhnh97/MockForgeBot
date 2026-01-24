"""
FastAPI application for MockForgeBot API.

This module provides REST API endpoints for all bot functionality:
- POST /api/v1/fake: Generate fake user profiles
- POST /api/v1/gen: Generate credit card numbers
- GET /api/v1/bin/{bin_code}: Look up BIN information
- POST /api/v1/iban: Generate IBANs
- GET /api/v1/country/{search_term}: Look up country information
- GET /api/v1/menu: List all available endpoints
"""
import re
import time
import random
from datetime import datetime
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, HTTPException, Query, Path, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator
import pycountry

from data_generator import (
    generate_python_fields,
    generate_email_from_name,
    generate_credit_card_number,
    generate_expiry_date,
    generate_cvv,
    get_bin_info_cached,
    get_supported_countries
)
from db import fetch_bin_info, store_bin_info, delete_bin_info
from identity_tracker import tracker
from iban_service import IBANGenerationError, generate_iban
from utils.country import (
    get_country_flag_emoji,
    is_valid_iso_code,
    normalize_country_code,
)
from logger_config import setup_logger

logger = setup_logger()

# BIN caching is now handled by get_bin_info_cached() in data_generator.base

# Constants
DEFAULT_CARD_QUANTITY = 10
MIN_CARD_QUANTITY = 1
MAX_CARD_QUANTITY = 1000
CREDIT_CARD_LENGTH = 16
BIN_LENGTH = 6
MAX_BIN_LENGTH = 15
EXPORT_THRESHOLD = 100
MAX_COUNTRY_SEARCH_RESULTS = 20
CREDIT_CARD_PATTERN = re.compile(r'^[0-9xX]+$')

# Cache for optimized country selection
_SUPPORTED_COUNTRIES_SHUFFLED: Optional[List[str]] = None
_COUNTRY_SELECTION_INDEX = 0

# Initialize FastAPI app
app = FastAPI(
    title="MockForgeBot API",
    description="REST API for generating fake user profiles, credit cards, IBANs, and BIN information",
    version="1.0.0"
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests with timing and status."""
    start_time = time.time()

    # Log request
    logger.info(f"Request: {request.method} {request.url} from {request.client.host if request.client else 'unknown'}")

    try:
        response = await call_next(request)
        process_time = time.time() - start_time

        # Log response
        logger.info(f"Response: {response.status_code} in {process_time:.3f}s")
        return response
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(f"Request failed in {process_time:.3f}s: {e}")
        raise


# Pydantic Models for Request/Response
class FakeProfileRequest(BaseModel):
    """Request model for fake profile generation."""
    country_code: str = Field(..., description="ISO 3166-1 alpha-2 country code (e.g., US, FR, JP) or 'random' for random country")
    seed: Optional[int] = Field(None, description="Optional seed for deterministic generation")

    @field_validator('country_code')
    @classmethod
    def validate_country_code(cls, v: str) -> str:
        v = v.upper().strip()
        if v == "RANDOM":
            return v
        if len(v) != 2 or not v.isalpha():
            raise ValueError("Country code must be exactly 2 letters or 'random'")
        return v


class FakeProfileResponse(BaseModel):
    """Response model for fake profile generation."""
    success: bool
    data: Dict[str, Any]
    country_code: str
    country_name: str


class RandomFakeProfileRequest(BaseModel):
    """Request model for random fake profile generation."""
    seed: Optional[int] = Field(None, description="Optional seed for deterministic generation")


class GenCardRequest(BaseModel):
    """Request model for credit card generation."""
    bin: Optional[str] = Field(None, description="BIN pattern (6-15 digits, can include 'x' for random)")
    quantity: int = Field(10, ge=MIN_CARD_QUANTITY, le=MAX_CARD_QUANTITY, description="Number of cards to generate")
    pattern: Optional[str] = Field(None, description="Full pattern: BIN|MM|YYYY|CVV (optional)")
    bins: Optional[List[str]] = Field(None, description="Multiple BINs (alternative to 'bin')")
    
    @model_validator(mode='after')
    def validate_bin_or_bins(self):
        """Ensure at least one of 'bin' or 'bins' is provided."""
        if not self.bin and not self.bins:
            raise ValueError("Either 'bin' or 'bins' must be provided")
        return self


class CardData(BaseModel):
    """Single credit card data."""
    card: str
    expiry_month: str
    expiry_year: str
    cvv: str
    bin: str


class GenCardResponse(BaseModel):
    """Response model for credit card generation."""
    success: bool
    cards: List[CardData]
    total: int
    bin_prefix: Optional[str] = None
    bins: Optional[List[str]] = None
    execution_time: float


class BinInfoResponse(BaseModel):
    """Response model for BIN information."""
    success: bool
    bin: str
    type: str
    network: str
    bank: str
    country: str
    country_code: str
    flag_emoji: str
    updated_at: Optional[datetime] = None


class BinDeleteResponse(BaseModel):
    """Response model for BIN deletion."""
    success: bool
    bin: str
    deleted: bool


class BinUpsertRequest(BaseModel):
    """Payload for creating or updating BIN information."""
    type: str = Field("", description="Card type, e.g., CREDIT or DEBIT")
    network: str = Field("", description="Card network, e.g., VISA, MASTERCARD")
    bank: str = Field("", description="Bank name")
    country: str = Field("", description="Country name")
    country_code: str = Field("", description="ISO 3166-1 alpha-2 code")

    @field_validator("country_code")
    @classmethod
    def validate_country_code(cls, v: str) -> str:
        v = v.upper().strip()
        if len(v) != 2 or not v.isalpha():
            raise ValueError("country_code must be exactly 2 letters")
        return v


class IbanRequest(BaseModel):
    """Request model for IBAN generation."""
    country_codes: List[str] = Field(..., description="List of ISO country codes")
    count: int = Field(1, ge=1, le=50, description="Number of IBANs per country")


class IbanData(BaseModel):
    """Single IBAN data."""
    iso: str
    iban: str
    country_name: str
    flag: str


class IbanResponse(BaseModel):
    """Response model for IBAN generation."""
    success: bool
    ibans: List[IbanData]
    errors: List[str] = []


class CountryInfo(BaseModel):
    """Country information model."""
    iso_code: str
    country_name: str
    flag_emoji: str


class CountryResponse(BaseModel):
    """Response model for country lookup."""
    success: bool
    search_term: str
    results: List[CountryInfo]
    count: int


class MenuResponse(BaseModel):
    """Response model for menu/endpoints list."""
    success: bool
    endpoints: Dict[str, Dict[str, Any]]


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = False
    error: str
    detail: Optional[str] = None


# Helper functions
def get_random_country(seed: Optional[int] = None) -> str:
    """
    Get a random country with optimized selection.
    Uses round-robin selection for better distribution when no seed is provided.
    """
    global _SUPPORTED_COUNTRIES_SHUFFLED, _COUNTRY_SELECTION_INDEX

    supported_countries = get_supported_countries()

    if seed is not None:
        # Deterministic selection with seed
        rng = random.Random(seed)
        return rng.choice(supported_countries)
    else:
        # Round-robin selection for better distribution in concurrent requests
        if _SUPPORTED_COUNTRIES_SHUFFLED is None or len(_SUPPORTED_COUNTRIES_SHUFFLED) != len(supported_countries):
            # Initialize or reinitialize shuffled list
            _SUPPORTED_COUNTRIES_SHUFFLED = supported_countries.copy()
            random.shuffle(_SUPPORTED_COUNTRIES_SHUFFLED)

        # Round-robin selection
        country = _SUPPORTED_COUNTRIES_SHUFFLED[_COUNTRY_SELECTION_INDEX]
        _COUNTRY_SELECTION_INDEX = (_COUNTRY_SELECTION_INDEX + 1) % len(_SUPPORTED_COUNTRIES_SHUFFLED)
        return country

def is_credit_card_pattern(text: str) -> bool:
    """Check if input is a credit card BIN pattern."""
    return bool(CREDIT_CARD_PATTERN.match(text)) and len(text) >= BIN_LENGTH and ('x' in text.lower())


def is_bin_only(text: str) -> bool:
    """Check if input is just a BIN (digits only, 6-15 digits)."""
    return text.isdigit() and BIN_LENGTH <= len(text) <= MAX_BIN_LENGTH


def _extract_bin_prefix_from_pattern(bin_pattern: str) -> str:
    """
    Extract and normalize a BIN prefix (first 6 digits) from a BIN pattern.
    Strips 'x'/'X' and pads with zeros if needed.
    """
    digits = bin_pattern.replace("x", "").replace("X", "")
    bin_prefix = digits[:BIN_LENGTH]
    if len(bin_prefix) < BIN_LENGTH:
        bin_prefix = bin_prefix.ljust(BIN_LENGTH, "0")
    return bin_prefix


# API Endpoints
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "MockForgeBot API",
        "version": "1.0.0",
        "description": "REST API for generating fake user profiles, credit cards, IBANs, and BIN information",
        "docs": "/docs",
        "health": "/api/v1/health",
        "endpoints": {
            "health": "GET /api/v1/health",
            "fake": "POST /api/v1/fake",
            "fake_random": "GET/POST /api/v1/fake/random",
            "gen": "POST /api/v1/gen",
            "bin": "GET /api/v1/bin/{bin_code}",
            "iban": "POST /api/v1/iban",
            "country": "GET /api/v1/country/{search_term}",
            "menu": "GET /api/v1/menu"
        }
    }


@app.get("/api/v1/fake", response_model=FakeProfileResponse, tags=["Profile"])
async def generate_fake_profile_get(
    country_code: str = Query(..., description="ISO 3166-1 alpha-2 country code (e.g., US, FR, JP) or 'random' for random country"),
    seed: Optional[int] = Query(None, description="Optional seed for deterministic generation")
):
    """
    Generate a fake user profile for the specified country (GET method with query parameters).
    
    Supports 70+ countries with country-specific validation and formatting.
    Use 'random' as country_code to generate a profile for a random country.
    
    Example: GET /api/v1/fake?country_code=US
    Example: GET /api/v1/fake?country_code=random
    """
    try:
        raw_code = country_code.upper().strip()
        
        # Handle random country selection
        if raw_code == "RANDOM":
            supported_countries = get_supported_countries()
            if seed is not None:
                rng = random.Random(seed)
                iso_code = rng.choice(supported_countries)
            else:
                iso_code = random.choice(supported_countries)
        else:
            iso_code = normalize_country_code(raw_code)
            
            if not is_valid_iso_code(iso_code):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid ISO country code: {iso_code}. Country codes must be exactly 2 letters (e.g., US, VN, FR) or 'random'"
                )
        
        # Reset identity tracker for new request
        tracker.reset()
        
        # Generate profile
        result = generate_python_fields(iso_code)
        
        # Generate email from name
        result["email"] = generate_email_from_name(result["full_name"])
        
        return FakeProfileResponse(
            success=True,
            data=result,
            country_code=iso_code,
            country_name=result.get("country_name", "")
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate profile: {str(e)}")


@app.post("/api/v1/fake", response_model=FakeProfileResponse, tags=["Profile"])
async def generate_fake_profile_post(request: FakeProfileRequest):
    """
    Generate a fake user profile for the specified country (POST method with JSON body).
    
    Supports 70+ countries with country-specific validation and formatting.
    Use 'random' as country_code to generate a profile for a random country.
    """
    try:
        raw_code = request.country_code.upper()
        
        # Handle random country selection
        if raw_code == "RANDOM":
            supported_countries = get_supported_countries()
            if request.seed is not None:
                rng = random.Random(request.seed)
                iso_code = rng.choice(supported_countries)
            else:
                iso_code = random.choice(supported_countries)
        else:
            iso_code = normalize_country_code(raw_code)
            
            if not is_valid_iso_code(iso_code):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid ISO country code: {iso_code}. Country codes must be exactly 2 letters (e.g., US, VN, FR) or 'random'"
                )
        
        # Reset identity tracker for new request
        tracker.reset()
        
        # Generate profile
        result = generate_python_fields(iso_code)
        
        # Generate email from name
        result["email"] = generate_email_from_name(result["full_name"])
        
        return FakeProfileResponse(
            success=True,
            data=result,
            country_code=iso_code,
            country_name=result.get("country_name", "")
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate profile: {str(e)}")


@app.post("/api/v1/gen", response_model=GenCardResponse, tags=["Credit Cards"])
async def generate_credit_cards(request: GenCardRequest):
    """
    Generate credit card numbers with BIN pattern.
    
    Supports single BIN, multiple BINs, and full format patterns (BIN|MM|YYYY|CVV).
    """
    try:
        start_time = time.perf_counter()
        
        # Handle multiple BINs
        if request.bins:
            all_cards = []
            all_bins = []
            valid_bins = []
            
            for bin_input in request.bins:
                bin_input = bin_input.strip()
                if not bin_input or not bin_input.replace('x', '').replace('X', '').isdigit():
                    continue
                
                if is_bin_only(bin_input) or is_credit_card_pattern(bin_input):
                    if is_bin_only(bin_input):
                        digits_needed = CREDIT_CARD_LENGTH - len(bin_input)
                        if digits_needed > 0:
                            bin_pattern = f"{bin_input}{'x' * digits_needed}"
                        else:
                            bin_pattern = bin_input[:CREDIT_CARD_LENGTH]
                    else:
                        fixed_digits = len(bin_input.replace('x', '').replace('X', ''))
                        x_needed = CREDIT_CARD_LENGTH - len(bin_input)
                        if x_needed > 0:
                            bin_pattern = f"{bin_input}{'x' * x_needed}"
                        else:
                            bin_pattern = bin_input[:CREDIT_CARD_LENGTH]
                    
                    cards = generate_credit_card_number(bin_pattern, request.quantity)
                    all_cards.extend(cards)

                    bin_prefix = _extract_bin_prefix_from_pattern(bin_pattern)
                    bins_for_this = [card[:BIN_LENGTH] for card in cards]
                    all_bins.extend(bins_for_this)
                    valid_bins.append(bin_prefix)
            
            if not all_cards:
                raise HTTPException(status_code=400, detail="No valid BINs found")
            
            card_data = []
            for card in all_cards:
                expiry_month, expiry_year = generate_expiry_date()
                cvv = generate_cvv()
                card_data.append(CardData(
                    card=card,
                    expiry_month=expiry_month,
                    expiry_year=expiry_year,
                    cvv=cvv,
                    bin=card[:BIN_LENGTH]
                ))
            
            elapsed_time = time.perf_counter() - start_time
            
            return GenCardResponse(
                success=True,
                cards=card_data,
                total=len(card_data),
                bins=list(set(all_bins)),
                execution_time=elapsed_time
            )
        
        # Handle single BIN or pattern
        if not request.bin:
            raise HTTPException(status_code=400, detail="Either 'bin' or 'bins' must be provided")
        
        bin_pattern = request.bin
        
        # Check if it's just a BIN (digits only)
        if is_bin_only(bin_pattern):
            digits_needed = CREDIT_CARD_LENGTH - len(bin_pattern)
            if digits_needed > 0:
                bin_pattern = f"{bin_pattern}{'x' * digits_needed}"
            else:
                bin_pattern = bin_pattern[:CREDIT_CARD_LENGTH]
            pattern = f"{bin_pattern}|xx|xxxx|xxx"
        elif '|' in bin_pattern:
            pattern = bin_pattern
        elif is_credit_card_pattern(bin_pattern):
            fixed_digits = len(bin_pattern.replace('x', '').replace('X', ''))
            x_needed = CREDIT_CARD_LENGTH - len(bin_pattern)
            if x_needed > 0:
                bin_pattern = f"{bin_pattern}{'x' * x_needed}"
            else:
                bin_pattern = bin_pattern[:CREDIT_CARD_LENGTH]
            pattern = f"{bin_pattern}|xx|xxxx|xxx"
        else:
            pattern = request.pattern or f"{bin_pattern}|xx|xxxx|xxx"
        
        # Parse pattern if provided
        if '|' in pattern:
            parts = pattern.split('|')
            if len(parts) != 4:
                raise HTTPException(status_code=400, detail="Invalid pattern format. Must be: BIN|MM|YYYY|CVV")
            
            bin_pattern, mm_pattern, yyyy_pattern, cvv_pattern = parts
        else:
            mm_pattern = "xx"
            yyyy_pattern = "xxxx"
            cvv_pattern = "xxx"
        
        # Extract BIN prefix
        bin_prefix = _extract_bin_prefix_from_pattern(bin_pattern)
        
        # Generate cards
        cards = generate_credit_card_number(bin_pattern, request.quantity)
        
        # Generate card data
        card_data = []
        for card in cards:
            # Parse MM pattern
            if mm_pattern.lower() in ['xx', 'xxxx'] or mm_pattern == '':
                expiry_month, _ = generate_expiry_date()
            else:
                try:
                    expiry_month = f"{int(mm_pattern):02d}"
                except (ValueError, TypeError):
                    expiry_month, _ = generate_expiry_date()
            
            # Parse YYYY pattern
            if yyyy_pattern.lower() in ['xxxx', 'xx'] or yyyy_pattern == '':
                _, expiry_year = generate_expiry_date()
            else:
                try:
                    expiry_year = str(int(yyyy_pattern))
                except (ValueError, TypeError):
                    _, expiry_year = generate_expiry_date()
            
            # Parse CVV pattern
            if cvv_pattern.lower() in ['xxx', 'xx', 'xxxx'] or cvv_pattern == '':
                cvv = generate_cvv()
            else:
                try:
                    cvv = f"{int(cvv_pattern):03d}"
                except (ValueError, TypeError):
                    cvv = generate_cvv()
            
            card_data.append(CardData(
                card=card,
                expiry_month=expiry_month,
                expiry_year=expiry_year,
                cvv=cvv,
                bin=card[:BIN_LENGTH]
            ))
        
        elapsed_time = time.perf_counter() - start_time
        
        return GenCardResponse(
            success=True,
            cards=card_data,
            total=len(card_data),
            bin_prefix=bin_prefix,
            execution_time=elapsed_time
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating credit cards: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate credit cards: {str(e)}")


@app.get("/api/v1/bin/{bin_code}", response_model=BinInfoResponse, tags=["BIN"])
async def get_bin_info_endpoint(bin_code: str = Path(..., description="6-digit BIN code")):
    """
    Look up BIN (Bank Identification Number) information.
    """
    try:
        bin_input = bin_code.strip()
        
        # Validate 6-digit BIN
        if not bin_input.isdigit() or len(bin_input) != BIN_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=f"BIN must be exactly 6 digits. Received: {bin_input}"
            )
        
        # Prefer database lookup; fall back to in-memory data
        bin_info = fetch_bin_info(bin_input)
        if bin_info is None:
            bin_info = get_bin_info_cached(bin_input)
        if bin_info is None:
            raise HTTPException(status_code=404, detail="BIN not found")
        
        flag_emoji = get_country_flag_emoji(bin_info['country_code'])
        
        return BinInfoResponse(
            success=True,
            bin=bin_input,
            type=bin_info['type'],
            network=bin_info['network'],
            bank=bin_info['bank'],
            country=bin_info['country'],
            country_code=bin_info['country_code'],
            flag_emoji=flag_emoji,
            updated_at=bin_info.get("updated_at")
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error looking up BIN: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to look up BIN: {str(e)}")


@app.put("/api/v1/bin/{bin_code}", response_model=BinInfoResponse, tags=["BIN"])
async def upsert_bin_info(bin_code: str, payload: BinUpsertRequest):
    """
    Create or update BIN info in the database.
    """
    try:
        bin_input = bin_code.strip()
        if not bin_input.isdigit() or len(bin_input) != BIN_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=f"BIN must be exactly 6 digits. Received: {bin_input}"
            )

        info = payload.model_dump()
        if not store_bin_info(bin_input, info):
            raise HTTPException(status_code=500, detail="Failed to store BIN info")

        # Read back the stored record
        stored = fetch_bin_info(bin_input)
        if stored is None:
            # Should not happen, but handle gracefully
            stored = get_bin_info_cached(bin_input)

        if stored is None:
            raise HTTPException(status_code=500, detail="Stored BIN not retrievable")

        flag_emoji = get_country_flag_emoji(stored['country_code'])
        return BinInfoResponse(
            success=True,
            bin=bin_input,
            type=stored['type'],
            network=stored['network'],
            bank=stored['bank'],
            country=stored['country'],
            country_code=stored['country_code'],
            flag_emoji=flag_emoji,
            updated_at=stored.get("updated_at")
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error upserting BIN: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to upsert BIN: {str(e)}")


@app.delete("/api/v1/bin/{bin_code}", response_model=BinDeleteResponse, tags=["BIN"])
async def delete_bin(bin_code: str):
    """
    Delete BIN info from the database.
    """
    try:
        bin_input = bin_code.strip()
        if not bin_input.isdigit() or len(bin_input) != BIN_LENGTH:
            raise HTTPException(
                status_code=400,
                detail=f"BIN must be exactly 6 digits. Received: {bin_input}"
            )

        deleted = delete_bin_info(bin_input)
        if not deleted:
            # Treat as not found
            raise HTTPException(status_code=404, detail="BIN not found or not deleted")

        return BinDeleteResponse(success=True, bin=bin_input, deleted=True)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting BIN: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete BIN: {str(e)}")


@app.post("/api/v1/iban", response_model=IbanResponse, tags=["IBAN"])
async def generate_ibans(request: IbanRequest):
    """
    Generate IBANs for one or multiple country codes.
    """
    try:
        ibans = []
        errors = []
        
        # Limit to 10 countries
        country_codes = request.country_codes[:10]
        
        for code in country_codes:
            iso = normalize_country_code(code.upper().strip())
            if not is_valid_iso_code(iso):
                errors.append(f"{code}: invalid ISO code")
                continue
            
            try:
                for _ in range(request.count):
                    iban_info = generate_iban(iso)
                    ibans.append(IbanData(
                        iso=iban_info['iso'],
                        iban=iban_info['iban'],
                        country_name=iban_info['country_name'],
                        flag=iban_info['flag']
                    ))
            except IBANGenerationError:
                errors.append(f"{iso}: unsupported country for IBAN")
            except Exception as exc:
                logger.error(f"Failed to generate IBAN for {iso}: {exc}")
                errors.append(f"{iso}: error - {str(exc)}")
        
        
        return IbanResponse(
            success=True,
            ibans=ibans,
            errors=errors
        )
    
    except Exception as e:
        logger.error(f"Error generating IBANs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate IBANs: {str(e)}")


@app.get("/api/v1/country/{search_term}", response_model=CountryResponse, tags=["Country"])
async def lookup_country(search_term: str = Path(..., description="Country name or ISO code")):
    """
    Look up country information by name or ISO code.
    """
    try:
        search_term_upper = search_term.upper().strip()
        
        # First, check if it's a valid ISO code (2 letters)
        if len(search_term) == 2 and search_term.isalpha():
            try:
                country = pycountry.countries.get(alpha_2=search_term_upper)
                if country:
                    flag_emoji = get_country_flag_emoji(search_term_upper)
                    return CountryResponse(
                        success=True,
                        search_term=search_term,
                        results=[CountryInfo(
                            iso_code=search_term_upper,
                            country_name=country.name,
                            flag_emoji=flag_emoji
                        )],
                        count=1
                    )
            except Exception as e:
                logger.debug(f"Error looking up ISO code {search_term_upper}: {e}")
        
        # Search by country name (case-insensitive partial match)
        matches = []
        search_lower = search_term.lower()
        
        try:
            for country in pycountry.countries:
                if hasattr(country, 'alpha_2') and hasattr(country, 'name'):
                    country_name_lower = country.name.lower()
                    if search_lower in country_name_lower or country_name_lower.startswith(search_lower):
                        matches.append((country.alpha_2, country.name))
            
            # Also check aliases
            if not matches:
                normalized = normalize_country_code(search_term_upper)
                if normalized != search_term_upper:
                    try:
                        country = pycountry.countries.get(alpha_2=normalized)
                        if country:
                            matches.append((normalized, country.name))
                    except Exception:
                        pass
            
            if not matches:
                raise HTTPException(
                    status_code=404,
                    detail=f"No country found matching: {search_term}"
                )
            
            # Limit results
            if len(matches) > MAX_COUNTRY_SEARCH_RESULTS:
                matches = matches[:MAX_COUNTRY_SEARCH_RESULTS]
            
            results = []
            for iso_code, country_name in matches:
                flag_emoji = get_country_flag_emoji(iso_code)
                results.append(CountryInfo(
                    iso_code=iso_code,
                    country_name=country_name,
                    flag_emoji=flag_emoji
                ))
            
            
            return CountryResponse(
                success=True,
                search_term=search_term,
                results=results,
                count=len(results)
            )
        
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in country lookup: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to search for country: {str(e)}")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error looking up country: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to look up country: {str(e)}")


@app.get("/api/v1/fake/random", response_model=FakeProfileResponse, tags=["Profile"])
async def generate_random_fake_profile(
    seed: Optional[int] = Query(None, description="Optional seed for deterministic generation")
):
    """
    Generate a fake user profile for a random country.

    This endpoint automatically selects a random country from all supported countries.
    """
    try:
        # Select random country with optimized selection
        try:
            iso_code = get_random_country(seed)
            logger.debug(f"Selected country: {iso_code}")
        except Exception as e:
            logger.error(f"Error selecting random country: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to select country: {str(e)}")

        # Reset identity tracker for new request
        try:
            tracker.reset()
        except Exception as e:
            logger.warning(f"Error resetting identity tracker: {e}")

        # Generate profile with detailed error handling
        try:
            result = generate_python_fields(iso_code)
            if not result or not isinstance(result, dict):
                logger.error(f"Invalid profile result for {iso_code}: {result}")
                raise HTTPException(status_code=500, detail=f"Invalid profile data generated for {iso_code}")
        except ValueError as e:
            logger.error(f"Validation error generating profile for {iso_code}: {e}")
            raise HTTPException(status_code=400, detail=f"Invalid country code or data: {str(e)}")
        except Exception as e:
            logger.error(f"Error generating profile for {iso_code}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to generate profile for {iso_code}: {str(e)}")

        # Generate email from name with error handling
        try:
            if "full_name" not in result or not result["full_name"]:
                logger.error(f"No full_name in result for {iso_code}: {result}")
                result["email"] = f"user{random.randint(1000, 9999)}@example.com"
            else:
                result["email"] = generate_email_from_name(result["full_name"])
        except Exception as e:
            logger.warning(f"Error generating email for {iso_code}: {e}, using fallback")
            result["email"] = f"user{random.randint(1000, 9999)}@example.com"

        return FakeProfileResponse(
            success=True,
            data=result,
            country_code=iso_code,
            country_name=result.get("country_name", "")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error generating random profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate random profile: {str(e)}")


@app.post("/api/v1/fake/random", response_model=FakeProfileResponse, tags=["Profile"])
async def generate_random_fake_profile_post(
    request: Optional[RandomFakeProfileRequest] = None
):
    """
    Generate a fake user profile for a random country (POST method).

    This endpoint automatically selects a random country from all supported countries.
    """
    try:
        seed = request.seed if request else None

        # Select random country with optimized selection
        try:
            iso_code = get_random_country(seed)
            logger.debug(f"Selected country: {iso_code}")
        except Exception as e:
            logger.error(f"Error selecting random country: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to select country: {str(e)}")

        # Reset identity tracker for new request
        try:
            tracker.reset()
        except Exception as e:
            logger.warning(f"Error resetting identity tracker: {e}")

        # Generate profile with detailed error handling
        try:
            result = generate_python_fields(iso_code)
            if not result or not isinstance(result, dict):
                logger.error(f"Invalid profile result for {iso_code}: {result}")
                raise HTTPException(status_code=500, detail=f"Invalid profile data generated for {iso_code}")
        except ValueError as e:
            logger.error(f"Validation error generating profile for {iso_code}: {e}")
            raise HTTPException(status_code=400, detail=f"Invalid country code or data: {str(e)}")
        except Exception as e:
            logger.error(f"Error generating profile for {iso_code}: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to generate profile for {iso_code}: {str(e)}")

        # Generate email from name with error handling
        try:
            if "full_name" not in result or not result["full_name"]:
                logger.error(f"No full_name in result for {iso_code}: {result}")
                result["email"] = f"user{random.randint(1000, 9999)}@example.com"
            else:
                result["email"] = generate_email_from_name(result["full_name"])
        except Exception as e:
            logger.warning(f"Error generating email for {iso_code}: {e}, using fallback")
            result["email"] = f"user{random.randint(1000, 9999)}@example.com"

        return FakeProfileResponse(
            success=True,
            data=result,
            country_code=iso_code,
            country_name=result.get("country_name", "")
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error generating random profile: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate random profile: {str(e)}")


@app.get("/api/v1/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint to monitor API stability.
    Tests basic functionality and returns system status.
    """
    import time
    start_time = time.time()

    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "checks": {}
    }

    # Test supported countries loading
    try:
        countries = get_supported_countries()
        health_status["checks"]["countries_loaded"] = len(countries) > 0
        health_status["checks"]["countries_count"] = len(countries)
    except Exception as e:
        health_status["checks"]["countries_loaded"] = False
        health_status["checks"]["countries_error"] = str(e)
        health_status["status"] = "unhealthy"

    # Test basic profile generation
    try:
        # Use a simple, reliable country for testing
        test_countries = ["US", "GB", "DE", "FR"]
        test_country = random.choice(test_countries)
        tracker.reset()
        test_profile = generate_python_fields(test_country)
        test_profile["email"] = generate_email_from_name(test_profile["full_name"])
        health_status["checks"]["profile_generation"] = bool(test_profile and test_profile.get("full_name"))
        health_status["checks"]["test_country"] = test_country
    except Exception as e:
        health_status["checks"]["profile_generation"] = False
        health_status["checks"]["profile_error"] = str(e)
        health_status["status"] = "unhealthy"

    # Test random profile generation (quick test)
    try:
        supported_countries = get_supported_countries()
        test_iso = random.choice(supported_countries[:10])  # Test first 10 countries only
        tracker.reset()
        random_profile = generate_python_fields(test_iso)
        random_profile["email"] = generate_email_from_name(random_profile["full_name"])
        health_status["checks"]["random_profile_generation"] = bool(random_profile and random_profile.get("full_name"))
        health_status["checks"]["random_test_country"] = test_iso
    except Exception as e:
        health_status["checks"]["random_profile_generation"] = False
        health_status["checks"]["random_profile_error"] = str(e)
        health_status["status"] = "degraded"

    # Response time
    response_time = time.time() - start_time
    health_status["response_time_seconds"] = round(response_time, 3)

    return health_status


@app.get("/api/v1/menu", response_model=MenuResponse, tags=["Menu"])
async def get_menu():
    """
    Get list of all available API endpoints.
    """
    return MenuResponse(
        success=True,
        endpoints={
            "health": {
                "method": "GET",
                "path": "/api/v1/health",
                "description": "API health check and system status"
            },
            "fake": {
                "method": "POST",
                "path": "/api/v1/fake",
                "description": "Generate fake user profile",
                "request_body": {
                    "country_code": "string (required, ISO 3166-1 alpha-2 or 'random')",
                    "seed": "integer (optional, for deterministic generation)"
                }
            },
            "fake_random": {
                "method": "GET/POST",
                "path": "/api/v1/fake/random",
                "description": "Generate fake user profile for a random country",
                "query_params": {
                    "seed": "integer (optional, for deterministic generation)"
                }
            },
            "gen": {
                "method": "POST",
                "path": "/api/v1/gen",
                "description": "Generate credit card numbers",
                "request_body": {
                    "bin": "string (required, BIN pattern)",
                    "quantity": "integer (optional, default: 10, min: 1, max: 1000)",
                    "pattern": "string (optional, format: BIN|MM|YYYY|CVV)",
                    "bins": "array (optional, multiple BINs)"
                }
            },
            "bin": {
                "methods": ["GET", "PUT", "DELETE"],
                "paths": ["/api/v1/bin/{bin_code}"],
                "description": "CRUD for BIN information",
                "path_params": {
                    "bin_code": "string (required, 6-digit BIN)"
                },
                "request_body_put": {
                    "type": "string",
                    "network": "string",
                    "bank": "string",
                    "country": "string",
                    "country_code": "string (ISO 3166-1 alpha-2)"
                }
            },
            "iban": {
                "method": "POST",
                "path": "/api/v1/iban",
                "description": "Generate IBANs",
                "request_body": {
                    "country_codes": "array (required, list of ISO codes)",
                    "count": "integer (optional, default: 1, min: 1, max: 50)"
                }
            },
            "country": {
                "method": "GET",
                "path": "/api/v1/country/{search_term}",
                "description": "Look up country information",
                "path_params": {
                    "search_term": "string (required, country name or ISO code)"
                }
            },
            "menu": {
                "method": "GET",
                "path": "/api/v1/menu",
                "description": "List all available endpoints"
            }
        }
    )


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            success=False,
            error=exc.detail,
            detail=None
        ).model_dump()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            success=False,
            error="Internal server error",
            detail=str(exc)
        ).model_dump()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

