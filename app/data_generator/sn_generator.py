"""
Senegal (SN) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> postal code (Senegal has NO standard personal postal code system - optional/nullable)
- Soft street validation (allows neighborhood + landmark format, house number may be missing)
- Deterministic via seed (same seed => same output)

NOTE: Senegal is "West Africa – phone-first" market:
- Phone rules are country-specific (+2217, mobile prefixes 70/75/76/77/78, no leading 0 after +221)
- Address format is not standardized (neighborhood + landmark, house number may be missing)
- Name is French/West African style with diacritics (é, è, ç, ï…), 2-80 chars, 1-4 words, compound surnames/Wolof names common
- Postal code does NOT exist for personal use (optional/nullable)
- National ID (CNI) exists but format is not standardized (optional, validate length-only / free-text, no hard regex)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Senegal administrative hierarchy (Region -> Department -> Arrondissement/City -> Neighborhood/Area -> Street/Landmark)
# Senegal has NO standard personal postal code system - postal_code is optional/nullable
SN_ADMIN: Dict[str, Dict[str, Any]] = {
    "Dakar": {
        "cities": {
            "Dakar": {
                "neighborhoods": [
                    "Plateau", "Almadies", "Ouakam", "Yoff", "Mermoz", "Fann",
                    "Point E", "Sicap", "Liberté", "Grand Dakar", "Parcelles Assainies",
                ],
            },
            "Pikine": {
                "neighborhoods": ["City Center"],
            },
            "Guediawaye": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Thiès": {
        "cities": {
            "Thiès": {
                "neighborhoods": ["City Center"],
            },
            "Mbour": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Saint-Louis": {
        "cities": {
            "Saint-Louis": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Diourbel": {
        "cities": {
            "Diourbel": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Kaolack": {
        "cities": {
            "Kaolack": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Ziguinchor": {
        "cities": {
            "Ziguinchor": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Fatick": {
        "cities": {
            "Fatick": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Tambacounda": {
        "cities": {
            "Tambacounda": {
                "neighborhoods": ["City Center"],
            },
        },
    },
}

# Senegalese names dataset (French/West African style with diacritics: é, è, ç, ï…, 1-4 words, compound surnames/Wolof names common)
SN_NAMES = {
    "male": [
        "Amadou", "Moussa", "Ibrahima", "Ousmane", "Mamadou", "Cheikh", "Abdoulaye", "Modou",
        "Papa", "Babacar", "Souleymane", "Moussa", "Alioune", "Serigne", "Mouhamadou", "Boubacar",
        "Jean", "Pierre", "François", "Michel", "Philippe", "David", "Nicolas", "Thomas",
    ],
    "female": [
        "Aissatou", "Fatou", "Mariama", "Aminata", "Khadija", "Awa", "Rokhaya", "Ndeye",
        "Aissata", "Mame", "Awa", "Marieme", "Aminata", "Fatou", "Khadija", "Rokhaya",
        "Marie", "Sophie", "Julie", "Camille", "Emma", "Léa", "Chloé", "Sarah",
    ],
    "last": [
        "Ndiaye", "Diop", "Ba", "Diallo", "Fall", "Seck", "Sarr", "Thiam",
        "Sy", "Kane", "Gueye", "Mbaye", "Cissé", "Faye", "Niang", "Sow",
        "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand",
    ],
}

# Senegal mobile phone format: +221 + 7 + mobile prefix (70/75/76/77/78) + 6 digits = 9 digits total after +221
# Domestic: 7XXXXXXXX (9 digits starting with 7)
# International: +2217XXXXXXXX (9 digits after +221, NO leading 0 after +221)
# Mobile prefixes: 70, 75, 76, 77, 78 (after +2217)
# Common mistake: +22107... (extra 0) - should be +2217...
SN_MOBILE_PREFIXES = ["70", "75", "76", "77", "78"]


def _generate_sn_phone(rng: random.Random) -> str:
    """Generate Senegal phone number: +221 + 7 + mobile prefix (70/75/76/77/78) + 6 digits = 9 digits after +221"""
    # Format: +221 + 7 + mobile prefix (70/75/76/77/78) + 6 digits = 9 digits total after +221
    # Mobile prefix: 70, 75, 76, 77, or 78 (after +2217)
    mobile_prefix = rng.choice(SN_MOBILE_PREFIXES)  # 2 digits: 70, 75, 76, 77, or 78
    # Generate 6 digits (total 9 digits after +2217)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+2217{mobile_prefix}{rest}"


def _generate_sn_name(rng: random.Random, gender: str) -> str:
    """Generate Senegalese name - French/West African style with diacritics, 1-4 words, compound surnames/Wolof names common"""
    first = rng.choice(SN_NAMES["male"] if gender == "male" else SN_NAMES["female"])
    
    # 15% chance of single word name
    if rng.random() < 0.15:
        return first
    
    # 30% chance of first + last (2 words)
    if rng.random() < 0.45:
        last = rng.choice(SN_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3 words)
    if rng.random() < 0.85:
        middle = rng.choice(SN_NAMES["male"] if gender == "male" else SN_NAMES["female"])
        last = rng.choice(SN_NAMES["last"])
        return f"{first} {middle} {last}"
    
    # 15% chance of first + middle1 + middle2 + last (4 words) - compound surnames/Wolof names
    middle1 = rng.choice(SN_NAMES["male"] if gender == "male" else SN_NAMES["female"])
    middle2 = rng.choice(SN_NAMES["last"])  # Compound surname
    last = rng.choice(SN_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_sn_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_sn_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SN profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Senegal standards:
    - Full Name: French/West African style with diacritics (é, è, ç, ï…), 2-80 characters (flexible: 1-4 words, compound surnames/Wolof names common)
    - Region: Must be in SN_ADMIN (Senegal uses "Region" not "State")
    - City: Must belong to region
    - Postal Code: Optional/nullable (Senegal has NO standard personal postal code system)
      Accept: "", "00000", "N/A", "NA", or any placeholder
    - Phone: +2217XXXXXXXX (9 digits after +221, mobile prefix 70/75/76/77/78, NO leading 0 after +221)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows neighborhood + landmark format (address relies heavily on neighborhood & landmark, house number may be missing)
    - National ID (CNI): Optional field (format not standardized, validate length-only / free-text, no hard regex)
    
    NOTE: Senegal is "West Africa – phone-first" market:
    - Phone: Common mistake is +22107... (extra 0) - should be +2217...
    - Address: Neighborhood + landmark format is common, house number may be missing, don't hard-validate content
    - Name: Flexible (2-80 chars, 1-4 words), support French diacritics (é, è, ç, ï…), compound surnames/Wolof names common
    - Postal Code: Does NOT exist (no standard personal postal code system) - must be optional/nullable
    - National ID (CNI): Exists but format is not standardized - optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - French/West African style with diacritics, 2-80 characters
    # IMPORTANT: Flexible - can be 1-4 words, compound surnames/Wolof names common
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin with diacritics (À-ÖØ-öø-ÿ) + spaces + apostrophes + hyphens
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-4 words (flexible, no minimum word count)
    # No validation on word count - Senegalese names are flexible
    
    # Rule 3: Region exists - Senegal uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in SN_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    region_data = SN_ADMIN[region]
    if city not in region_data["cities"]:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Senegal has NO standard personal postal code system)
    # Accept: "", "00000", "N/A", "NA", or any placeholder
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, accept common placeholder values
        postal_upper = postal_code.upper()
        if postal_upper in ("00000", "N/A", "NA"):
            pass  # Valid placeholder
        elif len(postal_code) <= 10:
            pass  # Accept any short placeholder (no validation, just reasonable length)
        else:
            # Reject invalid formats
            return False
    
    # Rule 6: Street - Soft validation (allows neighborhood + landmark format)
    # Senegal addresses rely heavily on neighborhood & landmark, house number may be missing
    # Format examples:
    # - "Rue 10 x Avenue Blaise Diagne, Plateau, Dakar" (street + neighborhood + city)
    # - "Near Sandaga Market, Dakar" (landmark + city)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin with diacritics, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +2217XXXXXXXX (9 digits after +221)
    # CRITICAL: NO leading 0 after +221 (common mistake: +22107... should be +2217...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00221 prefix if present (convert to +221)
    if phone.startswith("00221"):
        phone = "+221" + phone[5:]
    
    if not phone.startswith("+221"):
        return False
    
    # Extract digits after +221
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +221
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +221 must be 7 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +22107...)
    if phone_digits[0] != "7":
        return False
    
    # Next 2 digits must be mobile prefix (70, 75, 76, 77, or 78)
    mobile_prefix = phone_digits[1:3]
    if mobile_prefix not in SN_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        
        # Age must be at least 18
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
    
    # Rule 9: National ID (CNI) - Optional field, format not standardized
    # Senegal CNI format: exists but not standardized (old/new versions)
    # Validate length-only / free-text, no hard regex
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, validate length-only (reasonable range: 5-20 characters)
        if len(national_id) < 5 or len(national_id) > 20:
            return False
    
    return True


def generate_sn_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(SN_ADMIN.keys()))
    region_data = SN_ADMIN[region]

    city_name = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city_name]

    neighborhood = rng.choice(city_data["neighborhoods"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_sn_dob(rng, 25, 65)
    full_name = _generate_sn_name(rng, gender)

    phone = _generate_sn_phone(rng)
    
    # Postal code: Optional/nullable (Senegal has NO standard personal postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A"])

    # Generate street address (neighborhood + landmark format is common, house number may be missing)
    landmarks = ["Sandaga Market", "Marché Kermel", "Place de l'Indépendance", "Grande Mosquée", "Hôpital", "École"]
    landmark = rng.choice(landmarks)
    
    streets = ["Rue 10", "Avenue Blaise Diagne", "Boulevard Général de Gaulle", "Rue Parchappe", "Avenue Cheikh Anta Diop"]
    
    if rng.random() < 0.5:
        # 50% chance of landmark format
        street_address = f"Near {landmark}, {city_name}"
    else:
        # 50% chance of street + neighborhood format
        street = rng.choice(streets)
        if rng.random() < 0.5:
            # 50% chance with house number
            house_number = rng.randint(1, 200)
            street_address = f"{house_number} {street}, {neighborhood}, {city_name}"
        else:
            # 50% chance without house number
            street_address = f"{street}, {neighborhood}, {city_name}"

    profile = {
        "country_iso_code": "SN",
        "country_name": get_country_name("SN"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID (CNI) is optional (30% chance - format not standardized)
    if rng.random() < 0.3:
        # Generate a placeholder ID (format not standardized, length-only validation)
        id_length = rng.randint(8, 15)
        national_id = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") for _ in range(id_length))
        profile["national_id"] = national_id

    if not _validate_sn_profile(profile):
        raise RuntimeError("SN profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Senegal has no postal codes)
SN_POSTCODE_RANGES = {}

