"""
Data generator module for creating fake user profiles
"""
import random
import string
import unicodedata
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

import pycountry
try:
    import phonenumbers
    from phonenumbers import NumberParseException, PhoneNumberFormat
except ImportError:
    phonenumbers = None
    NumberParseException = None
    PhoneNumberFormat = None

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
    """Get country name from ISO code - deterministic lookup table, NO AI"""
    iso_code = iso_code.upper()
    country_name = COUNTRY_LOOKUP.get(iso_code)
    assert country_name is not None, f"Invalid ISO code: {iso_code}"
    return country_name

# =========================
# Phone Number Validation (phonenumbers)
# =========================

def validate_phone_number(phone: str, iso_code: Optional[str] = None) -> bool:
    """
    Validate phone number using phonenumbers library.
    
    Args:
        phone: Phone number string
        iso_code: Optional ISO country code for validation context
    
    Returns:
        True if valid, False otherwise
    """
    if phonenumbers is None:
        return False
    
    try:
        # Parse phone number
        if iso_code:
            parsed = phonenumbers.parse(phone, iso_code.upper())
        else:
            parsed = phonenumbers.parse(phone, None)
        
        # Check if valid
        return phonenumbers.is_valid_number(parsed)
    except (NumberParseException, Exception):
        return False

def format_phone_number(phone: str, iso_code: Optional[str] = None, 
                       format_type: Optional[Any] = None) -> Optional[str]:
    """
    Format phone number using phonenumbers library.
    
    Args:
        phone: Phone number string
        iso_code: Optional ISO country code for parsing context
        format_type: Format type (INTERNATIONAL, NATIONAL, E164, etc.)
                     Defaults to INTERNATIONAL if not specified
    
    Returns:
        Formatted phone number string, or None if parsing fails
    """
    if phonenumbers is None or PhoneNumberFormat is None:
        return None
    
    try:
        # Use INTERNATIONAL format as default
        if format_type is None:
            format_type = PhoneNumberFormat.INTERNATIONAL
        
        # Parse phone number
        if iso_code:
            parsed = phonenumbers.parse(phone, iso_code.upper())
        else:
            parsed = phonenumbers.parse(phone, None)
        
        # Format according to requested format
        return phonenumbers.format_number(parsed, format_type)
    except (NumberParseException, Exception):
        return None

def get_phone_country_code(phone: str) -> Optional[str]:
    """
    Get country code from phone number using phonenumbers library.
    
    Args:
        phone: Phone number string
    
    Returns:
        ISO country code (2 letters), or None if cannot determine
    """
    if phonenumbers is None:
        return None
    
    try:
        parsed = phonenumbers.parse(phone, None)
        region = phonenumbers.region_code_for_number(parsed)
        return region if region else None
    except (NumberParseException, Exception):
        return None

def infer_gender_from_name(full_name: str) -> str:
    """
    Infer gender from name using common patterns
    Returns: 'male', 'female', or 'other'
    """
    if not full_name:
        return random.choice(["male", "female", "other"])
    
    name_lower = full_name.lower()
    name_parts = name_lower.split()
    
    # Common female name patterns (first names)
    female_first_names = [
        'emily', 'emma', 'sophie', 'sarah', 'marie', 'maria', 'maría', 'anna', 'ana',
        'sanne', 'giulia', 'sofía', 'fatima', 'sunita', 'lim', 'ling', 'mei',
        'hong', 'thu', 'lan', 'mai', 'ngoc', 'hoa', 'yen', 'linh', 'ha',
        'yuki', 'sakura', 'akiko', 'yumi', 'naomi', 'mei', 'hana',
        'so-young', 'min-jung', 'ji-eun', 'hye-jin', 'seo-yeon',
        'xiaoli', 'mei', 'fang', 'jing', 'li', 'yan', 'hui', 'wen'
    ]
    
    # Common male name patterns (first names)
    male_first_names = [
        'arun', 'arjun',
        'johannes', 'erik', 'james', 'john', 'michael', 'david', 'robert',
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
        'seung-jae', 'min-ho', 'ji-hoon', 'dong-hyun', 'sang-min',
        'xiaoming', 'wei', 'jun', 'ming', 'feng', 'lei', 'gang', 'qiang',
        'sipho', 'thabo', 'kwame', 'kofi'
    ]
    
    # Vietnamese female patterns
    vietnamese_female_patterns = ['le thi', 'nguyen thi', 'tran thi', 'pham thi', 'hoang thi']
    
    # Check Vietnamese patterns first (most specific)
    for pattern in vietnamese_female_patterns:
        if pattern in name_lower:
            return "female"
    
    # Check first name (most reliable indicator)
    if name_parts:
        first_name = name_parts[0]
        
        # Check for female patterns
        for pattern in female_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "female"
        
        # Check for male patterns
        for pattern in male_first_names:
            if pattern == first_name or first_name.startswith(pattern) or pattern in first_name:
                return "male"
    
    # Check full name for additional patterns
    for pattern in female_first_names:
        if pattern in name_lower:
            return "female"
    
    for pattern in male_first_names:
        if pattern in name_lower:
            return "male"
    
    # Fallback: random if cannot determine
    return random.choice(["male", "female", "other"])

def generate_gender(full_name: str = None) -> str:
    """
    Generate gender - infer from name if provided, otherwise random
    """
    if full_name:
        return infer_gender_from_name(full_name)
    return random.choice(["male", "female", "other"])

def generate_birthday() -> str:
    age = random.randint(18, 80)
    days_ago = random.randint(0, 365)
    birth_date = datetime.now() - timedelta(days=age * 365 + days_ago)
    return birth_date.strftime("%Y-%m-%d")

# Country calling codes mapped by ISO 3166-1 alpha-2 codes
COUNTRY_CALLING_CODES = {
    "US": "1", "CA": "1", "GB": "44", "DE": "49", "FR": "33", "IT": "39", "ES": "34",
    "NL": "31", "PL": "48", "RU": "7", "TR": "90", "JP": "81", "KR": "82", "CN": "86",
    "IN": "91", "AU": "61", "MX": "52", "BR": "55", "VN": "84", "TH": "66", "ID": "62",
    "PH": "63", "MY": "60", "SG": "65", "NZ": "64", "ZA": "27", "EG": "20", "NG": "234",
    "KE": "254", "AR": "54", "CL": "56", "CO": "57", "PE": "51", "VE": "58", "CH": "41",
    "AT": "43", "BE": "32", "SE": "46", "NO": "47", "DK": "45", "FI": "358", "GR": "30",
    "PT": "351", "IE": "353", "CZ": "420", "HU": "36", "RO": "40", "BG": "359", "HR": "385",
    "SK": "421", "SI": "386", "LT": "370", "LV": "371", "EE": "372", "IS": "354", "LU": "352",
    "MT": "356", "CY": "357", "IL": "972", "SA": "966", "AE": "971", "IQ": "964", "IR": "98",
    "PK": "92", "BD": "880", "LK": "94", "MM": "95", "KH": "855", "LA": "856", "BN": "673",
    "TW": "886", "HK": "852", "MO": "853", "MN": "976", "KZ": "7", "UZ": "998", "AF": "93", "AM": "374", "AZ": "994", "GE": "995",
    "AL": "355", "AW": "297", "UA": "380", "BY": "375", "MD": "373", "BA": "387", "ME": "382", "MK": "389", "RS": "381", "XK": "383",
    "NP": "977", "BT": "975", "MV": "960", "YE": "967", "OM": "968", "QA": "974", "BH": "973",
    "KW": "965", "JO": "962", "LB": "961", "SY": "963", "PS": "970", "DZ": "213", "MA": "212",
    "TN": "216", "LY": "218", "SD": "249", "ET": "251", "UG": "256", "TZ": "255", "RW": "250",
    "BI": "257", "DJ": "253", "SO": "252", "ER": "291", "SS": "211", "CF": "236", "TD": "235",
    "CM": "237", "GA": "241", "CG": "242", "CD": "243", "AO": "244", "ZM": "260", "ZW": "263",
    "BW": "267", "NA": "264", "SZ": "268", "LS": "266", "MW": "265", "MZ": "258", "MG": "261",
    "MU": "230", "SC": "248", "KM": "269", "CV": "238", "GW": "245", "GN": "224", "SL": "232",
    "LR": "231", "CI": "225", "GH": "233", "TG": "228", "BJ": "229", "NE": "227", "BF": "226",
    "ML": "223", "SN": "221", "GM": "220", "GN": "224", "MR": "222", "UY": "598", "PY": "595",
    "BO": "591", "EC": "593", "GY": "592", "SR": "597", "GF": "594", "FK": "500", "GS": "500",
    "FJ": "679", "PG": "675", "SB": "677", "VU": "678", "NC": "687", "PF": "689", "WS": "685",
    "TO": "676", "TV": "688", "KI": "686", "NR": "674", "PW": "680", "FM": "691", "MH": "692",
    "AS": "684", "GU": "671", "MP": "670", "VI": "1340", "PR": "1787", "DO": "1809", "HT": "509",
    "JM": "1876", "BB": "1246", "AG": "1268", "DM": "1767", "GD": "1473", "LC": "1758", "VC": "1784",
    "KN": "1869", "BS": "1242", "BZ": "501", "GT": "502", "SV": "503", "HN": "504", "NI": "505",
    "CR": "506", "PA": "507", "CU": "53", "KY": "1345", "BM": "1441", "TC": "1649", "VG": "1284",
    "AI": "1264", "MS": "1664", "GP": "590", "MQ": "596", "BL": "590", "MF": "590", "PM": "508",
    "SH": "290", "AC": "247", "TA": "290", "EH": "212", "IO": "246", "CX": "61", "CC": "61",
    "NF": "672", "AQ": "672", "TF": "262", "HM": "672", "PN": "870", "SJ": "47", "AX": "358",
    "FO": "298", "GL": "299", "GI": "350", "AD": "376", "MC": "377", "SM": "378", "VA": "39",
    "LI": "423", "JE": "44", "GG": "44", "IM": "44", "YU": "381", "CS": "381", "AN": "599",
    "TL": "670", "EH": "212", "XK": "383", "SS": "211", "PS": "970"
}

def get_country_calling_code(iso_code: str) -> str:
    """Get country calling code from ISO 3166-1 alpha-2 code"""
    return COUNTRY_CALLING_CODES.get(iso_code.upper(), None)

def generate_phone(iso_code: str, format_output: bool = False) -> str:
    """
    Generate phone number using country-specific format templates (no Faker)
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
        format_output: If True, format phone number using phonenumbers library (default: False)
    
    Returns:
        Phone number string (formatted if format_output=True and library available)
    """
    iso_code = iso_code.upper()
    
    # Use phone format from data file
    phone = get_phone_number(iso_code)
    
    # Optionally format using phonenumbers library
    if format_output and phonenumbers is not None:
        formatted = format_phone_number(phone, iso_code)
        if formatted:
            return formatted
    
    return phone

def generate_street_address(iso_code: str) -> str:
    """Generate street address using country-specific templates (no Faker)"""
    iso_code = iso_code.upper()
    numbers = random.randint(1, 9999)
    
    # Special format for Japan
    if iso_code == "JP":
        building = random.randint(1, 99)
        block = random.randint(1, 99)
        unit = random.randint(1, 99)
        streets = get_street_names(iso_code)
        street = random.choice(streets)
        return f"{building}-{block}-{unit} {street}"
    
    # Use street names from data file
    streets = get_street_names(iso_code)
    street = random.choice(streets)
    return f"{numbers} {street}"

def generate_postal_code(iso_code: str) -> str:
    """Generate postal code using country-specific format templates (no Faker)"""
    iso_code = iso_code.upper()
    return get_postal_code(iso_code)

# All IBAN-related code has been removed

def generate_random_string(length: int) -> str:
    """Generate a random string of lowercase letters and numbers"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def remove_non_ascii(name: str) -> str:
    """Normalize name to remove non-ASCII characters"""
    # Normalize to decompose characters and then filter out non-ASCII ones
    normalized_name = unicodedata.normalize('NFKD', name)
    return ''.join([c for c in normalized_name if ord(c) < 128])

def generate_email_from_name(full_name: str) -> str:
    """
    Generate email from name - freeze identity per request (no reuse).
    
    Args:
        full_name: Full name to generate email from
    
    Returns:
        Generated email address string
    """
    # Remove non-ASCII characters from full name
    full_name = remove_non_ascii(full_name)
    
    name_parts = full_name.lower().split()
    domains = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com"]
    
    # Get unused domain (freeze identity - no reuse)
    domain = tracker.get_unused_domain(domains)
    
    # Generate a random part for the email username
    if len(name_parts) >= 2:
        first = name_parts[0]
        last = name_parts[-1]
        # Generate random email parts using first and last name
        username = f"{first}.{last}{generate_random_string(4)}"
    else:
        # If single name is provided, just generate random characters
        username = f"{generate_random_string(6)}"
    
    email = f"{username}@{domain}"
    
    # Check if email already used, regenerate if needed
    max_attempts = 10
    attempt = 0
    while tracker.is_email_used(email) and attempt < max_attempts:
        username = f"{generate_random_string(6)}"  # regenerate username if email exists
        email = f"{username}@{domain}"
        attempt += 1
        
    tracker.add_email(email)  # Store email in tracker to avoid reuse
    tracker.add_name(full_name)  # Store name to ensure uniqueness
    return email

def calculate_luhn_check_digit(card_number_without_check: str) -> str:
    """
    Calculate Luhn check digit for credit card number
    
    Algorithm:
    1. Starting from right, double every second digit
    2. If doubling > 9, subtract 9
    3. Sum all digits
    4. Check digit = (10 - (sum % 10)) % 10
    """
    digits = [int(d) for d in card_number_without_check]
    # Reverse and process from right to left
    digits.reverse()
    
    total = 0
    for i, digit in enumerate(digits):
        if i % 2 == 0:  # Every second digit (from right)
            doubled = digit * 2
            if doubled > 9:
                doubled -= 9
            total += doubled
        else:
            total += digit
    
    check_digit = (10 - (total % 10)) % 10
    return str(check_digit)

# Constants
CREDIT_CARD_LENGTH = 16
CARD_WITHOUT_CHECK_LENGTH = 15

def generate_credit_card_number(bin_pattern: str, count: int = 10) -> list[str]:
    """
    Generate valid credit card numbers with given BIN pattern
    
    Args:
        bin_pattern: BIN pattern with x's for random digits (e.g., "6258142602xxxxxx")
        count: Number of cards to generate
    
    Returns:
        List of valid credit card numbers (16 digits)
    """
    cards = []
    
    # Extract fixed prefix and count x's
    fixed_prefix = bin_pattern.replace('x', '').replace('X', '')
    x_count = len(bin_pattern) - len(fixed_prefix)
    
    # Credit cards are typically 16 digits
    # If pattern is shorter, we need to fill to 16 digits
    remaining_digits = CREDIT_CARD_LENGTH - len(bin_pattern)
    
    for _ in range(count):
        # Generate random digits for x's
        random_part = "".join([str(random.randint(0, 9)) for _ in range(x_count)])
        
        # Fill remaining digits to make 16 digits total
        if remaining_digits > 0:
            random_part += "".join([str(random.randint(0, 9)) for _ in range(remaining_digits)])
        
        # Construct card number without check digit (first 15 digits)
        card_without_check = fixed_prefix + random_part
        card_without_check = card_without_check[:CARD_WITHOUT_CHECK_LENGTH]  # Ensure 15 digits
        
        # Calculate Luhn check digit
        check_digit = calculate_luhn_check_digit(card_without_check)
        
        # Complete card number
        card_number = card_without_check + check_digit
        
        cards.append(card_number)
    
    return cards

def generate_expiry_date() -> tuple[str, str]:
    """Generate random expiry date (MM, YYYY)"""
    current_year = datetime.now().year
    month = random.randint(1, 12)
    year = random.randint(current_year, current_year + 5)
    return (f"{month:02d}", str(year))

def generate_cvv() -> str:
    """Generate random CVV (3 digits)"""
    return f"{random.randint(100, 999)}"

def get_bin_info(bin_prefix: str) -> Dict[str, str]:
    """
    Get BIN (Bank Identification Number) information
    Basic lookup - can be extended with full BIN database
    """
    # Common BIN patterns (simplified lookup)
    bin_database = {
        "625814": {
            "type": "CREDIT",
            "network": "CHINA_UNIONPAY",
            "level": "BUSINESS",
            "bank": "SAMSUNG CARD CO., LTD.",
            "country": "Korea, Republic of",
            "country_code": "KR"
        },
        "411111": {"type": "CREDIT", "network": "VISA", "level": "CLASSIC", "bank": "Test Bank", "country": "United States", "country_code": "US"},
        "400000": {"type": "CREDIT", "network": "VISA", "level": "CLASSIC", "bank": "Test Bank", "country": "United States", "country_code": "US"},
        "415231": {"type": "DEBIT", "network": "VISA", "level": "CLASSIC", "bank": "BBVA MEXICO S.A.", "country": "Mexico", "country_code": "MX"},
        "520416": {"type": "DEBIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Banco Nacional de Mexico, S.A.", "country": "Mexico", "country_code": "MX"},
        "510000": {"type": "CREDIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Test Bank", "country": "United States", "country_code": "US"},
        "520000": {"type": "CREDIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Test Bank", "country": "United States", "country_code": "US"},
    }
    
    # Try to find exact match or closest match
    for bin_key, info in bin_database.items():
        if bin_prefix.startswith(bin_key):
            return info
    
    # Default info if not found
    return {
        "type": "CREDIT",
        "network": "UNKNOWN",
        "level": "STANDARD",
        "bank": "Unknown Bank",
        "country": "Unknown",
        "country_code": "XX"
    }

def generate_python_fields(iso_code: str) -> Dict[str, Any]:
    """
    Generate Python-based fields for a user profile.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        Dictionary containing generated profile fields
    """
    return {
        "country_iso_code": iso_code,
        "country_name": get_country_name(iso_code),
        "gender": generate_gender(),
        "birthday": generate_birthday(),
        "phone": generate_phone(iso_code),
        "street_address": generate_street_address(iso_code),
        "postal_code": generate_postal_code(iso_code),
    }

