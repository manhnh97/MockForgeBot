"""
Base/common utilities for data generation.
Contains functions shared across all country-specific generators.
"""
import re
import random
import string
import unicodedata
from datetime import datetime, timedelta, date
from typing import Dict, Any, Optional, Tuple

# pandas for pgeocode data handling
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    pd = None

import pycountry
try:
    import phonenumbers
    from phonenumbers import NumberParseException, PhoneNumberFormat
except ImportError:
    phonenumbers = None
    NumberParseException = None
    PhoneNumberFormat = None

# Mimesis library for data generation
try:
    from mimesis import Person, Address
    from mimesis.locales import Locale
    from mimesis.enums import Gender as MimesisGender
    MIMESIS_AVAILABLE = True
except ImportError:
    MIMESIS_AVAILABLE = False
    Person = None
    Address = None
    Locale = None
    MimesisGender = None

# Legacy Faker support (deprecated, kept for backward compatibility)
try:
    from faker import Faker
    FAKER_AVAILABLE = True
except ImportError:
    FAKER_AVAILABLE = False
    Faker = None

# Address and postal code validation libraries
try:
    import pgeocode
    PGEONCODE_AVAILABLE = True
    # Cache for pgeocode instances to avoid repeated initialization
    _pgeocode_cache = {}
except ImportError:
    PGEONCODE_AVAILABLE = False
    pgeocode = None
    _pgeocode_cache = {}

from identity_tracker import tracker
from data.street_names import get_street_names
from data.postal_formats import get_postal_code
from data.phone_formats import get_phone_number

# Country lookup table - deterministic, NO AI
COUNTRY_LOOKUP = {}
for country in pycountry.countries:
    if hasattr(country, 'alpha_2'):
        COUNTRY_LOOKUP[country.alpha_2.upper()] = country.name

def get_country_name(iso_code: str) -> str:
    """
    Get country name from ISO 3166-1 alpha-2 code.
    Supports all valid country codes.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "FR")
    
    Returns:
        Full country name (e.g., "United States", "Vietnam", "France")
    
    Raises:
        AssertionError: If iso_code is not a valid ISO 3166-1 alpha-2 code
    """
    iso_code = iso_code.upper()
    country_name = COUNTRY_LOOKUP.get(iso_code)
    assert country_name is not None, f"Invalid ISO 3166-1 alpha-2 code: {iso_code}"
    return country_name

def get_supported_countries() -> list[str]:
    """
    Get list of all supported ISO 3166-1 alpha-2 country codes.
    
    Returns:
        List of all supported country codes (e.g., ["US", "VN", "FR", ...])
    """
    return sorted(COUNTRY_LOOKUP.keys())

def is_valid_country_code(iso_code: str) -> bool:
    """
    Check if an ISO 3166-1 alpha-2 country code is valid.
    
    Args:
        iso_code: ISO country code to validate
    
    Returns:
        True if valid, False otherwise
    """
    return iso_code.upper() in COUNTRY_LOOKUP

# =========================
# Phone Number Validation (phonenumbers)
# =========================

def validate_phone_number(phone: str, iso_code: Optional[str] = None) -> bool:
    """Validate phone number using phonenumbers library."""
    if phonenumbers is None:
        return False
    
    try:
        if iso_code:
            parsed = phonenumbers.parse(phone, iso_code.upper())
        else:
            parsed = phonenumbers.parse(phone, None)
        return phonenumbers.is_valid_number(parsed)
    except (NumberParseException, Exception):
        return False

def format_phone_number(phone: str, iso_code: Optional[str] = None, 
                       format_type: Optional[Any] = None) -> Optional[str]:
    """Format phone number using phonenumbers library."""
    if phonenumbers is None or PhoneNumberFormat is None:
        return None
    
    try:
        if format_type is None:
            format_type = PhoneNumberFormat.INTERNATIONAL
        
        if iso_code:
            parsed = phonenumbers.parse(phone, iso_code.upper())
        else:
            parsed = phonenumbers.parse(phone, None)
        
        return phonenumbers.format_number(parsed, format_type)
    except (NumberParseException, Exception):
        return None

def get_phone_country_code(phone: str) -> Optional[str]:
    """Get country code from phone number using phonenumbers library."""
    if phonenumbers is None:
        return None
    
    try:
        parsed = phonenumbers.parse(phone, None)
        region = phonenumbers.region_code_for_number(parsed)
        return region if region else None
    except (NumberParseException, Exception):
        return None

# =========================
# Gender Inference
# =========================

def infer_gender_from_name(full_name: str) -> str:
    """Infer gender from name using common patterns. Returns: 'male', 'female', or 'other'"""
    if not full_name:
        return random.choice(["male", "female", "other"])
    
    name_lower = full_name.lower()
    name_parts = name_lower.split()
    
    # Common female name patterns
    female_first_names = [
        'emily', 'emma', 'sophie', 'sarah', 'marie', 'maria', 'maría', 'anna', 'ana',
        'sanne', 'giulia', 'sofía', 'fatima', 'sunita', 'lim', 'ling', 'mei',
        'hong', 'thu', 'lan', 'mai', 'ngoc', 'hoa', 'yen', 'linh', 'ha',
        'yuki', 'sakura', 'akiko', 'yumi', 'naomi', 'mei', 'hana',
        'so-young', 'min-jung', 'ji-eun', 'hye-jin', 'seo-yeon', 'soo-jin', 'eun-ji',
        'xiaoli', 'mei', 'fang', 'jing', 'li', 'yan', 'hui', 'wen'
    ]
    
    # Common male name patterns
    male_first_names = [
        'arun', 'arjun', 'johannes', 'erik', 'james', 'john', 'michael', 'david', 'robert',
        'william', 'richard', 'thomas', 'christopher', 'daniel', 'matthew',
        'anthony', 'mark', 'donald', 'paul', 'steven', 'andrew', 'joshua',
        'kenneth', 'kevin', 'brian', 'george', 'edward', 'ronald', 'timothy',
        'jason', 'jeffrey', 'ryan', 'jacob', 'gary', 'nicholas', 'eric',
        'stephen', 'jonathan', 'larry', 'justin', 'scott', 'brandon', 'benjamin',
        'samuel', 'frank', 'gregory', 'raymond', 'alexander', 'patrick', 'jack',
        'dennis', 'jerry', 'tyler', 'aaron', 'jose', 'henry', 'adam', 'douglas',
        'nathan', 'zachary', 'kyle', 'noah', 'ethan', 'jeremy', 'walter',
        'christian', 'keith', 'roger', 'terry', 'gerald', 'harold', 'sean',
        'austin', 'carl', 'arthur', 'lawrence', 'dylan', 'jesse', 'jordan',
        'bryan', 'billy', 'bruce', 'gabriel', 'logan', 'albert', 'alan',
        'juan', 'wayne', 'roy', 'ralph', 'eugene', 'louis', 'russell',
        'philip', 'akira', 'hiroshi', 'takeshi', 'kenji', 'yuki', 'ryo',
        'seung-jae', 'min-ho', 'ji-hoon', 'dong-hyun', 'sang-min', 'young-ho', 'sung-ho',
        'xiaoming', 'wei', 'jun', 'ming', 'feng', 'lei', 'gang', 'qiang',
        'sipho', 'thabo', 'kwame', 'kofi'
    ]
    
    # Korean name patterns (common Korean given names)
    korean_male_names = ['영호', '민수', '준호', '성호', '동현', '민호', '상훈', '지훈', '현우', '준서', 
                        '도현', '시우', '건우', '우진', '민준', '서준', '지호', '준영', '현준', '윤호']
    korean_female_names = ['지은', '수진', '미영', '지영', '은지', '혜진', '서연', '민지', '서현', '지원',
                          '예진', '지우', '서윤', '채원', '지유', '수아', '하은', '지안', '소율', '예은']
    
    # Vietnamese female patterns
    vietnamese_female_patterns = ['le thi', 'nguyen thi', 'tran thi', 'pham thi', 'hoang thi']
    
    # Check Vietnamese patterns first
    for pattern in vietnamese_female_patterns:
        if pattern in name_lower:
            return "female"
    
    # Check Korean names (Korean names are typically 2-3 characters, last name first)
    # Korean name format: LastName FirstName (e.g., "김영호" = Kim Young-ho)
    # Check if name contains Korean characters
    has_korean = any('\uAC00' <= char <= '\uD7A3' for char in full_name)
    if has_korean:
        # Korean names: check common given name patterns
        for male_name in korean_male_names:
            if male_name in full_name:
                return "male"
        for female_name in korean_female_names:
            if female_name in full_name:
                return "female"
        # If no pattern matches, default to random (but we'll handle this in the generator)
    
    # Check first name
    if name_parts:
        first_name = name_parts[0]
        
        for pattern in female_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "female"
        
        for pattern in male_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "male"
    
    # Check full name
    for pattern in female_first_names:
        if pattern in name_lower:
            return "female"
    
    for pattern in male_first_names:
        if pattern in name_lower:
            return "male"
    
    # Additional common names
    additional_male_names = [
        'jason', 'joshua', 'justin', 'tyler', 'ryan', 'brandon', 'jacob', 'nicholas',
        'ethan', 'noah', 'logan', 'lucas', 'mason', 'alexander', 'william', 'james',
        'benjamin', 'daniel', 'matthew', 'samuel', 'joseph', 'anthony', 'christopher',
        'andrew', 'david', 'thomas', 'charles', 'joseph', 'richard', 'robert',
        'mark', 'paul', 'steven', 'kenneth', 'brian', 'george', 'edward', 'ronald',
        'kevin', 'jeffrey', 'gary', 'eric', 'stephen', 'jonathan', 'larry', 'scott',
        'frank', 'gregory', 'raymond', 'patrick', 'jack', 'dennis', 'jerry', 'walter',
        'christian', 'keith', 'roger', 'terry', 'gerald', 'harold', 'sean', 'austin',
        'carl', 'arthur', 'lawrence', 'dylan', 'jesse', 'jordan', 'bryan', 'billy',
        'bruce', 'gabriel', 'albert', 'alan', 'juan', 'wayne', 'roy', 'ralph',
        'eugene', 'louis', 'russell', 'philip', 'marcus', 'corey', 'travis', 'jared',
        'cameron', 'hunter', 'connor', 'owen', 'landon', 'adrian', 'colin', 'evan'
    ]
    
    additional_female_names = [
        'jessica', 'jennifer', 'sarah', 'emily', 'amanda', 'melissa', 'michelle',
        'ashley', 'nicole', 'stephanie', 'elizabeth', 'lauren', 'rachel', 'samantha',
        'rebecca', 'lisa', 'kelly', 'christina', 'kimberly', 'amy', 'angela', 'andrea',
        'megan', 'danielle', 'brittany', 'katherine', 'nancy', 'sandra', 'donna',
        'carol', 'ruth', 'sharon', 'michelle', 'laura', 'emily', 'kimberly', 'deborah',
        'dorothy', 'lisa', 'nancy', 'karen', 'betty', 'helen', 'sandra', 'donna',
        'carol', 'ruth', 'sharon', 'michelle', 'laura', 'sarah', 'kimberly', 'deborah',
        'sophia', 'isabella', 'olivia', 'emma', 'charlotte', 'amelia', 'harper', 'evelyn',
        'abigail', 'emily', 'ella', 'elizabeth', 'camila', 'luna', 'sofa', 'avery',
        'scarlett', 'victoria', 'aria', 'grace', 'chloe', 'penelope', 'layla', 'riley',
        'zoey', 'nora', 'lily', 'eleanor', 'hannah', 'lillian', 'addison', 'aubrey',
        'ellie', 'stella', 'natalie', 'zoe', 'leah', 'hazel', 'violet', 'aurora'
    ]
    
    # Check additional names
    if name_parts:
        first_name = name_parts[0]
        if first_name in additional_male_names:
            return "male"
        if first_name in additional_female_names:
            return "female"
    
    for name in additional_male_names:
        if name in name_lower:
            return "male"
    for name in additional_female_names:
        if name in name_lower:
            return "female"
    
    # Fallback: prefer male/female over "other"
    return random.choice(["male", "female"])

def generate_gender(full_name: Optional[str] = None) -> str:
    """Generate gender - infer from name if provided, otherwise random"""
    if full_name:
        return infer_gender_from_name(full_name)
    return random.choice(["male", "female", "other"])

def generate_birthday() -> str:
    """Generate a realistic birthday. Age range: 25-70."""
    age = random.randint(25, 70)
    days_ago = random.randint(0, 365)
    birth_date = datetime.now() - timedelta(days=age * 365 + days_ago)
    return birth_date.strftime("%Y-%m-%d")

def generate_birthday_with_rng(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    """
    Generate a birthday using a Random instance (for deterministic generation).
    Age range: min_age to max_age.
    
    Args:
        rng: Random instance for deterministic generation
        min_age: Minimum age (default: 25)
        max_age: Maximum age (default: 65)
    
    Returns:
        Birthday string in YYYY-MM-DD format
    """
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)  # Use 28 to avoid month-end issues
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"

def validate_birthday(birthday: str, min_age: int = 18, max_age: int = 100) -> bool:
    """
    Validate a birthday string in ISO format (YYYY-MM-DD).
    
    Args:
        birthday: Birthday string in YYYY-MM-DD format
        min_age: Minimum allowed age (default: 18)
        max_age: Maximum allowed age (default: 100)
    
    Returns:
        True if birthday is valid, False otherwise
    """
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be within range
        if age < min_age or age > max_age:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
        
        # Date must not be in the future
        if birth_date > today:
            return False
        
        return True
    except (ValueError, TypeError):
        return False

# =========================
# Email Generation
# =========================

def generate_random_string(length: int) -> str:
    """Generate a random string of lowercase letters and numbers"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def remove_non_ascii(name: str) -> str:
    """Normalize name to remove non-ASCII characters"""
    normalized_name = unicodedata.normalize('NFKD', name)
    return ''.join([c for c in normalized_name if ord(c) < 128])

# Constants
_MAX_EMAIL_GENERATION_ATTEMPTS = 10
_MAX_PHONE_VALIDATION_ATTEMPTS = 10
_EMAIL_DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com"]

def generate_email_from_name(full_name: str) -> str:
    """Generate email from name - freeze identity per request (no reuse)."""
    full_name = remove_non_ascii(full_name)
    name_parts = full_name.lower().split()
    
    domain = tracker.get_unused_domain(_EMAIL_DOMAINS)
    
    if len(name_parts) >= 2:
        first = name_parts[0]
        last = name_parts[-1]
        username = f"{first}.{last}{generate_random_string(4)}"
    else:
        username = f"{generate_random_string(6)}"
    
    email = f"{username}@{domain}"
    
    attempt = 0
    while tracker.is_email_used(email) and attempt < _MAX_EMAIL_GENERATION_ATTEMPTS:
        username = f"{generate_random_string(6)}"
        email = f"{username}@{domain}"
        attempt += 1
        
    tracker.add_email(email)
    tracker.add_name(full_name)
    return email

# =========================
# Credit Card Generation
# =========================

def calculate_luhn_check_digit(card_number_without_check: Optional[str]) -> str:
    """Calculate Luhn check digit for credit card number. Handles formatted input (spaces, hyphens)."""
    s = "".join(ch for ch in (card_number_without_check or "") if ch.isdigit())
    if not s:
        return ""
    
    digits = [int(d) for d in s]
    digits.reverse()
    
    total = 0
    for i, digit in enumerate(digits):
        if i % 2 == 0:
            doubled = digit * 2
            if doubled > 9:
                doubled -= 9
            total += doubled
        else:
            total += digit
    
    check_digit = (10 - (total % 10)) % 10
    return str(check_digit)

def luhn_is_valid(pan: Optional[str]) -> bool:
    """Return True if pan passes Luhn checksum. Handles common formatting (spaces, hyphens)."""
    if not pan:
        return False
    digits = "".join(ch for ch in pan if ch.isdigit())
    if not digits:
        return False

    total = 0
    # Process from right to left; double every second digit (excluding the check digit position)
    reverse_digits = list(map(int, reversed(digits)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def mask_pan(pan: Optional[str]) -> str:
    """
    Mask PAN (Primary Account Number) for safe display. Shows only last 4 digits.
    Works with PANs of any length (typically 13-19 digits). Returns "****" if fewer than 4 digits.
    """
    if not pan:
        return "****"
    digits = "".join(ch for ch in pan if ch.isdigit())
    if len(digits) < 4:
        return "****"
    return "**** **** **** " + digits[-4:]

CREDIT_CARD_LENGTH = 16
CARD_WITHOUT_CHECK_LENGTH = 15

def generate_credit_card_number(bin_pattern: str, count: int = 10) -> list[str]:
    """Generate valid credit card numbers with given BIN pattern"""
    cards = []
    
    fixed_prefix = bin_pattern.replace('x', '').replace('X', '')
    x_count = len(bin_pattern) - len(fixed_prefix)
    remaining_digits = CREDIT_CARD_LENGTH - len(bin_pattern)
    
    for _ in range(count):
        random_part = "".join([str(random.randint(0, 9)) for _ in range(x_count)])
        
        if remaining_digits > 0:
            random_part += "".join([str(random.randint(0, 9)) for _ in range(remaining_digits)])
        
        card_without_check = fixed_prefix + random_part
        card_without_check = card_without_check[:CARD_WITHOUT_CHECK_LENGTH]
        
        check_digit = calculate_luhn_check_digit(card_without_check)
        card_number = card_without_check + check_digit
        
        cards.append(card_number)
    
    return cards

def generate_expiry_date() -> Tuple[str, str]:
    """Generate random expiry date (MM, YYYY)"""
    current_year = datetime.now().year
    month = random.randint(1, 12)
    year = random.randint(current_year, current_year + 5)
    return (f"{month:02d}", str(year))

def generate_cvv() -> str:
    """Generate random CVV (3 digits)"""
    return f"{random.randint(100, 999)}"

# Canonical default for unknown BINs (always return copies)
DEFAULT_UNKNOWN = {
    "type": "CREDIT",
    "network": "UNKNOWN",
    "level": "STANDARD",
    "bank": "Unknown Bank",
    "country": "Unknown",
    "country_code": "XX",
}

def get_bin_info(bin_prefix: str) -> Dict[str, str]:
    """
    Get BIN (Bank Identification Number) information.
    
    Supports partial matching:
    - For partial input (<6 digits): matches keys that start with the input (e.g., "4111" matches "411111")
    - For full input (>=6 digits): matches keys that are prefixes of the input (e.g., "411111" matches "4111")
    - Longest matching key wins (most specific match)
    - On ties (same length), first match in iteration order wins
    
    Always returns a copy to prevent mutation of internal database.
    """
    # Normalize input to digits only
    digits = ''.join(c for c in (bin_prefix or "") if c.isdigit())
    
    if not digits:
        return DEFAULT_UNKNOWN.copy()
    
    bin_database = {
        "625814": {
            "type": "CREDIT",
            "network": "CHINA_UNIONPAY",
            "level": "BUSINESS",
            "bank": "SAMSUNG CARD CO., LTD.",
            "country": "Korea, Republic of",
            "country_code": "KR"
        },
        "411111": {"type": "CREDIT", "network": "VISA", "level": "CLASSIC", "bank": "Sample Bank", "country": "United States", "country_code": "US"},
        "400000": {"type": "CREDIT", "network": "VISA", "level": "CLASSIC", "bank": "Sample Bank", "country": "United States", "country_code": "US"},
        "415231": {"type": "DEBIT", "network": "VISA", "level": "CLASSIC", "bank": "BBVA MEXICO S.A.", "country": "Mexico", "country_code": "MX"},
        "520416": {"type": "DEBIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Banco Nacional de Mexico, S.A.", "country": "Mexico", "country_code": "MX"},
        "510000": {"type": "CREDIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Sample Bank", "country": "United States", "country_code": "US"},
        "520000": {"type": "CREDIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Sample Bank", "country": "United States", "country_code": "US"},
    }
    
    # Find longest matching prefix
    # Matching logic: bin_key.startswith(digits) OR digits.startswith(bin_key)
    # This covers both partial input (user types "4111", matches "411111") 
    # and full input (user types "411111", matches "4111")
    best_key = ""
    best_info = None
    for bin_key, info in bin_database.items():
        # Match if key starts with input (partial input case) OR input starts with key (full input case)
        if bin_key.startswith(digits) or digits.startswith(bin_key):
            # Longest match wins; on ties, first in iteration order wins
            if len(bin_key) > len(best_key):
                best_key = bin_key
                best_info = info
    
    # Return a copy to prevent mutation
    if best_info:
        return dict(best_info)
    return DEFAULT_UNKNOWN.copy()

# BIN info cache for performance (shared across API and bot)
_bin_info_cache: Dict[str, Dict[str, str]] = {}
BIN_LENGTH = 6

def get_bin_info_cached(bin_input: str) -> Dict[str, str]:
    """
    Get BIN info with caching and normalization.
    
    - Normalizes input to digits and uses 6-digit BIN prefix as cache key.
    - Inputs with <6 digits are not cached (returns lookup result directly).
    - Always returns a copy to prevent caller mutation of cached data.
    - Never raises.
    
    Args:
        bin_input: BIN input (may contain non-digits, will be normalized)
    
    Returns:
        Dictionary with BIN information (type, network, level, bank, country, country_code)
    """
    # Normalize input: extract digits only
    digits = ''.join(c for c in (bin_input or "") if c.isdigit())
    
    if len(digits) < BIN_LENGTH:
        # Input has <6 digits: don't cache, but attempt lookup (supports partial matching)
        # Return copy to prevent mutation
        return dict(get_bin_info(digits))
    
    # Normal case: use 6-digit prefix for caching
    bin_prefix = digits[:BIN_LENGTH]
    
    # Check cache using .get() to avoid double lookup
    cached = _bin_info_cache.get(bin_prefix)
    if cached is not None:
        # Return copy to prevent cache mutation
        return dict(cached)
    
    # Cache miss: lookup and cache (store copy to avoid sharing references)
    info = dict(get_bin_info(bin_prefix))
    _bin_info_cache[bin_prefix] = info
    # Return copy to prevent caller mutation
    return dict(info)

# =========================
# Mimesis-based Generation (Primary)
# =========================

# Vietnamese titles to filter out (these are NOT names)
_VN_TITLES = ['bác', 'chú', 'anh', 'chị', 'cô', 'dì', 'ông', 'bà', 'em', 'cháu', 'thầy', 'cô giáo']

# Cache for Mimesis Person and Faker instances (performance optimization for concurrent requests)
_person_cache: Dict[Any, Any] = {}
_faker_cache: Dict[str, Any] = {}

def _filter_vietnamese_titles(name: str, iso_code: str) -> str:
    """Filter out Vietnamese honorific titles from generated names."""
    if iso_code.upper() != "VN":
        return name
    name_parts = name.split()
    filtered_parts = [part for part in name_parts if part.lower() not in _VN_TITLES]
    return " ".join(filtered_parts) if filtered_parts else name

def _get_cached_person(locale) -> Optional[Person]:
    """
    Get cached Person instance for locale.
    Safe for concurrent reads; cache population may race (duplicate initialization) but is benign.
    Uses get → create → setdefault pattern to avoid evaluating expensive constructor on every miss.
    """
    if not MIMESIS_AVAILABLE or Person is None:
        return None
    # Check cache first (fast path)
    obj = _person_cache.get(locale)
    if obj is not None:
        return obj
    # Cache miss: create instance, then use setdefault to handle races
    try:
        obj = Person(locale)
        _person_cache.setdefault(locale, obj)
        # Return what's actually in cache (may be different instance if race occurred)
        return _person_cache[locale]
    except Exception:
        return None

def _get_cached_faker(locale: str) -> Optional[Faker]:
    """
    Get cached Faker instance for locale.
    Safe for concurrent reads; cache population may race (duplicate initialization) but is benign.
    Uses get → create → setdefault pattern to avoid evaluating expensive constructor on every miss.
    """
    if not FAKER_AVAILABLE or Faker is None:
        return None
    # Check cache first (fast path)
    obj = _faker_cache.get(locale)
    if obj is not None:
        return obj
    # Cache miss: create instance, then use setdefault to handle races
    try:
        obj = Faker(locale)
        _faker_cache.setdefault(locale, obj)
        # Return what's actually in cache (may be different instance if race occurred)
        return _faker_cache[locale]
    except Exception:
        return None

def _get_mimesis_locale(iso_code: str):
    """
    Get Mimesis Locale enum for a given ISO 3166-1 alpha-2 country code.
    Returns Locale enum or None if not available.
    """
    if not MIMESIS_AVAILABLE or Locale is None:
        return None
    
    iso_code = iso_code.upper()
    
    # Mapping from ISO codes to Mimesis Locale enum
    # Mimesis uses Locale enum like Locale.EN, Locale.VI, Locale.DE, etc.
    locale_mapping = {
        # English-speaking countries
        "US": Locale.EN, "GB": Locale.EN, "AU": Locale.EN, "NZ": Locale.EN, "IE": Locale.EN,
        "CA": Locale.EN, "IN": Locale.EN, "PH": Locale.EN, "SG": Locale.EN, "ZA": Locale.EN,
        "NG": Locale.EN, "KE": Locale.EN, "UG": Locale.EN, "SS": Locale.EN,
        "ZM": Locale.EN, "ZW": Locale.EN, "BW": Locale.EN, "NA": Locale.EN,
        "SZ": Locale.EN, "LS": Locale.EN, "MW": Locale.EN, "MU": Locale.EN,
        "SC": Locale.EN, "SL": Locale.EN, "LR": Locale.EN, "GH": Locale.EN,
        "GM": Locale.EN, "GY": Locale.EN, "FK": Locale.EN, "GS": Locale.EN,
        "FJ": Locale.EN, "PG": Locale.EN, "SB": Locale.EN, "VU": Locale.EN,
        "WS": Locale.EN, "TO": Locale.EN, "TV": Locale.EN, "KI": Locale.EN,
        "NR": Locale.EN, "PW": Locale.EN, "FM": Locale.EN, "MH": Locale.EN,
        "AS": Locale.EN, "GU": Locale.EN, "MP": Locale.EN, "VI": Locale.EN,
        "JM": Locale.EN, "BB": Locale.EN, "AG": Locale.EN, "DM": Locale.EN,
        "GD": Locale.EN, "LC": Locale.EN, "VC": Locale.EN, "KN": Locale.EN,
        "BS": Locale.EN, "BZ": Locale.EN, "KY": Locale.EN, "BM": Locale.EN,
        "TC": Locale.EN, "VG": Locale.EN, "AI": Locale.EN, "MS": Locale.EN,
        "SH": Locale.EN, "AC": Locale.EN, "TA": Locale.EN, "IO": Locale.EN,
        "CX": Locale.EN, "CC": Locale.EN, "NF": Locale.EN, "AQ": Locale.EN,
        "HM": Locale.EN, "PN": Locale.EN, "GI": Locale.EN, "JE": Locale.EN,
        "GG": Locale.EN, "IM": Locale.EN, "MT": Locale.EN,
        # German-speaking countries
        "DE": Locale.DE, "AT": Locale.DE, "CH": Locale.DE, "LI": Locale.DE,
        # French-speaking countries
        "FR": Locale.FR, "BE": Locale.FR, "LU": Locale.FR,
        "GP": Locale.FR, "MQ": Locale.FR, "BL": Locale.FR, "MF": Locale.FR,
        "PM": Locale.FR, "NC": Locale.FR, "PF": Locale.FR, "TF": Locale.FR,
        "MC": Locale.FR, "HT": Locale.FR, "DJ": Locale.FR, "CF": Locale.FR,
        "TD": Locale.FR, "CM": Locale.FR, "GA": Locale.FR, "CG": Locale.FR,
        "CD": Locale.FR, "MG": Locale.FR, "GN": Locale.FR, "CI": Locale.FR,
        "TG": Locale.FR, "BJ": Locale.FR, "NE": Locale.FR, "BF": Locale.FR,
        "ML": Locale.FR, "SN": Locale.FR, "GF": Locale.FR, "EH": Locale.AR,
        # Italian-speaking countries
        "IT": Locale.IT, "SM": Locale.IT, "VA": Locale.IT,
        # Spanish-speaking countries
        "ES": Locale.ES, "MX": Locale.ES, "AR": Locale.ES, "CO": Locale.ES,
        "CL": Locale.ES, "PE": Locale.ES, "VE": Locale.ES, "UY": Locale.ES,
        "PY": Locale.ES, "BO": Locale.ES, "EC": Locale.ES, "PR": Locale.ES,
        "DO": Locale.ES, "GT": Locale.ES, "SV": Locale.ES, "HN": Locale.ES,
        "NI": Locale.ES, "CR": Locale.ES, "PA": Locale.ES, "CU": Locale.ES,
        # Portuguese-speaking countries
        "PT": Locale.PT, "BR": Locale.PT_BR, "AO": Locale.PT, "MZ": Locale.PT,
        "CV": Locale.PT, "GW": Locale.PT, "TL": Locale.PT,
        # Dutch-speaking countries
        "NL": Locale.NL, "SR": Locale.NL,
        # Other European countries
        "PL": Locale.PL, "RU": Locale.RU, "TR": Locale.TR, "SE": Locale.SV,
        "NO": Locale.NO, "DK": Locale.DA, "FI": Locale.FI, "GR": Locale.EL,
        "CZ": Locale.CS, "HU": Locale.HU, "RO": Locale.RO, "BG": Locale.BG,
        "HR": Locale.HR, "SK": Locale.SK, "SI": Locale.SL, "LT": Locale.LT,
        "LV": Locale.LV, "EE": Locale.ET, "IS": Locale.IS, "CY": Locale.EL,
        "SJ": Locale.NO, "AX": Locale.SV, "FO": Locale.DA, "GL": Locale.DA,
        "AD": Locale.CA, "MD": Locale.RO, "BA": Locale.BS, "ME": Locale.SR,
        "MK": Locale.MK, "RS": Locale.SR, "XK": Locale.SQ, "AL": Locale.SQ,
        "UA": Locale.UK, "BY": Locale.BE,
        # Asian countries
        "JP": Locale.JA, "KR": Locale.KO, "CN": Locale.ZH, "TW": Locale.ZH,
        "HK": Locale.ZH, "MO": Locale.ZH, "VN": Locale.VI, "TH": Locale.TH,
        "ID": Locale.ID, "MY": Locale.MS, "BN": Locale.MS, "MM": Locale.MY,
        "KH": Locale.KM, "LA": Locale.LO, "MN": Locale.MN, "KZ": Locale.KK,
        "UZ": Locale.UZ, "AF": Locale.PS, "AM": Locale.HY, "AZ": Locale.AZ,
        "GE": Locale.KA, "PK": Locale.UR, "BD": Locale.BN, "LK": Locale.SI,
        "NP": Locale.NE, "BT": Locale.DZ, "MV": Locale.DV,
        # Middle Eastern countries
        "IL": Locale.HE, "SA": Locale.AR, "AE": Locale.AR, "IQ": Locale.AR,
        "IR": Locale.FA, "YE": Locale.AR, "OM": Locale.AR, "QA": Locale.AR,
        "BH": Locale.AR, "KW": Locale.AR, "JO": Locale.AR, "LB": Locale.AR,
        "SY": Locale.AR, "PS": Locale.AR, "EG": Locale.AR, "DZ": Locale.AR,
        "MA": Locale.AR, "TN": Locale.AR, "LY": Locale.AR, "SD": Locale.AR,
        "KM": Locale.AR, "MR": Locale.AR,
        # African countries
        "ET": Locale.AM, "TZ": Locale.SW, "RW": Locale.RW, "BI": Locale.RN,
        "SO": Locale.SO, "ER": Locale.TI,
    }
    
    return locale_mapping.get(iso_code, Locale.EN)  # Default to English

# Legacy Faker locale mapping (kept for backward compatibility)
# Base mapping from ISO 3166-1 alpha-2 country codes to Faker locales
_BASE_FAKER_LOCALE_MAP = {
    # English-speaking countries
    "US": "en_US", "GB": "en_GB", "AU": "en_AU", "NZ": "en_NZ", "IE": "en_IE",
    "CA": "en_CA", "IN": "en_IN", "PH": "en_PH", "SG": "en_SG", "ZA": "en_ZA",
    "NG": "en_NG", "KE": "en_KE", "UG": "en_UG", "SS": "en_SS",
    "ZM": "en_ZM", "ZW": "en_ZW", "BW": "en_BW", "NA": "en_NA",
    "SZ": "en_SZ", "LS": "en_LS", "MW": "en_MW", "MU": "en_MU",
    "SC": "en_SC", "SL": "en_SL", "LR": "en_LR", "GH": "en_GH",
    "GM": "en_GM", "GY": "en_GY", "FK": "en_FK", "GS": "en_GS",
    "FJ": "en_FJ", "PG": "en_PG", "SB": "en_SB", "VU": "en_VU",
    "WS": "en_WS", "TO": "en_TO", "TV": "en_TV", "KI": "en_KI",
    "NR": "en_NR", "PW": "en_PW", "FM": "en_FM", "MH": "en_MH",
    "AS": "en_AS", "GU": "en_GU", "MP": "en_MP", "VI": "en_VI",
    "JM": "en_JM", "BB": "en_BB", "AG": "en_AG", "DM": "en_DM",
    "GD": "en_GD", "LC": "en_LC", "VC": "en_VC", "KN": "en_KN",
    "BS": "en_BS", "BZ": "en_BZ", "KY": "en_KY", "BM": "en_BM",
    "TC": "en_TC", "VG": "en_VG", "AI": "en_AI", "MS": "en_MS",
    "SH": "en_SH", "AC": "en_AC", "TA": "en_AC", "IO": "en_IO",
    "CX": "en_CX", "CC": "en_CC", "NF": "en_NF", "AQ": "en_AQ",
    "HM": "en_HM", "PN": "en_PN", "GI": "en_GI", "JE": "en_JE",
    "GG": "en_GG", "IM": "en_IM", "MT": "en_MT",
    # German-speaking countries
    "DE": "de_DE", "AT": "de_AT", "CH": "de_CH", "LI": "de_LI",
    # French-speaking countries
    "FR": "fr_FR", "BE": "fr_BE", "LU": "fr_LU",
    "GP": "fr_GP", "MQ": "fr_MQ", "BL": "fr_BL", "MF": "fr_MF",
    "PM": "fr_PM", "NC": "fr_NC", "PF": "fr_PF", "TF": "fr_TF",
    "MC": "fr_MC", "HT": "fr_HT", "DJ": "fr_DJ", "CF": "fr_CF",
    "TD": "fr_TD", "CM": "fr_CM", "GA": "fr_GA", "CG": "fr_CG",
    "CD": "fr_CD", "MG": "fr_MG", "GN": "fr_GN", "CI": "fr_CI",
    "TG": "fr_TG", "BJ": "fr_BJ", "NE": "fr_NE", "BF": "fr_BF",
    "ML": "fr_ML", "SN": "fr_SN", "GF": "fr_GF", "EH": "ar_EH",
    # Italian-speaking countries
    "IT": "it_IT", "SM": "it_SM", "VA": "it_VA",
    # Spanish-speaking countries
    "ES": "es_ES", "MX": "es_MX", "AR": "es_AR", "CO": "es_CO",
    "CL": "es_CL", "PE": "es_PE", "VE": "es_VE", "UY": "es_UY",
    "PY": "es_PY", "BO": "es_BO", "EC": "es_EC", "PR": "es_PR",
    "DO": "es_DO", "GT": "es_GT", "SV": "es_SV", "HN": "es_HN",
    "NI": "es_NI", "CR": "es_CR", "PA": "es_PA", "CU": "es_CU",
    # Portuguese-speaking countries
    "PT": "pt_PT", "BR": "pt_BR", "AO": "pt_AO", "MZ": "pt_MZ",
    "CV": "pt_CV", "GW": "pt_GW", "TL": "pt_TL",
    # Dutch-speaking countries
    "NL": "nl_NL", "SR": "nl_SR",
    # Other European countries
    "PL": "pl_PL", "RU": "ru_RU", "TR": "tr_TR", "SE": "sv_SE",
    "NO": "nb_NO", "DK": "da_DK", "FI": "fi_FI", "GR": "el_GR",
    "CZ": "cs_CZ", "HU": "hu_HU", "RO": "ro_RO", "BG": "bg_BG",
    "HR": "hr_HR", "SK": "sk_SK", "SI": "sl_SI", "LT": "lt_LT",
    "LV": "lv_LV", "EE": "et_EE", "IS": "is_IS", "CY": "el_CY",
    "SJ": "nb_SJ", "AX": "sv_AX", "FO": "fo_FO", "GL": "kl_GL",
    "AD": "ca_AD", "MD": "ro_MD", "BA": "bs_BA", "ME": "sr_ME",
    "MK": "mk_MK", "RS": "sr_RS", "XK": "sq_XK", "AL": "sq_AL",
    "UA": "uk_UA", "BY": "be_BY",
    # Asian countries
    "JP": "ja_JP", "KR": "ko_KR", "CN": "zh_CN", "TW": "zh_TW",
    "HK": "zh_HK", "MO": "zh_MO", "VN": "vi_VN", "TH": "th_TH",
    "ID": "id_ID", "MY": "ms_MY", "BN": "ms_BN", "MM": "my_MM",
    "KH": "km_KH", "LA": "lo_LA", "MN": "mn_MN", "KZ": "kk_KZ",
    "UZ": "uz_UZ", "AF": "ps_AF", "AM": "hy_AM", "AZ": "az_AZ",
    "GE": "ka_GE", "PK": "ur_PK", "BD": "bn_BD", "LK": "si_LK",
    "NP": "ne_NP", "BT": "dz_BT", "MV": "dv_MV",
    # Middle Eastern countries
    "IL": "he_IL", "SA": "ar_SA", "AE": "ar_AE", "IQ": "ar_IQ",
    "IR": "fa_IR", "YE": "ar_YE", "OM": "ar_OM", "QA": "ar_QA",
    "BH": "ar_BH", "KW": "ar_KW", "JO": "ar_JO", "LB": "ar_LB",
    "SY": "ar_SY", "PS": "ar_PS", "EG": "ar_EG", "DZ": "ar_DZ",
    "MA": "ar_MA", "TN": "ar_TN", "LY": "ar_LY", "SD": "ar_SD",
    "KM": "ar_KM", "MR": "ar_MR",
    # African countries
    "ET": "am_ET", "TZ": "sw_TZ", "RW": "rw_RW", "BI": "rn_BI",
    "SO": "so_SO", "ER": "ti_ER",
}

def _build_comprehensive_country_mapping():
    """
    Dynamically build comprehensive country code to Faker locale mapping.
    Uses pycountry to get all ISO 3166-1 alpha-2 codes and maps them intelligently.
    Ensures all countries have a locale mapping (defaults to en_US for unmapped countries).
    """
    # Start with base mappings (reuse to avoid duplication)
    mapping = _BASE_FAKER_LOCALE_MAP.copy()
    
    # Add all countries from pycountry with intelligent fallbacks
    # This ensures every ISO 3166-1 alpha-2 code has a mapping
    for country in pycountry.countries:
        if hasattr(country, 'alpha_2'):
            alpha_2 = country.alpha_2.upper()
            if alpha_2 not in mapping:
                # Default fallback to en_US for unmapped countries
                # This ensures all country codes are supported
                mapping[alpha_2] = 'en_US'
    
    return mapping

# Build comprehensive mapping - ensures all ISO 3166-1 alpha-2 codes are supported
ISO_TO_FAKER_LOCALE = _build_comprehensive_country_mapping()

def get_faker_locale(iso_code: str) -> str:
    """
    Get Faker locale for a given ISO 3166-1 alpha-2 country code.
    Supports all country codes with intelligent fallbacks.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "FR")
    
    Returns:
        Faker locale string (e.g., 'en_US', 'vi_VN', 'fr_FR')
        Falls back to 'en_US' if locale not found or invalid
    """
    iso_code = iso_code.upper()
    
    # Validate ISO code exists
    if iso_code not in COUNTRY_LOOKUP:
        return "en_US"
    
    locale = ISO_TO_FAKER_LOCALE.get(iso_code)
    if locale:
        if ',' in locale:
            locale = locale.split(',')[0].strip()
        return locale
    
    # Fallback: try to infer from country name or use default
    return "en_US"

def generate_full_name(iso_code: str, gender: Optional[str] = None) -> Tuple[str, str]:
    """
    Generate a full name using Mimesis (or Faker fallback) based on country locale.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
        gender: Optional gender ('male' or 'female')
    
    Returns:
        Tuple of (full_name, gender)
    """
    # Try Mimesis first (primary)
    if MIMESIS_AVAILABLE and Person is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                person = _get_cached_person(locale)
                if person:
                    if gender and gender.lower() in ['male', 'female']:
                        try:
                            if gender.lower() == 'male':
                                first_name = person.first_name(gender=MimesisGender.MALE)
                                last_name = person.last_name()
                                name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                                return (name, 'male')
                            elif gender.lower() == 'female':
                                first_name = person.first_name(gender=MimesisGender.FEMALE)
                                last_name = person.last_name()
                                name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                                return (name, 'female')
                        except Exception:
                            pass
                    
                    name = _filter_vietnamese_titles(person.full_name(), iso_code)
                    inferred_gender = infer_gender_from_name(name)
                    return (name, inferred_gender)
        except Exception:
            pass
    
    # Fallback to Faker if Mimesis is not available
    if FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if not fake:
                return (f"John Doe ({iso_code})", "male")
            
            if gender and gender.lower() in ['male', 'female']:
                try:
                    if gender.lower() == 'male':
                        first_name = fake.first_name_male() if hasattr(fake, 'first_name_male') else fake.first_name()
                        last_name = fake.last_name()
                        name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                        return (name, 'male')
                    elif gender.lower() == 'female':
                        first_name = fake.first_name_female() if hasattr(fake, 'first_name_female') else fake.first_name()
                        last_name = fake.last_name()
                        name = _filter_vietnamese_titles(f"{first_name} {last_name}", iso_code)
                        return (name, 'female')
                except Exception:
                    pass
            
            name = _filter_vietnamese_titles(fake.name(), iso_code)
            inferred_gender = infer_gender_from_name(name)
            return (name, inferred_gender)
        except Exception:
            pass
    
    return (f"John Doe ({iso_code})", "male")

# Cache for Address instances (performance optimization)
_address_cache: Dict[Any, Any] = {}

def _get_cached_address(locale) -> Optional[Address]:
    """
    Get cached Address instance for locale.
    Safe for concurrent reads; cache population may race (duplicate initialization) but is benign.
    Uses get → create → setdefault pattern to avoid evaluating expensive constructor on every miss.
    """
    if not MIMESIS_AVAILABLE or Address is None:
        return None
    # Check cache first (fast path)
    obj = _address_cache.get(locale)
    if obj is not None:
        return obj
    # Cache miss: create instance, then use setdefault to handle races
    try:
        obj = Address(locale)
        _address_cache.setdefault(locale, obj)
        # Return what's actually in cache (may be different instance if race occurred)
        return _address_cache[locale]
    except Exception:
        return None

def generate_state_or_region(iso_code: str) -> str:
    """Generate a state or region name using Mimesis (or Faker fallback) based on country locale."""
    # Try Mimesis first (primary)
    if MIMESIS_AVAILABLE and Address is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                address = _get_cached_address(locale)
                if address:
                    try:
                        return address.state()
                    except Exception:
                        try:
                            return address.region()
                        except Exception:
                            return address.city()
        except Exception:
            pass
    
    # Fallback to Faker if Mimesis is not available
    if FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if not fake:
                return f"Region ({iso_code})"
            if hasattr(fake, 'state'):
                return fake.state()
            elif hasattr(fake, 'administrative_unit'):
                return fake.administrative_unit()
            elif hasattr(fake, 'province'):
                return fake.province()
            else:
                return fake.city()
        except Exception:
            try:
                fake = _get_cached_faker("en_US")
                if fake:
                    if hasattr(fake, 'state'):
                        return fake.state()
                    else:
                        return fake.city()
            except Exception:
                pass
    
    return f"Region ({iso_code})"

def generate_city_with_state(iso_code: str, state_name: Optional[str] = None) -> Tuple[str, str]:
    """Generate a city name that matches the state/region using Mimesis (or Faker fallback)."""
    # Try Mimesis first (primary)
    if MIMESIS_AVAILABLE and Address is not None:
        try:
            locale = _get_mimesis_locale(iso_code)
            if locale is not None:
                address = _get_cached_address(locale)
                if address:
                    city = address.city()
                    
                    if state_name:
                        return (city, state_name)
                    else:
                        state = generate_state_or_region(iso_code)
                        return (city, state)
        except Exception:
            pass
    
    # Fallback to Faker if Mimesis is not available
    if FAKER_AVAILABLE:
        try:
            locale = get_faker_locale(iso_code)
            fake = _get_cached_faker(locale)
            if fake:
                if state_name:
                    city = fake.city()
                    return (city, state_name)
                else:
                    state = generate_state_or_region(iso_code)
                    city = fake.city()
                    return (city, state)
        except Exception:
            try:
                fake = _get_cached_faker("en_US")
                if fake:
                    if state_name:
                        city = fake.city()
                        return (city, state_name)
                    else:
                        state = fake.state() if hasattr(fake, 'state') else "Unknown"
                        city = fake.city()
                        return (city, state)
            except Exception:
                pass
    
    return (f"City ({iso_code})", state_name or f"Region ({iso_code})")

def generate_city(iso_code: str) -> str:
    """Generate a city name using Mimesis (or Faker fallback) based on country locale."""
    city, _ = generate_city_with_state(iso_code)
    return city

def generate_street_address(iso_code: str) -> str:
    """Generate street address using country-specific templates (no Faker)"""
    iso_code = iso_code.upper()
    numbers = random.randint(1, 9999)
    
    if iso_code == "JP":
        building = random.randint(1, 99)
        block = random.randint(1, 99)
        unit = random.randint(1, 99)
        streets = get_street_names(iso_code)
        street = random.choice(streets)
        return f"{building}-{block}-{unit} {street}"
    
    streets = get_street_names(iso_code)
    street = random.choice(streets)
    return f"{numbers} {street}"

def generate_postal_code(iso_code: str) -> str:
    """Generate postal code using country-specific format templates (no Faker)"""
    iso_code = iso_code.upper()
    return get_postal_code(iso_code)

def generate_phone(iso_code: str, format_output: bool = False) -> str:
    """Generate phone number using country-specific format templates (no Faker)"""
    iso_code = iso_code.upper()
    phone = get_phone_number(iso_code)
    
    if format_output and phonenumbers is not None:
        formatted = format_phone_number(phone, iso_code)
        if formatted:
            return formatted
    
    return phone

def generate_phone_with_validation(iso_code: str, state: Optional[str] = None) -> str:
    """Generate phone number validated with phonenumbers library."""
    phone = generate_phone(iso_code, format_output=False)
    
    if phonenumbers is not None:
        for attempt in range(_MAX_PHONE_VALIDATION_ATTEMPTS):
            try:
                parsed = phonenumbers.parse(phone, iso_code.upper())
                if phonenumbers.is_valid_number(parsed):
                    formatted = phonenumbers.format_number(parsed, PhoneNumberFormat.E164)
                    return formatted if formatted else phone
            except (NumberParseException, Exception):
                pass
            
            # Regenerate if invalid
            phone = generate_phone(iso_code, format_output=False)
    
    return phone

def _get_pgeocode_instance(iso_code: str):
    """Get or create a pgeocode instance for a country (with caching)."""
    if not PGEONCODE_AVAILABLE or not pgeocode:
        return None
    
    iso_upper = iso_code.upper()
    if iso_upper not in _pgeocode_cache:
        try:
            _pgeocode_cache[iso_upper] = pgeocode.Nominatim(iso_upper)
        except Exception:
            _pgeocode_cache[iso_upper] = None
    
    return _pgeocode_cache.get(iso_upper)

def generate_postal_code_and_city(iso_code: str, state: Optional[str] = None) -> Tuple[str, str]:
    """Generate postal code and city together for international countries to ensure they match."""
    nomi = _get_pgeocode_instance(iso_code)
    if nomi:
        try:
            if state:
                results = nomi.query_postal_code(state)
                if results is not None and not results.empty:
                    sample_size = min(50, len(results))
                    if PANDAS_AVAILABLE and pd:
                        sample = results.sample(n=sample_size) if len(results) > sample_size else results
                    else:
                        indices = random.sample(range(len(results)), min(sample_size, len(results)))
                        sample = results.iloc[indices] if hasattr(results, 'iloc') else results
                    
                    for _, row in sample.iterrows():
                        postal_code = str(row.get('postal_code', '')).strip()
                        city = None
                        
                        for col in ['place_name', 'city', 'municipality', 'county']:
                            if col in row:
                                val = row[col]
                                if PANDAS_AVAILABLE and pd:
                                    if pd.notna(val):
                                        city_val = str(val).strip()
                                    else:
                                        continue
                                else:
                                    city_val = str(val).strip() if val else None
                                
                                if city_val and len(city_val) > 1 and city_val.lower() != 'nan':
                                    city = city_val
                                    break
                        
                        if postal_code and len(postal_code.strip()) > 0 and city:
                            return (postal_code.strip(), city)
        except Exception:
            pass
    
    # Fallback
    postal_code = generate_postal_code(iso_code)
    city, _ = generate_city_with_state(iso_code, state)
    return (postal_code, city)

def generate_postal_code_with_validation(iso_code: str, city: Optional[str] = None, state: Optional[str] = None) -> str:
    """Generate postal code with validation using pgeocode."""
    # Try pgeocode first
    nomi = _get_pgeocode_instance(iso_code)
    if nomi:
        try:
            if city:
                results = nomi.query_postal_code(city)
                if results is not None and not results.empty:
                    valid_codes = results['postal_code'].dropna().unique()
                    if len(valid_codes) > 0:
                        return str(random.choice(valid_codes))
        except Exception:
            pass
    
    # Fallback
    return generate_postal_code(iso_code)

# Quick validation assertions to lock in behavior
if __name__ == "__main__":
    # Test formatted input handling
    assert luhn_is_valid("4242 4242-4242 4242") is True
    assert mask_pan("4242 4242-4242 4242") == "**** **** **** 4242"
    
    # Test empty/non-digit input handling
    assert calculate_luhn_check_digit("----") == ""
    assert luhn_is_valid("----") is False
    assert luhn_is_valid("") is False
    assert luhn_is_valid(None) is False
    assert mask_pan("") == "****"
    assert mask_pan(None) == "****"

