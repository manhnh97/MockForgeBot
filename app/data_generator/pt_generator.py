"""
Portugal (PT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/cities/streets)
- City/Street -> exact Código Postal (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Portugal administrative hierarchy (Distrito -> Cidade -> Streets with specific postal codes)
# Portugal postal codes: 4 digits + hyphen + 3 digits (1234-567)
PT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Lisboa": {
        "postcode_ranges": [(1000, 1999)],
        "cities": {
            "Lisboa": {
                "Avenida da Liberdade": 1250,
                "Rua Augusta": 1100,
                "Rua do Comércio": 1100,
                "Avenida Almirante Reis": 1150,
            },
        },
    },
    "Porto": {
        "postcode_ranges": [(4000, 4999)],
        "cities": {
            "Porto": {
                "Rua de Santa Catarina": 4000,
                "Avenida dos Aliados": 4000,
                "Rua das Flores": 4050,
            },
        },
    },
    "Setúbal": {
        "postcode_ranges": [(2900, 2999)],
        "cities": {
            "Setúbal": {
                "Avenida Luísa Todi": 2900,
                "Rua do Bocage": 2900,
            },
        },
    },
    "Braga": {
        "postcode_ranges": [(4700, 4799)],
        "cities": {
            "Braga": {
                "Avenida Central": 4700,
                "Rua do Souto": 4700,
            },
        },
    },
}

# Portuguese names dataset
PT_NAMES = {
    "male": [
        "João", "Pedro", "Miguel", "Francisco", "Rodrigo", "Diogo", "Tiago",
        "Gonçalo", "Rafael", "André", "Ricardo", "Bruno", "Daniel", "Carlos",
        "José", "António", "Manuel", "Paulo", "Luís", "Nuno",
    ],
    "female": [
        "Maria", "Ana", "Beatriz", "Inês", "Matilde", "Mariana", "Carolina",
        "Sofia", "Francisca", "Leonor", "Laura", "Margarida", "Rita", "Joana",
        "Catarina", "Isabel", "Teresa", "Filipa", "Cláudia", "Patrícia",
    ],
    "last": [
        "Silva", "Santos", "Ferreira", "Pereira", "Oliveira", "Costa", "Rodrigues",
        "Martins", "Jesus", "Sousa", "Fernandes", "Gonçalves", "Gomes", "Lopes",
        "Marques", "Alves", "Almeida", "Ribeiro", "Pinto", "Carvalho",
    ],
}

# Portugal mobile phone prefixes (after +351): typically 9 digits starting with 9
# Common mobile prefixes: 91, 92, 93, 96 (2-digit after +351)
PT_MOBILE_PREFIXES = ["91", "92", "93", "96"]  # Most common mobile prefixes
PT_MOBILE_PREFIX = "9"  # Legacy: single digit prefix


def _generate_pt_postcode(rng: random.Random, base: int) -> str:
    """Generate Portuguese postal code: 4 digits + hyphen + 3 digits"""
    suffix = rng.randint(0, 999)
    return f"{base:04d}-{suffix:03d}"


def _generate_pt_phone(rng: random.Random) -> str:
    """Generate Portugal phone number: +351 + 9 digits (mobile starts with 9)"""
    mobile_digit = PT_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+351{mobile_digit}{rest}"


def _generate_pt_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(PT_NAMES["male"] if gender == "male" else PT_NAMES["female"])
    last = rng.choice(PT_NAMES["last"])
    return f"{first} {last}"


def _generate_pt_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_pt_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for PT profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Portugal standards:
    - Full Name: Latin + Portuguese diacritics (ç, ã, õ, á, é, etc.), 2-50 chars
    - District: Must be in PT_ADMIN (Portugal uses "District" not "State")
    - City: Must belong to district
    - Postal Code: Format XXXX-XXX (4 digits + hyphen + 3 digits)
    - Phone: +351 + 9 digits, mobile typically starts with 91, 92, 93, 96
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Rua/Avenida + name + number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Portuguese diacritics, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + Portuguese diacritics + spaces
    # Portuguese special chars: À-ÖØ-öø-ÿ (includes ç, ã, õ, á, é, í, ó, ú, etc.)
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
    if gender == "male" and first not in PT_NAMES["male"]:
        return False
    if gender == "female" and first not in PT_NAMES["female"]:
        return False
    
    # Rule 3: District exists - Portugal uses "District" not "State"
    district = str(profile.get("state_or_region", "")).strip()
    if district not in PT_ADMIN:
        return False
    
    # Rule 4: City exists in district
    city = str(profile.get("city", "")).strip()
    if city not in PT_ADMIN[district]["cities"]:
        return False
    
    # Rule 5: Postal Code - Format XXXX-XXX (4 digits + hyphen + 3 digits)
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 8 or postcode[4] != "-":
        return False
    
    parts = postcode.split("-")
    if len(parts) != 2 or len(parts[0]) != 4 or len(parts[1]) != 3:
        return False
    if not parts[0].isdigit() or not parts[1].isdigit():
        return False
    
    postcode_base = int(parts[0])
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name (everything except last part which should be house number)
    street_name = " ".join(parts[:-1])
    
    city_data = PT_ADMIN[district]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postal code base must match street
    expected_base = city_data[street_name]
    if postcode_base != expected_base:
        return False
    
    # Rule 8: Phone - Must be +351 + 9 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+351"):
        return False
    
    # Extract digits after +351
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile typically starts with 91, 92, 93, 96 (2-digit prefix)
    # But also accept single digit 9 for backward compatibility
    if phone_digits[0] != PT_MOBILE_PREFIX:
        return False
    
    # Prefer validation with 2-digit prefix if available
    if len(phone_digits) >= 2:
        two_digit_prefix = phone_digits[:2]
        # Accept if it's a known mobile prefix (91, 92, 93, 96)
        # Or if it starts with 9 but not in known prefixes (legacy/other mobile)
        if two_digit_prefix not in PT_MOBILE_PREFIXES:
            # Still accept if first digit is 9 (other mobile prefixes)
            if phone_digits[0] != "9":
                return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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
    
    return True


def generate_pt_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    district = rng.choice(list(PT_ADMIN.keys()))
    district_data = PT_ADMIN[district]

    city = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode_base = city_data[street_name]
    postcode = _generate_pt_postcode(rng, postcode_base)

    gender = rng.choice(["male", "female"])
    full_name = _generate_pt_name(rng, gender)

    phone = _generate_pt_phone(rng)
    birthday = _generate_pt_dob(rng, 25, 65)

    street_number = rng.randint(1, 200)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "PT",
        "country_name": get_country_name("PT"),
        "full_name": full_name,
        "city": city,
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_pt_profile(profile):
        raise RuntimeError("PT profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
PT_POSTCODE_RANGES = {
    district: data["postcode_ranges"]
    for district, data in PT_ADMIN.items()
}

