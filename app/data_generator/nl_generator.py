import random
from typing import Dict, Any, Optional
from datetime import date
from .base import get_country_name

# SAFE synthetic admin map (Dutch-shaped, but not real places/streets)
NL_ADMIN: Dict[str, Dict[str, Any]] = {
    "Noord-Holland": {
        "cities": {
            "Teststad NH": {
                "Teststraat": "1234",
                "Voorbeeldlaan": "1234",
            }
        }
    },
    "Zuid-Holland": {
        "cities": {
            "Teststad ZH": {
                "Proefweg": "2345",
                "Dummyplein": "2345",
            }
        }
    },
    "Utrecht": {
        "cities": {
            "Teststad UT": {
                "Modelstraat": "3456",
                "Validatiepad": "3456",
            }
        }
    },
    "Noord-Brabant": {
        "cities": {
            "Teststad NB": {
                "Controlelaan": "5678",
                "Simulatieweg": "5678",
            }
        }
    },
}

NL_NAMES = {
    "male": ["Daan", "Lucas", "Sem", "Finn", "Levi"],
    "female": ["Emma", "Sophie", "Julia", "Mila", "Tess"],
    "last": ["Jansen", "de Vries", "Bakker", "Smit", "Dekker"],
}

NL_MOBILE_PREFIX = "6"

def _generate_nl_postcode(rng: random.Random, base: str) -> str:
    letters = rng.choice(["AA", "AB", "AC", "AD", "AE", "AG", "AH", "AJ", "AK", "AL"])
    return f"{base} {letters}"

def _generate_nl_phone(rng: random.Random) -> str:
    # Deterministic-looking dummy pattern: +31 6 + 8 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+31{NL_MOBILE_PREFIX}{rest}"

def _generate_nl_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(NL_NAMES["male"] if gender == "male" else NL_NAMES["female"])
    last = rng.choice(NL_NAMES["last"])
    return f"{first} {last}"

def _generate_nl_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    return f"{birth_year}-{rng.randint(1,12):02d}-{rng.randint(1,28):02d}"

def _extract_street_name_and_number(street_address: str) -> tuple[str, str]:
    # Enforce "StreetName <number>" exactly for stability
    parts = street_address.strip().split()
    if len(parts) < 2:
        return ("", "")
    number = parts[-1]
    street = " ".join(parts[:-1])
    return (street, number)

def _validate_nl_profile(profile: Dict[str, Any], admin: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for NL profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Netherlands standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - Province: Must be in admin (Netherlands uses "Province" not "State")
    - City: Must belong to province
    - Postal Code: Format 1234 AB (4 digits + space + 2 letters)
    - Phone: +31 + 9 digits, mobile starts with 6
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format
    
    NOTE: This generator creates synthetic data (Teststad, Teststraat, 1234 AB).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Names containing QA, DUMMY
    - Cities containing Test, Fake, Dummy
    - Streets containing Test, Voorbeeld, Proef
    - Postal codes starting with 1234, 0000, etc.
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Only Latin letters and spaces
    if not re.match(r'^[A-Za-z\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    # Expect "First Last" format
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in NL_NAMES["male"]:
        return False
    if gender == "female" and first not in NL_NAMES["female"]:
        return False
    
    # Rule 3: Province exists - Netherlands uses "Province" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in admin:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in admin[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - Format 1234 AB (4 digits + space + 2 letters)
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 7 or postcode[4] != " ":
        return False
    
    parts = postcode.split()
    if len(parts) != 2 or len(parts[0]) != 4 or len(parts[1]) != 2:
        return False
    if not parts[0].isdigit() or not parts[1].isalpha():
        return False
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    street_name, number = _extract_street_name_and_number(street_address)
    if not street_name or not number.isdigit():
        return False
    
    city_data = admin[province]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: Postal code base must match street
    expected_base = city_data[street_name]
    if not postcode.startswith(expected_base):
        return False
    
    # Rule 8: Phone - Must be +31 + 9 digits (mobile starts with 6)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+31"):
        return False
    
    # Extract digits after +31
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 6
    if phone_digits[0] != NL_MOBILE_PREFIX:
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

def generate_nl_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    rng = random.Random(seed)
    admin = NL_ADMIN

    province = rng.choice(list(admin.keys()))
    province_data = admin[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode_base = city_data[street_name]
    postcode = _generate_nl_postcode(rng, postcode_base)

    gender = rng.choice(["male", "female"])
    full_name = _generate_nl_name(rng, gender)

    phone = _generate_nl_phone(rng)
    birthday = _generate_nl_dob(rng)

    street_number = rng.randint(1, 200)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "NL",
        "country_name": get_country_name("NL"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_nl_profile(profile, admin):
        raise RuntimeError("NL profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
# Extract unique postcode bases (4-digit prefixes) per province
NL_POSTCODE_RANGES = {}
for province, province_data in NL_ADMIN.items():
    # Collect all unique postcode bases (4-digit strings) from all cities in this province
    postcode_bases = set()
    for city_data in province_data["cities"].values():
        postcode_bases.update(city_data.values())
    
    # Convert to ranges: each base becomes a range (base, base)
    # Since Dutch postcodes are 4 digits + 2 letters, we use the numeric part
    ranges = [(int(base), int(base)) for base in postcode_bases if base.isdigit()]
    NL_POSTCODE_RANGES[province] = ranges if ranges else [(1000, 9999)]  # fallback range
