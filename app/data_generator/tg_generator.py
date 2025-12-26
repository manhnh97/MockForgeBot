"""
Togo (TG) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> postal code (Togo has NO standard personal postal code system - optional/nullable)
- Soft street validation (allows quartier + landmark format, house number/street not common)
- Deterministic via seed (same seed => same output)

NOTE: Togo is "West Africa – phone-first & address-light" market:
- Phone rules are country-specific (+2289, 8 digits after +228, mobile prefix 90-99, NO leading 0 after +228)
- Address format is not standardized (quartier + landmark, house number/street not common)
- Name is French/West African style with diacritics (é, è, ç, ï…), 2-80 chars, 1-4 words, compound surnames common
- Postal code does NOT exist for personal use (optional/nullable)
- National ID (CNI) exists but format is not standardized (optional, validate length-only / free-text, no hard regex)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Togo administrative hierarchy (Region -> Prefecture -> City/Town -> Neighborhood/Area -> Street/Landmark)
# Togo has NO standard personal postal code system - postal_code is optional/nullable
TG_ADMIN: Dict[str, Dict[str, Any]] = {
    "Maritime": {
        "cities": {
            "Lomé": {
                "neighborhoods": [
                    "Tokoin", "Nyékonakpoè", "Bè", "Agoè", "Adidogomé",
                    "Agoè-Nyivé", "Kodjoviakopé", "Aflao-Gakli", "Dékon", "Hédzranawoé",
                ],
            },
            "Aného": {
                "neighborhoods": ["City Center"],
            },
            "Tsévié": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Plateaux": {
        "cities": {
            "Atakpamé": {
                "neighborhoods": ["City Center"],
            },
            "Kpalimé": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Centrale": {
        "cities": {
            "Sokodé": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Kara": {
        "cities": {
            "Kara": {
                "neighborhoods": ["City Center"],
            },
        },
    },
    "Savanes": {
        "cities": {
            "Dapaong": {
                "neighborhoods": ["City Center"],
            },
        },
    },
}

# Togolese names dataset (French/West African style with diacritics: é, è, ç, ï…, 1-4 words, compound surnames common)
TG_NAMES = {
    "male": [
        "Koffi", "Kodjo", "Komlan", "Kossi", "Kouassi", "Kouamé", "Kouassi", "Koffi",
        "Amadou", "Moussa", "Ibrahima", "Ousmane", "Mamadou", "Cheick", "Abdoulaye", "Modibo",
        "Jean", "Pierre", "François", "Michel", "Philippe", "David", "Nicolas", "Thomas",
    ],
    "female": [
        "Afi", "Akossiwa", "Akoua", "Ama", "Amavi", "Awo", "Kafui", "Kokou",
        "Aissatou", "Fatou", "Mariam", "Aminata", "Khadija", "Awa", "Rokhaya", "Nana",
        "Marie", "Sophie", "Julie", "Camille", "Emma", "Léa", "Chloé", "Sarah",
    ],
    "last": [
        "Gnassingbé", "Olympio", "Grunitsky", "Eyadéma", "Kodjo", "Koffi", "Amégan", "Adoboli",
        "Traoré", "Coulibaly", "Diallo", "Sangaré", "Keita", "Konaté", "Touré", "Diarra",
        "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand",
    ],
}

# Togo mobile phone format: +228 + 9 + 7 digits = 8 digits total after +228
# Domestic: 9XXXXXXX (8 digits starting with 9)
# International: +2289XXXXXXX (8 digits after +228, NO leading 0 after +228)
# Mobile prefix: 90-99 (after +2289)
# Common mistake: +22809... (extra 0) - should be +2289...


def _generate_tg_phone(rng: random.Random) -> str:
    """Generate Togo phone number: +228 + 9 + 7 digits = 8 digits after +228"""
    # Format: +228 + 9 + 7 digits = 8 digits total after +228
    # Mobile prefix: 9 (after +228)
    # Generate 7 digits (total 8 digits after +2289)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2289{rest}"


def _generate_tg_name(rng: random.Random, gender: str) -> str:
    """Generate Togolese name - French/West African style with diacritics, 1-4 words, compound surnames common"""
    first = rng.choice(TG_NAMES["male"] if gender == "male" else TG_NAMES["female"])
    
    # 15% chance of single word name
    if rng.random() < 0.15:
        return first
    
    # 30% chance of first + last (2 words)
    if rng.random() < 0.45:
        last = rng.choice(TG_NAMES["last"])
        return f"{first} {last}"
    
    # 40% chance of first + middle + last (3 words)
    if rng.random() < 0.85:
        middle = rng.choice(TG_NAMES["male"] if gender == "male" else TG_NAMES["female"])
        last = rng.choice(TG_NAMES["last"])
        return f"{first} {middle} {last}"
    
    # 15% chance of first + middle1 + middle2 + last (4 words) - compound surnames
    middle1 = rng.choice(TG_NAMES["male"] if gender == "male" else TG_NAMES["female"])
    middle2 = rng.choice(TG_NAMES["last"])  # Compound surname
    last = rng.choice(TG_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_tg_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_tg_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for TG profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Togo standards:
    - Full Name: French/West African style with diacritics (é, è, ç, ï…), 2-80 characters (flexible: 1-4 words, compound surnames common)
    - Region: Must be in TG_ADMIN (Togo uses "Region" not "State")
    - City: Must belong to region
    - Postal Code: Optional/nullable (Togo has NO standard personal postal code system)
      Accept: "", "00000", "N/A", "NA", or any placeholder
    - Phone: +2289XXXXXXX (8 digits after +228, mobile prefix 90-99, NO leading 0 after +228)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Soft validation, allows quartier + landmark format (address is landmark-based, house number/street not common)
    - National ID (CNI): Optional field (format not standardized, validate length-only / free-text, no hard regex)
    
    NOTE: Togo is "West Africa – phone-first & address-light" market:
    - Phone: Common mistake is +22809... (extra 0) - should be +2289...
    - Address: Quartier + landmark format is common, house number/street not common, don't hard-validate content
    - Name: Flexible (2-80 chars, 1-4 words), support French diacritics (é, è, ç, ï…), compound surnames common
    - Postal Code: Does NOT exist (no standard personal postal code system) - must be optional/nullable
    - National ID (CNI): Exists but format is not standardized - optional for basic signup, may be required for KYC
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - French/West African style with diacritics, 2-80 characters
    # IMPORTANT: Flexible - can be 1-4 words, compound surnames common
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin with diacritics (À-ÖØ-öø-ÿ) + spaces + apostrophes + hyphens
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-4 words (flexible, no minimum word count)
    # No validation on word count - Togolese names are flexible
    
    # Rule 3: Region exists - Togo uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in TG_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    region_data = TG_ADMIN[region]
    if city not in region_data["cities"]:
        return False
    
    # Rule 5: Postal Code - Optional/nullable (Togo has NO standard personal postal code system)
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
    
    # Rule 6: Street - Soft validation (allows quartier + landmark format)
    # Togo addresses are landmark-based, house number/street not common
    # Format examples:
    # - "Quartier Tokoin, Near Hôtel Sarakawa, Lomé" (quartier + landmark + city)
    # - "Near Grand Marché, Lomé" (landmark + city)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin with diacritics, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{3,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +2289XXXXXXX (8 digits after +228)
    # CRITICAL: NO leading 0 after +228 (common mistake: +22809... should be +2289...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 00228 prefix if present (convert to +228)
    if phone.startswith("00228"):
        phone = "+228" + phone[5:]
    
    if not phone.startswith("+228"):
        return False
    
    # Extract digits after +228
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 8 digits total after +228
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # First digit after +228 must be 9 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +22809...)
    if phone_digits[0] != "9":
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
    # Togo CNI format: exists but not standardized (old/new versions)
    # Validate length-only / free-text, no hard regex
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # If provided, validate length-only (reasonable range: 5-20 characters)
        if len(national_id) < 5 or len(national_id) > 20:
            return False
    
    return True


def generate_tg_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(TG_ADMIN.keys()))
    region_data = TG_ADMIN[region]

    city_name = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city_name]

    neighborhood = rng.choice(city_data["neighborhoods"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_tg_dob(rng, 25, 65)
    full_name = _generate_tg_name(rng, gender)

    phone = _generate_tg_phone(rng)
    
    # Postal code: Optional/nullable (Togo has NO standard personal postal code system)
    # 80% chance of empty, 20% chance of placeholder
    if rng.random() < 0.8:
        postal_code = ""
    else:
        postal_code = rng.choice(["00000", "N/A"])

    # Generate street address (quartier + landmark format is common, house number/street not common)
    landmarks = ["Hôtel Sarakawa", "Grand Marché", "Marché de Lomé", "Hôpital", "École", "Gare"]
    landmark = rng.choice(landmarks)
    
    if rng.random() < 0.6:
        # 60% chance of quartier + landmark format
        street_address = f"Quartier {neighborhood}\nNear {landmark}\n{city_name}"
    else:
        # 40% chance of landmark only format
        street_address = f"Near {landmark}\n{city_name}"

    profile = {
        "country_iso_code": "TG",
        "country_name": get_country_name("TG"),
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

    if not _validate_tg_profile(profile):
        raise RuntimeError("TG profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility (empty - Togo has no postal codes)
TG_POSTCODE_RANGES = {}

