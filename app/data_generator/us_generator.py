"""
US-specific data generation logic.
COUNTRY-ISOLATED GENERATOR - Uses real ZIP codes from uszipcode library.
Ensures ZIP → City → State consistency and phone area code matches state.
"""
import os
import random
import warnings
from typing import Dict, Any, Optional, Tuple
from datetime import date
from functools import lru_cache

from .base import get_country_name, _generate_dob, get_deterministic_today

# Try to import uszipcode
# Note: uszipcode has compatibility issues with sqlalchemy_mate
# We catch ImportError and AttributeError (from sqlalchemy_mate.ExtendedBase compatibility issues)
try:
    from uszipcode import SearchEngine
    USZIPCODE_AVAILABLE = True
except (ImportError, AttributeError) as e:
    # Handle ImportError (library not installed) and AttributeError (sqlalchemy_mate compatibility)
    USZIPCODE_AVAILABLE = False
    SearchEngine = None
except Exception as e:
    # Catch any other unexpected errors during import (e.g., version incompatibilities)
    # Log the error but don't crash - the generator will work without uszipcode
    warnings.warn(f"Failed to import uszipcode: {e}. US generator will work with limited functionality.")
    USZIPCODE_AVAILABLE = False
    SearchEngine = None

# Mode switch: Use uszipcode library or synthetic deterministic mode
# Set US_USE_USZIPCODE=0 to force synthetic mode (deterministic across environments)
USE_USZIPCODE = USZIPCODE_AVAILABLE and os.getenv("US_USE_USZIPCODE", "1") == "1"

# US Area codes by state (2-letter abbreviation)
# Focus on major states first, can expand later
US_AREA_CODES = {
    "CA": ["209", "213", "310", "415", "424", "510", "530", "559", "562", "626", "650", "661", "707", "714", "760", "805", "818", "831", "858", "909", "916", "925", "949", "951"],
    "NY": ["212", "315", "332", "347", "516", "518", "585", "607", "631", "646", "716", "718", "845", "914", "917", "929"],
    "TX": ["210", "214", "254", "281", "325", "346", "361", "409", "430", "432", "469", "512", "682", "713", "737", "806", "817", "830", "832", "903", "915", "936", "940", "956", "972", "979"],
    "CT": ["203", "475", "860"],  # Removed 959 - not allocated for public use
    "FL": ["239", "305", "321", "352", "386", "407", "561", "727", "754", "772", "786", "813", "850", "863", "904", "941", "954"],
    "IL": ["217", "224", "309", "312", "331", "618", "630", "708", "773", "779", "815", "847", "872"],
    "PA": ["215", "267", "272", "412", "484", "570", "610", "717", "724", "814", "878"],
    "OH": ["216", "220", "234", "330", "380", "419", "440", "513", "567", "614", "740", "937"],
    "GA": ["229", "404", "470", "478", "678", "706", "762", "770", "912"],
    "NC": ["252", "336", "704", "743", "828", "910", "919", "980", "984"],
    "MI": ["231", "248", "269", "313", "517", "586", "616", "734", "810", "906", "947", "989"],
    "NJ": ["201", "551", "609", "732", "848", "856", "862", "908", "973"],
    "VA": ["276", "434", "540", "571", "703", "757", "804"],
    "WA": ["206", "253", "360", "425", "509", "564"],
    "AZ": ["480", "520", "602", "623", "928"],
    "MA": ["339", "351", "413", "508", "617", "774", "781", "857", "978"],
    "TN": ["423", "615", "629", "731", "865", "901", "931"],
    "IN": ["219", "260", "317", "463", "574", "765", "812", "930"],
    "MO": ["314", "417", "573", "636", "660", "816"],
    "MD": ["240", "301", "410", "443", "667"],
    "WI": ["262", "414", "534", "608", "715", "920"],
    "CO": ["303", "719", "720", "970"],
    "MN": ["218", "320", "507", "612", "651", "763", "952"],
    "SC": ["803", "843", "854", "864"],
    "AL": ["205", "251", "256", "334", "938"],
    "LA": ["225", "318", "337", "504", "985"],
    "KY": ["270", "364", "502", "606", "859"],
    "OR": ["458", "503", "541", "971"],
    "OK": ["405", "539", "580", "918"],
    "UT": ["385", "435", "801"],
    "IA": ["319", "515", "563", "641", "712"],
    "NV": ["702", "725", "775"],
    "AR": ["479", "501", "870"],
    "MS": ["228", "601", "662", "769"],
    "KS": ["316", "620", "785", "913"],
    "NM": ["505", "575"],
    "NE": ["308", "402", "531"],
    "WV": ["304", "681"],
    "ID": ["208", "986"],
    "HI": ["808"],
    "NH": ["603"],
    "ME": ["207"],
    "RI": ["401"],
    "MT": ["406"],
    "DE": ["302"],
    "SD": ["605"],
    "ND": ["701"],
    "AK": ["907"],
    "DC": ["202"],
    "VT": ["802"],
    "WY": ["307"]
}

# US Names dataset (by gender) - Extended for >=9/10 anti-fake naturalness
US_NAMES = {
    "male": [
        # Popular American first names (diverse, multi-generational)
        "Michael", "David", "John", "James", "Robert", "Daniel", "Thomas", "Christopher",
        "Brian", "Kevin", "Tommy", "Brandon", "William", "Richard", "Joseph", "Matthew",
        "Mark", "Donald", "Steven", "Andrew", "Paul", "Joshua", "Kenneth", "Ryan",
        # Additional popular names
        "Anthony", "Charles", "Edward", "Benjamin", "Samuel", "Alexander", "Nicholas",
        "Tyler", "Justin", "Jason", "Eric", "Aaron", "Adam", "Nathan", "Jonathan",
        "Timothy", "Patrick", "Sean", "Jeremy", "Scott", "Travis", "Gregory", "Kyle",
        # Hispanic American names (US diversity)
        "Carlos", "Miguel", "Jose", "Luis", "Antonio", "Francisco", "Juan", "Pedro",
        # Asian American names
        "Kevin", "Brian", "Eric", "Jason", "Alan", "Dennis"
    ],
    "female": [
        # Popular American first names (diverse, multi-generational)
        "Jennifer", "Jessica", "Ashley", "Emily", "Sarah", "Amanda", "Nancy", "Joan",
        "Linda", "Lisa", "Jenny", "Michelle", "Kimberly", "Amy", "Angela", "Melissa",
        "Deborah", "Stephanie", "Rebecca", "Sharon", "Laura", "Cynthia", "Kathleen",
        # Additional popular names
        "Elizabeth", "Patricia", "Maria", "Margaret", "Dorothy", "Betty", "Susan",
        "Mary", "Barbara", "Karen", "Nancy", "Helen", "Sandra", "Donna", "Carol",
        "Katherine", "Christine", "Janet", "Catherine", "Frances", "Ann", "Joyce",
        # Modern names
        "Madison", "Olivia", "Emma", "Sophia", "Isabella", "Mia", "Charlotte", "Amelia",
        # Hispanic American names
        "Maria", "Guadalupe", "Rosa", "Carmen", "Sofia", "Isabella"
    ],
    "last": [
        # Most common US surnames (Census data)
        "Smith", "Johnson", "Brown", "Williams", "Miller", "Davis", "Garcia", "Martinez",
        "Anderson", "Taylor", "Lam", "Nguyen", "Wilson", "Moore", "Jackson", "White",
        "Harris", "Martin", "Thompson", "Robinson", "Clark", "Rodriguez", "Lewis", "Lee",
        # Additional common surnames
        "Walker", "Hall", "Allen", "Young", "King", "Wright", "Scott", "Green",
        "Adams", "Baker", "Nelson", "Carter", "Mitchell", "Perez", "Roberts", "Turner",
        "Phillips", "Campbell", "Parker", "Evans", "Edwards", "Collins", "Stewart", "Sanchez",
        # Diverse surnames
        "Chen", "Wang", "Kim", "Patel", "Shah", "Gonzalez", "Lopez", "Hernandez",
        "Rivera", "Ramirez", "Flores", "Torres", "Morales", "Cruz", "Reyes", "Gomez"
    ]
}

# Generic street names (safe, common across US) - Extended for variety
US_STREET_NAMES = [
    # Classic street names
    "Main St", "Elm St", "Oak St", "Maple Ave", "Pine St", "Cedar Ln",
    "Park Ave", "First St", "Second St", "Washington St", "Lincoln Ave",
    "Church St", "Broadway", "High St", "Market St", "Center St",
    # Additional common street names
    "Third St", "Fourth St", "Fifth St", "Sixth St", "Mill Rd", "River Rd",
    "Lake Dr", "Forest Ave", "Spring St", "Valley Rd", "Hill St", "Meadow Ln",
    "Sunset Blvd", "Sunrise Dr", "Walnut St", "Cherry St", "Chestnut St", "Birch Rd",
    "Willow Way", "Orchard Dr", "School St", "Academy Ave", "College St", "University Ave",
    # Residential street types
    "Franklin St", "Jefferson Ave", "Madison Blvd", "Monroe Dr", "Jackson Way",
    "Adams Rd", "Harrison Ln", "Cleveland Ave", "McKinley St", "Roosevelt Blvd",
    # Nature-themed
    "Deer Run", "Eagle Ct", "Fox Trail", "Bear Creek Rd", "Wolf Den Ln",
    "Hawk Ridge", "Falcon Way", "Sparrow Ln", "Robin Ct", "Cardinal Dr"
]

def _get_city_zip_mappings() -> Dict[str, Dict[str, list]]:
    """
    Get city-ZIP mappings for validation and generation.
    Returns mapping of state -> city -> list of (min_zip, max_zip) tuples.
    """
    return {
        "ME": {"Portland": [(4101, 4115), (4108, 4108)]},
        "IN": {"Indianapolis": [(46000, 46299), (46300, 46399)]},
        "TX": {"Houston": [(77000, 77099), (77200, 77299)]},
        "CA": {"Los Angeles": [(90000, 90099), (90200, 90299)]},
        "NY": {"New York": [(10000, 10099), (10100, 10199)]},
        "FL": {"Miami": [(33100, 33199)]},
        "IL": {"Chicago": [(60600, 60699)]},
        "PA": {"Philadelphia": [(19100, 19199)]},
        "OH": {"Columbus": [(43200, 43299)]},
        "GA": {"Atlanta": [(30300, 30399)]},
        "NC": {"Charlotte": [(28200, 28299)]},
        "MI": {"Detroit": [(48200, 48299)]},
        "NJ": {"Newark": [(7102, 7108), (7112, 7112), (7114, 7114)]},  # Newark valid ZIPs only
        "VA": {"Richmond": [(23200, 23299)]},
        "WA": {"Seattle": [(98100, 98199)]},
        "AZ": {"Phoenix": [(85000, 85099)]},
        "MA": {"Boston": [(2100, 2199), (2200, 2299)]},
        "TN": {"Nashville": [(37200, 37299)]},
        "MO": {"Kansas City": [(64100, 64199)]},
        "MD": {"Baltimore": [(21200, 21299)]},
        "WI": {"Milwaukee": [(53200, 53299)]},
        "CO": {"Denver": [(80200, 80299)]},
        "MN": {"Minneapolis": [(55400, 55499)]},
        "SC": {"Columbia": [(29200, 29299)]},
        "AL": {"Birmingham": [(35200, 35299)]},
        "LA": {"New Orleans": [(70100, 70199)]},
        "KY": {"Louisville": [(40200, 40299)]},
        "OR": {"Portland": [(97200, 97299)]},
        "OK": {"Oklahoma City": [(73100, 73199)]},
        "UT": {"Salt Lake City": [(84100, 84199)]},
        "IA": {"Des Moines": [(50300, 50399)]},
        "NV": {"Las Vegas": [(89100, 89199)]},
        "AR": {"Little Rock": [(72200, 72299)]},
        "MS": {"Jackson": [(39200, 39299)]},
        "KS": {"Wichita": [(67200, 67299)]},
        "NM": {"Albuquerque": [(87100, 87199)]},
        "NE": {"Omaha": [(68100, 68199)]},
        "WV": {"Charleston": [(25300, 25399)]},
        "ID": {"Boise": [(83700, 83799)]},
        "HI": {"Honolulu": [(96800, 96899)]},
        "NH": {"Manchester": [(3100, 3199)]},
        "RI": {"Providence": [(2900, 2999)]},
        "MT": {"Billings": [(59101, 59106)]},  # Billings residential ZIPs only (excludes PO Box ZIPs)
        "DE": {"Wilmington": [(19800, 19899)]},
        "SD": {"Sioux Falls": [(57100, 57199)]},
        "ND": {"Fargo": [(58102, 58105), (58107, 58109)]},
        "AK": {"Anchorage": [(99500, 99599)]},
        "DC": {"Washington": [(20000, 20099)]},
        "VT": {"Burlington": [(5400, 5499)]},
        "WY": {"Cheyenne": [(82000, 82099)]},
        "CT": {"Hartford": [(6101, 6120)]},
    }


def _validate_us_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for US profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on US standards:
    - Full Name: Latin letters + spaces only, 2-50 characters
    - State: Must be valid 2-letter uppercase state code
    - City: Must exist and not be placeholder
    - ZIP Code: 5 digits, must match city and state
    - Phone: +1 followed by 10 digits, area code must match state
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Valid format with number and street name
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces only, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if not full_name or len(full_name) < 2 or len(full_name) > 50:
        return False
    # Regex: ^[A-Za-z\s]{2,50}$ - only Latin letters and spaces
    if not re.match(r'^[A-Za-z\s]{2,50}$', full_name):
        return False
    
    # Rule 2: State - Must be valid 2-letter uppercase state code
    state = str(profile.get("state_or_region", "")).strip().upper()
    if len(state) != 2 or not state.isalpha():
        return False
    if state not in US_AREA_CODES:
        return False
    
    # Rule 3: City - Must exist (not empty, not "City" placeholder)
    city = str(profile.get("city", "")).strip()
    if not city or city.lower() == "city" or len(city) < 2:
        return False
    
    # Rule 4: ZIP Code - Must be 5 digits
    zip_code = str(profile.get("postal_code", ""))
    if len(zip_code) != 5 or not zip_code.isdigit():
        return False
    
    # Rule 5: CRITICAL - ZIP must match City and State (coherence check)
    # First check city_zip_mappings for exact matches
    zip_int = int(zip_code)
    
    # City-ZIP mappings (shared with generate function)
    # If city has specific ZIP mapping, validate against it first
    city_zip_mappings = _get_city_zip_mappings()
    if state in city_zip_mappings and city in city_zip_mappings[state]:
        zip_ranges = city_zip_mappings[state][city]
        if not any(lo <= zip_int <= hi for lo, hi in zip_ranges):
            return False  # ZIP doesn't match city-specific range
    
    # Also verify ZIP lookup returns the same city and state (if uszipcode available)
    if USZIPCODE_AVAILABLE:
        zip_info = _lookup_zip_info(zip_code)
        if zip_info:
            # ZIP lookup must return the same state
            if zip_info.get("state") != state:
                return False
            # ZIP lookup city should match (case-insensitive, allow partial match for major cities)
            lookup_city = zip_info.get("city", "").lower().strip()
            profile_city = city.lower().strip()
            # Exact match or city name contains lookup city (for cases like "Portland" vs "Portland, ME")
            if lookup_city and profile_city:
                # Remove common suffixes and compare
                lookup_base = lookup_city.split(",")[0].strip()
                profile_base = profile_city.split(",")[0].strip()
                if lookup_base != profile_base and lookup_base not in profile_base and profile_base not in lookup_base:
                    # If city has specific mapping, reject mismatch
                    if state in city_zip_mappings and city in city_zip_mappings[state]:
                        return False  # Strict validation for mapped cities
                    # Otherwise, check state range as fallback
                    if state in US_STATE_ZIP_RANGES:
                        zip_ranges = US_STATE_ZIP_RANGES[state]
                        in_range = any(lo <= zip_int <= hi for lo, hi in zip_ranges)
                        if not in_range:
                            return False
                    else:
                        return False
    else:
        # Fallback: Check if ZIP is in state range when uszipcode is not available
        # But if city has specific mapping, use that instead
        if state not in city_zip_mappings or city not in city_zip_mappings[state]:
            if state in US_STATE_ZIP_RANGES:
                zip_ranges = US_STATE_ZIP_RANGES[state]
                in_range = any(lo <= zip_int <= hi for lo, hi in zip_ranges)
                if not in_range:
                    return False
    
    # Rule 6: Phone - Format: +1 followed by 10 digits, area code must match state
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+1"):
        return False
    
    # Extract digits after +1
    phone_digits = phone[2:].replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Area code (first 3 digits) must be valid for the state
    area_code = phone_digits[:3]
    if area_code not in US_AREA_CODES.get(state, []):
        return False
    
    # Rule 7: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 18 and 100
        if age < 18 or age > 100:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
        
        # Date must not be in the future
        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False
    
    # Rule 8: Street Address - Must have number and street name
    # Legit > 9/10: Reject fake patterns and PO Box ZIPs with street addresses
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False
    
    # Check format: number followed by street name
    # Regex: ^[0-9A-Za-z\s.#-]{5,100}$ - allows numbers, letters, spaces, and common address chars
    if not re.match(r'^[0-9A-Za-z\s.#-]{5,100}$', street_address):
        return False
    
    # Must start with a number
    parts = street_address.split()
    if not parts or not parts[0].isdigit():
        return False
    
    # Legit > 9/10: Reject obvious fake patterns
    street_number_str = parts[0]
    if (street_number_str == "000" or street_number_str == "123" or street_number_str == "999" or
        street_number_str == "1111" or street_number_str == "2222" or street_number_str == "9999"):
        return False
    
    # Legit > 9/10: Reject PO Box indicators in street address (should use PO Box field instead)
    street_lower = street_address.lower()
    if "po box" in street_lower or "p.o. box" in street_lower or "post office box" in street_lower:
        return False
    
    # Legit > 9/10: Reject placeholder patterns
    if "test" in street_lower or "fake" in street_lower or "sample" in street_lower:
        return False
    
    # Rule 9: Gender - Must be valid value
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    return True

def _generate_us_name(rng: random.Random, gender: str) -> str:
    """Generate US name from dataset."""
    if gender.lower() == "male":
        first_name = rng.choice(US_NAMES["male"])
    else:
        first_name = rng.choice(US_NAMES["female"])
    
    last_name = rng.choice(US_NAMES["last"])
    return f"{first_name} {last_name}"

def _generate_us_phone(rng: random.Random, state: str) -> str:
    """Generate US phone number with area code matching state."""
    area_codes = US_AREA_CODES.get(state, ["202"])  # Default to DC if state not found
    area_code = rng.choice(area_codes)
    
    # Generate 7-digit number
    exchange = rng.randint(200, 999)
    number = rng.randint(1000, 9999)
    
    return f"+1{area_code}{exchange}{number}"


def _generate_us_street_address(rng: random.Random) -> str:
    """
    Generate US street address with "legit > 9/10" quality.
    - Avoids fake patterns (000, 123, 999, 1111, etc.)
    - Adds Unit/Apt ~30% of time for "human-ness"
    """
    street_name = rng.choice(US_STREET_NAMES)
    
    # Generate street number: avoid fake patterns
    while True:
        street_number = rng.randint(100, 9999)
        # Reject obvious fake patterns
        street_str = str(street_number)
        if (street_str == "000" or street_str == "123" or street_str == "999" or 
            street_str == "1111" or street_str == "2222" or street_str == "9999" or
            street_str.endswith("000") or street_str.startswith("000")):
            continue
        break
    
    # Build address: ~30% chance to add Unit/Apt for "human-ness"
    # Note: No comma to match validator regex (allows spaces, #, but not commas)
    if rng.random() < 0.3:
        unit_types = ["Apt", "Unit", "Suite", "#"]
        unit_type = rng.choice(unit_types)
        unit_number = rng.randint(1, 500)
        return f"{street_number} {street_name} {unit_type} {unit_number}"
    else:
        return f"{street_number} {street_name}"


# Cached SearchEngine instance (singleton pattern for performance)
_US_SEARCH_ENGINE = None

def _get_us_search_engine():
    """Get or create cached SearchEngine instance."""
    global _US_SEARCH_ENGINE
    if _US_SEARCH_ENGINE is None and USZIPCODE_AVAILABLE and SearchEngine:
        try:
            _US_SEARCH_ENGINE = SearchEngine(simple_zipcode=True)
        except Exception:
            return None
    return _US_SEARCH_ENGINE

def _lookup_zip_info(zip_code: str) -> Optional[Dict[str, str]]:
    """
    Lookup ZIP code using uszipcode library (with LRU cache for performance).
    Returns dict with 'state', 'city' or None if not found.
    
    Normalizes ZIP code to 5 digits (0-padded) for consistent cache keys.
    """
    if not USZIPCODE_AVAILABLE:
        return None
    
    # Normalize ZIP code to 5 digits (0-padded) for consistent cache keys
    try:
        zip_int = int(zip_code)
        zip_code_normalized = f"{zip_int:05d}"
    except (ValueError, TypeError):
        return None
    
    # Use normalized ZIP code for cache lookup
    return _lookup_zip_info_cached(zip_code_normalized)


@lru_cache(maxsize=50000)
def _lookup_zip_info_cached(zip_code: str) -> Optional[Dict[str, str]]:
    """
    Internal cached lookup function (expects normalized 5-digit ZIP code).
    """
    try:
        search = _get_us_search_engine()
        if not search:
            return None
        z = search.by_zipcode(zip_code)
        
        if z and z.state and z.major_city:
            return {
                "state": z.state,
                "city": z.major_city
            }
    except Exception:
        pass
    
    return None

def generate_us_profile(seed: Optional[int] = None, reference_year: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a complete US profile following strict validation.
    Flow: Pick ZIP → Lookup city/state → Validate → Generate
    Uses uszipcode library to ensure ZIP → City → State consistency.
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        reference_year: Base year for DOB calculation (default: BASE_YEAR=2024)
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won\'t drift)
    today = get_deterministic_today(seed)
    # Mode switch: Use synthetic deterministic mode if USE_USZIPCODE is False
    if not USE_USZIPCODE:
        # Synthetic mode: Use city-ZIP mappings directly (deterministic across environments)
        return _generate_us_profile_synthetic(rng, today)
    
    # Real mode: Try uszipcode lookup with fallback
    max_attempts = 50  # Try up to 50 times to find valid ZIP
    
    for attempt in range(max_attempts):
        # Step 1: Pick random ZIP code (0-99999, formatted with leading zeros)
        zip_code = f"{rng.randint(0, 99999):05d}"
        
        # Step 2: Lookup ZIP → city + state
        zip_info = _lookup_zip_info(zip_code)
        
        if not zip_info:
            continue
        
        state = zip_info["state"]
        city = zip_info["city"]
        
        # Step 3: Validate state is in supported area-code map
        if state not in US_AREA_CODES:
            continue
        
        # Step 4: Validate city exists and is not placeholder
        if not city or city.lower() == "city" or len(city.strip()) < 2:
            continue
        
        # Step 4b: CRITICAL - Verify ZIP-City-State coherence
        # Re-lookup to double-check consistency
        verify_info = _lookup_zip_info(zip_code)
        if verify_info:
            if verify_info.get("state") != state:
                continue
            # City should match (case-insensitive, allow variations)
            verify_city = verify_info.get("city", "").lower().strip()
            lookup_city = city.lower().strip()
            if verify_city and lookup_city:
                verify_base = verify_city.split(",")[0].strip()
                lookup_base = lookup_city.split(",")[0].strip()
                if verify_base != lookup_base:
                    # If cities don't match, use the one from lookup
                    city = verify_info["city"]
        
        # Step 5: Pick gender
        gender = rng.choice(["male", "female"])
        
        # Step 6: Pick name ∈ gender (from US_NAMES dataset)
        full_name = _generate_us_name(rng, gender)
        
        # Step 7: Pick phone area code ∈ state
        phone = _generate_us_phone(rng, state)
        
        # Step 8: Pick DOB (age 25-65, deterministic via shared helper)
        birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)
        
        # Step 9: Generate street address (legit > 9/10 requirements)
        street_address = _generate_us_street_address(rng)
        
        # Build profile
        profile = {
            "country_iso_code": "US",
            "country_name": get_country_name("US"),
            "full_name": full_name,
            "city": city,
            "state_or_region": state,
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": zip_code,
        }
        
        # Step 10: Validate profile (auto-reject if fails)
        if _validate_us_profile(profile):
            return profile
    
    # If all attempts failed, use synthetic fallback (no ref_year needed anymore)
    return _generate_us_profile_synthetic(rng, today)


def _generate_us_profile_synthetic(rng: random.Random, today: date) -> Dict[str, Any]:
    """
    Generate US profile using synthetic deterministic datasets (city-ZIP mappings).
    This mode ensures same seed => same output across all environments.
    """
    # Use known city-ZIP mappings to ensure coherence
    # CRITICAL: ZIP codes must match city exactly (e.g., Portland, ME = 04101-04115, not 03915)
    # Use shared city-ZIP mappings function
    city_zip_mappings = _get_city_zip_mappings()
    
    # Pick a state
    state = rng.choice(list(US_AREA_CODES.keys()))
    
    # Try to use city-ZIP mapping for this state
    if state in city_zip_mappings:
        cities = list(city_zip_mappings[state].keys())
        city = rng.choice(cities)
        zip_ranges = city_zip_mappings[state][city]
        zip_range = rng.choice(zip_ranges)
        zip_min, zip_max = zip_range
        zip_code = f"{rng.randint(zip_min, zip_max):05d}"
        actual_state = state
    elif state in US_STATE_ZIP_RANGES:
        # Fallback to state ZIP ranges with major city
        zip_ranges = US_STATE_ZIP_RANGES[state]
        zip_range = rng.choice(zip_ranges)
        zip_min, zip_max = zip_range
        zip_code = f"{rng.randint(zip_min, zip_max):05d}"
        
        # Try to lookup city from ZIP
        zip_info = _lookup_zip_info(zip_code)
        if zip_info and zip_info.get("city") and zip_info["city"].lower() != "city" and len(zip_info["city"].strip()) >= 2:
            city = zip_info["city"]
            if zip_info.get("state") == state:
                actual_state = state
            else:
                actual_state = zip_info.get("state", state)
        else:
            # Use state capital or major city as fallback
            city_fallbacks = {
                "IN": "Indianapolis", "TX": "Houston", "CA": "Los Angeles", "NY": "New York",
                "FL": "Miami", "IL": "Chicago", "PA": "Philadelphia", "OH": "Columbus",
                "GA": "Atlanta", "NC": "Charlotte", "MI": "Detroit", "NJ": "Newark",
                "VA": "Richmond", "WA": "Seattle", "AZ": "Phoenix", "MA": "Boston",
                "TN": "Nashville", "MO": "Kansas City", "MD": "Baltimore", "WI": "Milwaukee",
                "CO": "Denver", "MN": "Minneapolis", "SC": "Columbia", "AL": "Birmingham",
                "LA": "New Orleans", "KY": "Louisville", "OR": "Portland", "OK": "Oklahoma City",
                "UT": "Salt Lake City", "IA": "Des Moines", "NV": "Las Vegas", "AR": "Little Rock",
                "MS": "Jackson", "KS": "Wichita", "NM": "Albuquerque", "NE": "Omaha",
                "WV": "Charleston", "ID": "Boise", "HI": "Honolulu", "NH": "Manchester",
                "ME": "Portland", "RI": "Providence", "MT": "Billings", "DE": "Wilmington",
                "SD": "Sioux Falls", "ND": "Fargo", "AK": "Anchorage", "DC": "Washington",
                "VT": "Burlington", "WY": "Cheyenne", "CT": "Hartford",
            }
            city = city_fallbacks.get(state, "Unknown")
            actual_state = state
    else:
        # Last resort: random ZIP with fallback city (with leading zeros support)
        zip_code = f"{rng.randint(0, 99999):05d}"
        city_fallbacks = {
            "IN": "Indianapolis", "TX": "Houston", "CA": "Los Angeles", "NY": "New York",
            "FL": "Miami", "IL": "Chicago", "PA": "Philadelphia", "OH": "Columbus",
            "GA": "Atlanta", "NC": "Charlotte", "MI": "Detroit", "NJ": "Newark",
            "VA": "Richmond", "WA": "Seattle", "AZ": "Phoenix", "MA": "Boston",
            "TN": "Nashville", "MO": "Kansas City", "MD": "Baltimore", "WI": "Milwaukee",
            "CO": "Denver", "MN": "Minneapolis", "SC": "Columbia", "AL": "Birmingham",
            "LA": "New Orleans", "KY": "Louisville", "OR": "Portland", "OK": "Oklahoma City",
            "UT": "Salt Lake City", "IA": "Des Moines", "NV": "Las Vegas", "AR": "Little Rock",
            "MS": "Jackson", "KS": "Wichita", "NM": "Albuquerque", "NE": "Omaha",
            "WV": "Charleston", "ID": "Boise", "HI": "Honolulu", "NH": "Manchester",
            "ME": "Portland", "RI": "Providence", "MT": "Billings", "DE": "Wilmington",
            "SD": "Sioux Falls", "ND": "Fargo", "AK": "Anchorage", "DC": "Washington",
            "VT": "Burlington", "WY": "Cheyenne", "CT": "Hartford",
        }
        city = city_fallbacks.get(state, "Unknown")
        actual_state = state
    
    gender = rng.choice(["male", "female"])
    
    return {
        "country_iso_code": "US",
        "country_name": get_country_name("US"),
        "full_name": _generate_us_name(rng, gender),
        "city": city,
        "state_or_region": actual_state,
        "gender": gender,
        "birthday": _generate_dob(rng, min_age=25, max_age=65, reference_date=today),
        "phone": _generate_us_phone(rng, actual_state),
        "street_address": _generate_us_street_address(rng),
        "postal_code": zip_code,
    }


def _validate_us_datasets_consistency() -> Tuple[bool, list[str]]:
    """
    Validate consistency and invariants for US datasets.
    
    Checks:
    - US_AREA_CODES: 3-digit area codes, unique per state list
    - city_zip_mappings: Valid ranges, within US_STATE_ZIP_RANGES[state] if applicable
    - US_STATE_ZIP_RANGES: Valid ranges, no exact duplicates
    
    Returns:
        (is_consistent, list_of_errors): Tuple of consistency status and error messages
    """
    errors = []
    
    # Check 1: US_AREA_CODES - area codes should be 3 digits, unique per state
    for state, area_codes in US_AREA_CODES.items():
        if not area_codes:
            errors.append(f"State '{state}' has no area codes defined")
            continue
        
        seen_codes = set()
        for area_code in area_codes:
            if len(area_code) != 3 or not area_code.isdigit():
                errors.append(f"State '{state}' has invalid area code '{area_code}' (must be 3 digits)")
            if area_code in seen_codes:
                errors.append(f"State '{state}' has duplicate area code '{area_code}'")
            seen_codes.add(area_code)
    
    # Check 2: city_zip_mappings - ranges should be valid (min <= max)
    city_zip_mappings = _get_city_zip_mappings()
    for state, cities in city_zip_mappings.items():
        if state not in US_AREA_CODES:
            errors.append(f"city_zip_mappings: State '{state}' not in US_AREA_CODES")
        
        for city, zip_ranges in cities.items():
            for zip_min, zip_max in zip_ranges:
                if zip_min > zip_max:
                    errors.append(
                        f"city_zip_mappings: Invalid range ({zip_min}, {zip_max}) for "
                        f"city '{city}' in state '{state}'"
                    )
                if zip_min < 0 or zip_max > 99999:
                    errors.append(
                        f"city_zip_mappings: ZIP range ({zip_min}, {zip_max}) out of bounds "
                        f"for city '{city}' in state '{state}'"
                    )
    
    # Check 3: US_STATE_ZIP_RANGES - ranges should be valid, no exact duplicates
    seen_ranges = {}  # state -> set of (min, max) tuples
    for state, zip_ranges in US_STATE_ZIP_RANGES.items():
        if state not in US_AREA_CODES:
            errors.append(f"US_STATE_ZIP_RANGES: State '{state}' not in US_AREA_CODES")
        
        if state not in seen_ranges:
            seen_ranges[state] = set()
        
        for zip_min, zip_max in zip_ranges:
            if zip_min > zip_max:
                errors.append(
                    f"US_STATE_ZIP_RANGES: Invalid range ({zip_min}, {zip_max}) for state '{state}'"
                )
            if zip_min < 0 or zip_max > 99999:
                errors.append(
                    f"US_STATE_ZIP_RANGES: ZIP range ({zip_min}, {zip_max}) out of bounds "
                    f"for state '{state}'"
                )
            
            range_tuple = (zip_min, zip_max)
            if range_tuple in seen_ranges[state]:
                errors.append(
                    f"US_STATE_ZIP_RANGES: Duplicate range ({zip_min}, {zip_max}) for state '{state}'"
                )
            seen_ranges[state].add(range_tuple)
    
    # Sort errors for deterministic output in CI
    errors.sort()
    return len(errors) == 0, errors


# Export aliases for compatibility with __init__.py
US_STATE_AREA_CODES = US_AREA_CODES
US_STATE_ABBREVIATIONS = list(US_AREA_CODES.keys())

# US ZIP code ranges by state (approximate ranges for major states)
# Note: US uses uszipcode library for accurate ZIP lookups, but these ranges
# provide approximate boundaries for validation purposes
US_STATE_ZIP_RANGES = {
    "CA": [(90000, 96199)],  # California
    "NY": [(10000, 14999)],  # New York
    "TX": [(75000, 79999)],  # Texas
    "FL": [(32000, 34999)],  # Florida
    "IL": [(60000, 62999)],  # Illinois
    "PA": [(15000, 19999)],  # Pennsylvania
    "OH": [(43000, 45999)],  # Ohio
    "GA": [(30000, 31999)],  # Georgia
    "NC": [(27000, 28999)],  # North Carolina
    "MI": [(48000, 49999)],  # Michigan
    "NJ": [(7000, 8999)],  # New Jersey
    "VA": [(22000, 24699)],  # Virginia
    "WA": [(98000, 99499)],  # Washington
    "AZ": [(85000, 86599)],  # Arizona
    "MA": [(1000, 2799)],  # Massachusetts
    "TN": [(37000, 38999)],  # Tennessee
    "IN": [(46000, 47999)],  # Indiana
    "MO": [(63000, 65999)],  # Missouri
    "MD": [(20600, 21999)],  # Maryland
    "WI": [(53000, 54999)],  # Wisconsin
    "CO": [(80000, 81699)],  # Colorado
    "MN": [(55000, 56799)],  # Minnesota
    "SC": [(29000, 29999)],  # South Carolina
    "AL": [(35000, 36999)],  # Alabama
    "LA": [(70000, 71499)],  # Louisiana
    "KY": [(40000, 42999)],  # Kentucky
    "OR": [(97000, 97999)],  # Oregon
    "OK": [(73000, 74999)],  # Oklahoma
    "UT": [(84000, 84999)],  # Utah
    "IA": [(50000, 52999)],  # Iowa
    "NV": [(89000, 89999)],  # Nevada
    "AR": [(71600, 72999)],  # Arkansas
    "MS": [(38600, 39799)],  # Mississippi
    "KS": [(66000, 67999)],  # Kansas
    "NM": [(87000, 88499)],  # New Mexico
    "NE": [(68000, 69399)],  # Nebraska
    "WV": [(24700, 26999)],  # West Virginia
    "ID": [(83200, 83899)],  # Idaho
    "HI": [(96700, 96999)],  # Hawaii
    "NH": [(3000, 3899)],  # New Hampshire
    "ME": [(3900, 4999)],  # Maine
    "RI": [(2800, 2999)],  # Rhode Island
    "MT": [(59000, 59999)],  # Montana
    "DE": [(19700, 19999)],  # Delaware
    "SD": [(57000, 57799)],  # South Dakota
    "ND": [(58000, 58999)],  # North Dakota
    "AK": [(99500, 99999)],  # Alaska
    "DC": [(20000, 20599)],  # District of Columbia
    "VT": [(5000, 5999)],  # Vermont
    "WY": [(82000, 83199)],  # Wyoming
    "CT": [(6000, 6999)],  # Connecticut
}

# Validate US datasets consistency on module load (can be disabled via env var or -O flag)
# Use __debug__ to disable in optimized mode (python -O)
# Or set VALIDATE_DATASETS_ON_IMPORT=0 to disable
# NOTE: Must be placed AFTER US_STATE_ZIP_RANGES is defined
_VALIDATE_ON_IMPORT = (
    __debug__ and os.getenv("VALIDATE_DATASETS_ON_IMPORT", "1") == "1"
)

if _VALIDATE_ON_IMPORT:
    # Filter warnings to show only once per module to avoid spam on multiple imports
    warnings.filterwarnings("once", category=RuntimeWarning, module=__name__)
    
    _DATASETS_CONSISTENCY_VALID, _DATASETS_CONSISTENCY_ERRORS = _validate_us_datasets_consistency()
    if not _DATASETS_CONSISTENCY_VALID:
        # Limit error message size for very large datasets (show top 10 + count)
        # Errors are already sorted by _validate_us_datasets_consistency() for deterministic output
        error_display = _DATASETS_CONSISTENCY_ERRORS
        if len(_DATASETS_CONSISTENCY_ERRORS) > 10:
            error_display = _DATASETS_CONSISTENCY_ERRORS[:10]
            remaining = len(_DATASETS_CONSISTENCY_ERRORS) - 10
            error_display.append(f"... and {remaining} more error(s)")
        
        warnings.warn(
            f"US datasets consistency validation failed with {len(_DATASETS_CONSISTENCY_ERRORS)} error(s):\n"
            + "\n".join(f"  - {err}" for err in error_display),
            RuntimeWarning,
            stacklevel=2
        )