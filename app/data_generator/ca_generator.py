"""
Canada (CA) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Canada administrative hierarchy (Province -> City -> Streets with specific postal codes)
# Canada postal codes: A1A 1A1 format (letter-digit-letter space digit-letter-digit)
CA_ADMIN: Dict[str, Dict[str, Any]] = {
    "Ontario": {
        "postcode_prefixes": ["K", "L", "M", "N", "P"],
        "cities": {
            "Toronto": {
                "Yonge Street": "M5B 1B1",
                "Bay Street": "M5J 2C2",
                "Queen Street West": "M5H 3D3",
                "King Street West": "M5V 4E4",
                "Bloor Street West": "M5S 5F5",
                "College Street": "M5T 6G6",
            },
            "Ottawa": {
                "Wellington Street": "K1A 1A1",
                "Rideau Street": "K1N 2B2",
                "Bank Street": "K1P 3C3",
                "Elgin Street": "K1P 4D4",
            },
            "Mississauga": {
                "Hurontario Street": "L5A 1A1",
                "Dundas Street West": "L5B 2B2",
                "Burnhamthorpe Road": "L5C 3C3",
            },
        },
    },
    "Quebec": {
        "postcode_prefixes": ["G", "H", "J"],
        "cities": {
            "Montreal": {
                "Sainte-Catherine Street": "H3B 1B1",
                "Rue Sherbrooke": "H3A 2A2",
                "Boulevard René-Lévesque": "H3B 3B3",
                "Rue Saint-Denis": "H2X 4X4",
            },
            "Quebec City": {
                "Rue Saint-Jean": "G1R 1R1",
                "Boulevard René-Lévesque": "G1R 2R2",
                "Rue de la Couronne": "G1K 3K3",
            },
        },
    },
    "British Columbia": {
        "postcode_prefixes": ["V"],
        "cities": {
            "Vancouver": {
                "Robson Street": "V6B 1B1",
                "Granville Street": "V6C 2C2",
                "Main Street": "V6A 3A3",
                "Commercial Drive": "V5N 4N4",
            },
            "Victoria": {
                "Government Street": "V8W 1W1",
                "Douglas Street": "V8W 2W2",
                "Fort Street": "V8W 3W3",
            },
        },
    },
    "Alberta": {
        "postcode_prefixes": ["T"],
        "cities": {
            "Calgary": {
                "8th Avenue SW": "T2P 1P1",
                "17th Avenue SW": "T2T 2T2",
                "Macleod Trail": "T2G 3G3",
            },
            "Edmonton": {
                "Jasper Avenue": "T5J 1J1",
                "Whyte Avenue": "T6E 2E2",
                "109 Street": "T5J 3J3",
            },
        },
    },
}

# Canadian names dataset
CA_NAMES = {
    "male": [
        "James", "David", "John", "Michael", "Robert", "Daniel", "Christopher",
        "Matthew", "Thomas", "Andrew", "William", "Richard", "Joseph", "Mark",
        "Paul", "Steven", "Kevin", "Brian", "Ryan", "Jason",
    ],
    "female": [
        "Sarah", "Emma", "Emily", "Jessica", "Ashley", "Jennifer", "Amanda",
        "Nicole", "Michelle", "Laura", "Lisa", "Amy", "Melissa", "Stephanie",
        "Rebecca", "Rachel", "Olivia", "Sophia", "Isabella", "Hannah",
    ],
    "last": [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
        "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas",
        "Moore", "Jackson", "Martin", "Lee", "Thompson", "White",
    ],
}

# Canada mobile phone prefixes (after +1): area codes vary by province
CA_AREA_CODES = {
    "Ontario": ["416", "647", "437", "519", "226", "613", "343", "705", "249", "807"],
    "Quebec": ["514", "438", "450", "579", "418", "581", "819", "873", "367"],
    "British Columbia": ["604", "236", "778", "250", "672"],
    "Alberta": ["403", "587", "780", "825"],
}

# Determinism anchor date for seeded runs
CA_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_ca_postal_code(rng: random.Random, prefix: str) -> str:
    """
    Generate Canadian postal code: A1A 1A1 format
    prefix is already the 3-character FSA (e.g., "M5B")
    We just need to add the LDU part: digit, letter, digit
    """
    # prefix is already 3 characters (FSA: letter, digit, letter, e.g., "M5B")
    # Add LDU: digit, letter, digit
    ldu_digit1 = str(rng.randint(0, 9))
    ldu_letter = rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ")
    ldu_digit2 = str(rng.randint(0, 9))
    return f"{prefix} {ldu_digit1}{ldu_letter}{ldu_digit2}"


def _generate_ca_phone(rng: random.Random, province: str) -> str:
    """Generate Canada phone number with area code matching province"""
    area_codes = CA_AREA_CODES.get(province, ["416"])
    area_code = rng.choice(area_codes)
    exchange = rng.randint(200, 999)
    number = rng.randint(1000, 9999)
    return f"+1{area_code}{exchange}{number}"


def _generate_ca_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(CA_NAMES["male"] if gender == "male" else CA_NAMES["female"])
    last = rng.choice(CA_NAMES["last"])
    return f"{first} {last}"


def _generate_ca_dob(rng: random.Random, today: date, min_age: int = 25, max_age: int = 65) -> str:
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ca_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for CA profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Canada standards:
    - Full Name: Latin + French diacritics (à, è, é, ù, etc.) + spaces, 2-50 chars
    - Province: Must be in CA_ADMIN (Canada uses "Province" not "State")
    - City: Must belong to province, may contain French diacritics (e.g., Montréal, Québec)
    - Postal Code: Format A1A 1A1 (letter-digit-letter space digit-letter-digit), exact match to street
    - Phone: +1 + 10 digits (NANP), area code must match province (may be mobile or landline)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: House number + street name format (strict: must start with number 1-9999), supports French diacritics
    """
    import re
    from datetime import datetime, date as _date
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin + French diacritics + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + French diacritics + spaces
    # French special chars: À-ÖØ-öø-ÿ (includes à, è, é, ù, ç, etc.)
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in CA_NAMES["male"]:
        return False
    if gender == "female" and first not in CA_NAMES["female"]:
        return False
    
    # Rule 3: Province exists - Canada uses "Province" not "State"
    # Valid values: Ontario, Quebec, British Columbia, Alberta, etc.
    province = str(profile.get("state_or_region", "")).strip()
    if province not in CA_ADMIN:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in CA_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Street exact match - strict: must have leading house number
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    sa_parts = street_address.split()
    if len(sa_parts) < 2 or not sa_parts[0].isdigit():
        return False
    
    house = int(sa_parts[0])
    if not (1 <= house <= 9999):
        return False
    
    street_name = " ".join(sa_parts[1:])
    
    city_data = CA_ADMIN[province]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code - Format A1A 1A1 (letter-digit-letter space digit-letter-digit)
    postal_code = str(profile.get("postal_code", "")).strip().upper()
    
    # Check format: A1A 1A1 (7 characters with space at position 3)
    if len(postal_code) != 7 or postal_code[3] != " ":
        return False
    
    parts = postal_code.split()
    if len(parts) != 2 or len(parts[0]) != 3 or len(parts[1]) != 3:
        return False
    
    # FSA (Forward Sortation Area): letter-digit-letter
    fsa = parts[0]
    if not (fsa[0].isalpha() and fsa[1].isdigit() and fsa[2].isalpha()):
        return False
    
    # LDU (Local Delivery Unit): digit-letter-digit
    ldu = parts[1]
    if not (ldu[0].isdigit() and ldu[1].isalpha() and ldu[2].isdigit()):
        return False
    
    # Rule 7: Postal code must exactly match street mapping
    expected = city_data[street_name].upper()
    if postal_code != expected:
        return False
    
    # Rule 7b (Optional): Enforce province prefix check
    if postal_code[0] not in CA_ADMIN[province]["postcode_prefixes"]:
        return False
    
    # Rule 8: Phone - Must be +1 + 10 digits (NANP)
    # Canada phone: +1 + area code (3 digits) + exchange (3 digits) + number (4 digits) = 10 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+1"):
        return False
    
    # Extract digits after +1
    phone_digits = phone[2:].replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    
    # Must be 10 digits total (NANP format)
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Area code (first 3 digits) must match province
    area_code = phone_digits[:3]
    if province in CA_AREA_CODES and area_code not in CA_AREA_CODES[province]:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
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
    
    return True


def generate_ca_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
    
    if today is None:
        today = CA_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    province = rng.choice(list(CA_ADMIN.keys()))
    province_data = CA_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = city_data[street_name]  # already full "A1A 1A1"

    gender = rng.choice(["male", "female"])
    full_name = _generate_ca_name(rng, gender)

    phone = _generate_ca_phone(rng, province)
    birthday = _generate_ca_dob(rng, today, 25, 65)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "CA",
        "country_name": get_country_name("CA"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    if not _validate_ca_profile(profile, today=today):
        raise RuntimeError("CA profile generation failed validation unexpectedly.")

    return profile


# Export postal code prefixes for compatibility
CA_POSTCODE_PREFIXES = {
    province: data["postcode_prefixes"]
    for province, data in CA_ADMIN.items()
}

