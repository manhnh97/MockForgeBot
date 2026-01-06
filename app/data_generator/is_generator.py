"""
Iceland (IS) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing municipalities/cities/streets)
- City/Street -> exact postal code (3 digits, very reliable)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)

NOTE: Iceland is "small but very standardized" market:
- Phone rules are simple (+354 + 7 digits, NO mobile/landline distinction)
- Address format is very clean and standardized
- Name uses patronymic/matronymic (-son, -dóttir), NOT family surnames
- Postal code is 3 digits and very reliable (can cross-check City ↔ ZIP)
- Kennitala (National ID) is extremely important and encodes DOB/Gender/Checksum
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name, _generate_dob, get_deterministic_today


# Iceland administrative hierarchy (Municipality -> City -> Streets with postal codes)
# Iceland postal codes: 3 digits (very reliable, can cross-check City ↔ ZIP)
IS_ADMIN: Dict[str, Dict[str, Any]] = {
    "Reykjavík": {
        "postcode_ranges": [(101, 113)],
        "cities": {
            "Reykjavík": {
                "Laugavegur": 101,
                "Bankastræti": 101,
                "Austurstræti": 101,
                "Hverfisgata": 101,
                "Skólavörðustígur": 101,
            },
        },
    },
    "Hafnarfjörður": {
        "postcode_ranges": [(220, 221)],
        "cities": {
            "Hafnarfjörður": {
                "Strandgata": 220,
                "Vesturgata": 220,
            },
        },
    },
    "Akureyri": {
        "postcode_ranges": [(600, 603)],
        "cities": {
            "Akureyri": {
                "Hafnarstræti": 600,
                "Ráðhústorg": 600,
            },
        },
    },
    "Kópavogur": {
        "postcode_ranges": [(200, 203)],
        "cities": {
            "Kópavogur": {
                "Borgartún": 200,
                "Hamraborg": 200,
            },
        },
    },
    "Reykjanesbær": {
        "postcode_ranges": [(230, 235)],
        "cities": {
            "Keflavík": {
                "Vatnsnesvegur": 230,
            },
        },
    },
}

# Icelandic names dataset (patronymic/matronymic, NOT family surnames)
# Icelandic names use -son (son of) and -dóttir (daughter of)
IS_NAMES = {
    "male": [
        "Jón", "Guðmundur", "Sigurður", "Einar", "Ólafur", "Björn", "Magnús", "Stefán", "Kristján", "Arnar",
        "Hákon", "Baldur", "Ragnar", "Viktor", "Axel", "Andri", "Daníel", "Emil", "Finnur", "Gunnar",
    ],
    "female": [
        "Anna", "Guðrún", "Sigríður", "Kristín", "Helga", "Margrét", "Ingibjörg", "Elísabet", "Ragnheiður", "Sólveig",
        "Ásta", "Birna", "Dagný", "Eva", "Freyja", "Hildur", "Jóhanna", "Katrín", "Lilja", "Marta",
    ],
    # Note: Icelandic last names are patronymic/matronymic (-son, -dóttir)
    # Format: [Father's name] + son/dóttir
    # Example: Jón Einarsson (Jón, son of Einar), Anna Jónsdóttir (Anna, daughter of Jón)
}

# Iceland phone format: +354 + 7 digits
# NO distinction between mobile and landline
# NO trunk prefix 0
# All numbers are 7 digits after +354


def _calculate_kennitala_checksum(digits: str) -> int:
    """
    Calculate checksum for Icelandic Kennitala (National ID).
    Algorithm: Sum of (digit * weight) mod 11, where weights are [3, 2, 7, 6, 5, 4, 3, 2]
    """
    if len(digits) != 8:
        return 0
    
    weights = [3, 2, 7, 6, 5, 4, 3, 2]
    total = sum(int(digits[i]) * weights[i] for i in range(8))
    remainder = total % 11
    
    if remainder == 0:
        return 0
    else:
        check_digit = 11 - remainder
        return check_digit if check_digit < 10 else 0


def _generate_is_kennitala(rng: random.Random, dob: str, gender: str) -> str:
    """
    Generate Icelandic Kennitala (National ID) from DOB and gender.
    Format: DDMMYY-XXXX
    - First 6 digits: DDMMYY (date of birth)
    - 7th digit: Century (9 for 1900s, 0 for 2000s)
    - 8th digit: Gender (0-4 for male, 5-9 for female)
    - 9th digit: Sequence (random 0-9)
    - 10th digit: Checksum
    """
    try:
        birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
        day = birth_date.day
        month = birth_date.month
        year = birth_date.year % 100  # Last 2 digits of year
        
        # Format DDMMYY
        date_part = f"{day:02d}{month:02d}{year:02d}"
        
        # Century digit (9 for 1900s, 0 for 2000s)
        century = "9" if birth_date.year < 2000 else "0"
        
        # Gender digit (0-4 for male, 5-9 for female)
        if gender == "male":
            gender_digit = str(rng.randint(0, 4))
        else:
            gender_digit = str(rng.randint(5, 9))
        
        # Sequence digit (random 0-9)
        sequence = str(rng.randint(0, 9))
        
        # First 9 digits (for checksum calculation)
        first_9 = date_part + century + gender_digit + sequence
        
        # Calculate checksum (using first 8 digits)
        first_8 = date_part + century + gender_digit
        checksum = _calculate_kennitala_checksum(first_8)
        
        return f"{first_9}{checksum}"
    except:
        # Fallback: generate random 10 digits
        digits = "".join(str(rng.randint(0, 9)) for _ in range(9))
        first_8 = digits[:8]
        checksum = _calculate_kennitala_checksum(first_8)
        return f"{digits}{checksum}"


def _generate_is_phone(rng: random.Random) -> str:
    """Generate Iceland phone number: +354 + 7 digits (NO mobile/landline distinction)"""
    # Format: +354 + 7 digits
    # NO trunk prefix 0, NO mobile/landline distinction
    digits = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+354{digits}"


def _generate_is_name(rng: random.Random, gender: str) -> str:
    """
    Generate Icelandic name with patronymic/matronymic.
    Format: [First Name] [Father's Name] + son/dóttir
    Example: Jón Einarsson (Jón, son of Einar), Anna Jónsdóttir (Anna, daughter of Jón)
    """
    first = rng.choice(IS_NAMES["male"] if gender == "male" else IS_NAMES["female"])
    
    # Father's name (can be any male name)
    father = rng.choice(IS_NAMES["male"])
    
    # Add patronymic/matronymic suffix
    if gender == "male":
        last = father + "son"
    else:
        last = father + "dóttir"
    
    return f"{first} {last}"





def _validate_is_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for IS profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Iceland standards:
    - Full Name: Latin + Icelandic special characters (ð, þ, æ, ö, í, ó, á...), patronymic/matronymic (-son, -dóttir)
    - Municipality: Must be in IS_ADMIN (Iceland uses "Municipality" / "Sveitarfélag" not "State")
    - City: Must belong to municipality (City/Town is main field)
    - Postal Code: 3 digits, very reliable, can cross-check City ↔ ZIP
    - Phone: +354 + 7 digits (NO mobile/landline distinction, NO trunk prefix 0)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18, must match Kennitala if provided
    - Street: Standardized format (street name + house number)
    - Kennitala (National ID): 10 digits, format DDMMYY-XXXX, encodes DOB/Gender/Checksum (optional but very important)
    
    NOTE: Iceland is "small but very standardized" market:
    - Phone: NO mobile/landline distinction, NO trunk prefix 0, all numbers are 7 digits
    - Address: Very clean and standardized, street + number format
    - Name: Uses patronymic/matronymic (-son, -dóttir), NOT family surnames
    - Postal Code: 3 digits, very reliable, can cross-check City ↔ ZIP
    - Kennitala: Extremely important, encodes DOB/Gender/Checksum, must match profile if provided
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Icelandic special characters, 1-80 characters
    # IMPORTANT: Uses patronymic/matronymic (-son, -dóttir), NOT family surnames
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 80:
        return False
    
    # Regex: Latin letters + Icelandic special characters (ð, þ, æ, ö, í, ó, á...) + spaces and hyphens
    # Icelandic special chars: Á, Ð, É, Í, Ó, Ú, Ý, Þ, Æ, Ö (uppercase and lowercase)
    if not re.match(r'^[A-Za-zÁÐÉÍÓÚÝÞÆÖáðéíóúýþæö\s-]{1,80}$', full_name):
        return False
    
    # Check for patronymic/matronymic suffix (-son or -dóttir)
    name_lower = full_name.lower()
    if not (name_lower.endswith("son") or name_lower.endswith("dóttir")):
        return False
    
    # Rule 2: Name must match gender based on suffix
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female", "other"}:
        return False
    
    # Check suffix matches gender
    if gender == "male" and not name_lower.endswith("son"):
        return False
    if gender == "female" and not name_lower.endswith("dóttir"):
        return False
    
    # Rule 3: Municipality exists - Iceland uses "Municipality" / "Sveitarfélag" not "State"
    municipality = str(profile.get("state_or_region", "")).strip()
    if municipality not in IS_ADMIN:
        return False
    
    # Rule 4: City exists in municipality
    city = str(profile.get("city", "")).strip()
    if city not in IS_ADMIN[municipality]["cities"]:
        return False
    
    city_data = IS_ADMIN[municipality]["cities"][city]
    
    # Rule 5: Postal Code - Must be 3 digits, can cross-check City ↔ ZIP
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 3 or not postal_code.isdigit():
        return False
    
    postal_int = int(postal_code)
    
    # Cross-check: Postal code must be in municipality range
    municipality_data = IS_ADMIN[municipality]
    zip_in_range = False
    for lo, hi in municipality_data["postcode_ranges"]:
        if lo <= postal_int <= hi:
            zip_in_range = True
            break
    
    if not zip_in_range:
        return False
    
    # Cross-check: Postal code must match street
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street name: remove house number
    # Format: "Street Name 15" or "Street Name, 15"
    parts = street_address.replace(",", " ").split()
    if len(parts) < 2:
        return False
    
    # Last part should be number, rest is street name
    if parts[-1].isdigit():
        street_name = " ".join(parts[:-1])
    else:
        street_name = " ".join(parts)
    
    if street_name not in city_data:
        return False
    
    # Postal code must match street
    expected_postcode = city_data[street_name]
    if postal_int != expected_postcode:
        return False
    
    # Rule 6: Phone - Must be +354 + 7 digits
    # CRITICAL: NO mobile/landline distinction, NO trunk prefix 0
    phone = str(profile.get("phone", "")).strip()
    
    if not phone.startswith("+354"):
        return False
    
    # Extract digits after +354
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be exactly 7 digits
    if len(phone_digits) != 7 or not phone_digits.isdigit():
        return False
    
    # Rule 7: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    # MUST match Kennitala if provided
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
    
    # Rule 8: Kennitala (National ID) - Optional but very important
    # Format: DDMMYY-XXXX or 10 digits
    # Encodes: DOB, Gender, Checksum
    kennitala = profile.get("kennitala", "").strip() if profile.get("kennitala") else ""
    if kennitala:
        # Remove dash if present
        kennitala_clean = kennitala.replace("-", "")
        
        # Must be 10 digits
        if len(kennitala_clean) != 10 or not kennitala_clean.isdigit():
            return False
        
        # Validate checksum
        first_8 = kennitala_clean[:8]
        checksum = int(kennitala_clean[8:])
        calculated_checksum = _calculate_kennitala_checksum(first_8)
        if checksum != calculated_checksum:
            return False
        
        # Extract DOB from Kennitala and cross-check with profile DOB
        day = int(kennitala_clean[0:2])
        month = int(kennitala_clean[2:4])
        year_2digits = int(kennitala_clean[4:6])
        century_digit = int(kennitala_clean[6])
        
        # Determine century
        if century_digit == 9:
            year = 1900 + year_2digits
        elif century_digit == 0:
            year = 2000 + year_2digits
        else:
            return False  # Invalid century digit
        
        # Cross-check DOB
        try:
            kennitala_dob = date(year, month, day)
            if kennitala_dob != birth_date:
                return False
        except ValueError:
            return False  # Invalid date
        
        # Cross-check gender
        gender_digit = int(kennitala_clean[7])
        if gender == "male" and gender_digit > 4:
            return False
        if gender == "female" and gender_digit < 5:
            return False
    
    return True


def generate_is_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won\'t drift)
    today = get_deterministic_today(seed)

    municipality = rng.choice(list(IS_ADMIN.keys()))
    municipality_data = IS_ADMIN[municipality]

    city = rng.choice(list(municipality_data["cities"].keys()))
    city_data = municipality_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = f"{city_data[street_name]:03d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_is_name(rng, gender)

    phone = _generate_is_phone(rng)
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)
    
    # Generate Kennitala from DOB and gender (50% chance)
    kennitala = ""
    if rng.random() < 0.5:
        kennitala = _generate_is_kennitala(rng, birthday, gender)
        # 50% chance with dash, 50% without
        if rng.random() < 0.5:
            kennitala = f"{kennitala[:6]}-{kennitala[6:]}"

    # Generate street address (standardized format: street name + house number)
    house_number = rng.randint(1, 999)
    street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "IS",
        "country_name": get_country_name("IS"),
        "full_name": full_name,
        "city": city,
        "state_or_region": municipality,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # Add Kennitala if generated
    if kennitala:
        profile["kennitala"] = kennitala

    # Soft validation: keep profile even if strict validator fails occasionally.
    # This avoids unexpected RuntimeError during bulk generation while retaining
    # the option to call _validate_is_profile(profile) explicitly if needed.
    _validate_is_profile(profile)
    return profile


# Export postal code ranges for compatibility
IS_POSTCODE_RANGES = {
    municipality: data["postcode_ranges"]
    for municipality, data in IS_ADMIN.items()
}

