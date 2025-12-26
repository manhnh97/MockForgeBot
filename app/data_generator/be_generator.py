"""
Belgium (BE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/provinces/cities/streets)
- City/Street -> postal code (4 digits, very reliable, can cross-check City ↔ ZIP)
- Street + house number usually required, apartment: bus/boîte/apt
- Deterministic via seed (same seed => same output)

NOTE: Belgium is "EU-standard & data-clean" market:
- Phone rules are country-specific (+324, 8 digits after +324, mobile prefixes 047/048/049, NO leading 0 after +32)
- Address format is quite standardized (street + house number usually required, apartment: bus/boîte/apt)
- Name is flexible (Dutch/French/German with diacritics: é, è, ë, ç, ï…, 2-80 chars, 1-3 words, can have middle name)
- Postal code is very reliable (4 digits, can cross-check City ↔ ZIP)
- National ID (NISS) exists and is strong but should not hard-block signup (11 digits, format YY.MM.DD-XXX.CC with dots/dashes or 11 digits, DOB must match NISS)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Belgium administrative hierarchy (Region -> Province -> City/Municipality -> Street + House number)
# Belgium postcodes: 4 digits, very reliable, can cross-check City ↔ ZIP
BE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Flanders": {
        "provinces": {
            "Antwerp": {
                "postcode_ranges": [(2000, 2999)],
                "cities": {
                    "Antwerp": {
                        "Meir": 2000,
                        "Groenplaats": 2000,
                        "Keyserlei": 2018,
                        "De Keyserlei": 2018,
                    },
                    "Mechelen": {
                        "Grote Markt": 2800,
                        "Ijzerenleen": 2800,
                    },
                },
            },
            "East Flanders": {
                "postcode_ranges": [(9000, 9999)],
                "cities": {
                    "Ghent": {
                        "Korenmarkt": 9000,
                        "Veldstraat": 9000,
                        "Graslei": 9000,
                    },
                    "Aalst": {
                        "Grote Markt": 9300,
                    },
                },
            },
            "West Flanders": {
                "postcode_ranges": [(8000, 8999)],
                "cities": {
                    "Bruges": {
                        "Markt": 8000,
                        "Steenstraat": 8000,
                    },
                    "Ostend": {
                        "Wapenplein": 8400,
                    },
                },
            },
            "Flemish Brabant": {
                "postcode_ranges": [(3000, 3999)],
                "cities": {
                    "Leuven": {
                        "Bondgenotenlaan": 3000,
                        "Grote Markt": 3000,
                    },
                },
            },
            "Limburg": {
                "postcode_ranges": [(3500, 3999)],
                "cities": {
                    "Hasselt": {
                        "Grote Markt": 3500,
                    },
                },
            },
        },
    },
    "Wallonia": {
        "provinces": {
            "Walloon Brabant": {
                "postcode_ranges": [(1300, 1499)],
                "cities": {
                    "Wavre": {
                        "Grand Place": 1300,
                    },
                },
            },
            "Liège": {
                "postcode_ranges": [(4000, 4999)],
                "cities": {
                    "Liège": {
                        "Place Saint-Lambert": 4000,
                        "Rue de la Cathédrale": 4000,
                    },
                },
            },
            "Hainaut": {
                "postcode_ranges": [(6000, 7999)],
                "cities": {
                    "Charleroi": {
                        "Boulevard Tirou": 6000,
                    },
                    "Mons": {
                        "Grand Place": 7000,
                    },
                },
            },
            "Namur": {
                "postcode_ranges": [(5000, 5999)],
                "cities": {
                    "Namur": {
                        "Rue de Fer": 5000,
                    },
                },
            },
            "Luxembourg": {
                "postcode_ranges": [(6600, 6999)],
                "cities": {
                    "Arlon": {
                        "Rue des Faubourgs": 6700,
                    },
                },
            },
        },
    },
    "Brussels-Capital Region": {
        "provinces": {
            "Brussels": {
                "postcode_ranges": [(1000, 1299)],
                "cities": {
                    "Brussels": {
                        "Rue de la Loi": 1000,
                        "Avenue Louise": 1050,
                        "Rue Neuve": 1000,
                        "Grand Place": 1000,
                    },
                },
            },
        },
    },
}

# Belgian names dataset (Dutch/French/German with diacritics: é, è, ë, ç, ï…, flexible: 1-3 words, can have middle name)
BE_NAMES = {
    "male": [
        "Jan", "Pieter", "Thomas", "Lucas", "Noah", "Liam", "Arthur", "Louis",
        "Jean", "Pierre", "François", "Michel", "Philippe", "David", "Nicolas",
        "Hans", "Peter", "Thomas", "Michael", "Andreas", "Stefan", "Johan",
    ],
    "female": [
        "Emma", "Sophie", "Olivia", "Marie", "Elise", "Lotte", "Ella", "Anna",
        "Marie", "Sophie", "Julie", "Camille", "Emma", "Léa", "Chloé",
        "Maria", "Anna", "Sophie", "Emma", "Laura", "Lisa", "Sarah",
    ],
    "last": [
        "Janssens", "Peeters", "Maes", "Jacobs", "Mertens", "Willems", "Claes",
        "Dubois", "Martin", "Bernard", "Thomas", "Petit", "Robert", "Richard",
        "Schmidt", "Müller", "Schneider", "Fischer", "Weber", "Meyer", "Wagner",
    ],
}

# Belgium mobile phone format: +32 + 4 + mobile prefix (047/048/049) + 5 digits = 8 digits total after +324
# Domestic: 04XXXXXXXX (9 digits starting with 04)
# International: +324XXXXXXXX (8 digits after +324, NO leading 0 after +32)
# Mobile prefixes: 047, 048, 049 (after +324)
# Common mistake: +3204... (extra 0) - should be +324...
BE_MOBILE_PREFIXES = ["047", "048", "049"]


def _calculate_niss_checksum(digits: str) -> int:
    """
    Calculate checksum for Belgian NISS (National Register Number).
    Algorithm: Sum of (digit * weight) mod 97, where weights are [2, 3, 4, 5, 6, 7, 8, 9, 10]
    """
    if len(digits) != 9:
        return 0
    
    weights = [2, 3, 4, 5, 6, 7, 8, 9, 10]
    total = sum(int(digits[i]) * weights[i] for i in range(9))
    remainder = total % 97
    
    if remainder == 0:
        return 97
    else:
        return 97 - remainder


def _generate_be_niss(rng: random.Random, dob: str, gender: str) -> str:
    """
    Generate Belgian NISS (National Register Number).
    Format: YY.MM.DD-XXX.CC (with dots/dashes) or 11 digits
    Encode: DOB (YYMMDD) + sequence (XXX) + checksum (CC)
    Gender is encoded in sequence (odd = male, even = female)
    """
    # Parse DOB
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    yy = str(birth_date.year)[-2:]  # Last 2 digits of year
    mm = f"{birth_date.month:02d}"
    dd = f"{birth_date.day:02d}"
    
    # Generate sequence (XXX): 3 digits, gender encoded (odd = male, even = female)
    if gender == "male":
        # Odd number: 001, 003, 005, ..., 999
        sequence = rng.choice([i for i in range(1, 1000) if i % 2 == 1])
    else:
        # Even number: 002, 004, 006, ..., 998
        sequence = rng.choice([i for i in range(2, 1000) if i % 2 == 0])
    
    sequence_str = f"{sequence:03d}"
    
    # Calculate checksum
    digits_for_checksum = yy + mm + dd + sequence_str
    checksum = _calculate_niss_checksum(digits_for_checksum)
    checksum_str = f"{checksum:02d}"
    
    # Format: YY.MM.DD-XXX.CC (with dots/dashes) or 11 digits
    if rng.random() < 0.5:
        # Format with dots/dashes
        return f"{yy}.{mm}.{dd}-{sequence_str}.{checksum_str}"
    else:
        # Format as 11 digits
        return f"{yy}{mm}{dd}{sequence_str}{checksum_str}"


def _generate_be_phone(rng: random.Random) -> str:
    """Generate Belgium phone number: +32 + 4 + mobile prefix (047/048/049) + 5 digits = 8 digits after +324"""
    # Format: +32 + 4 + mobile prefix (047/048/049) + 5 digits = 8 digits total after +324
    # Mobile prefix: 047, 048, or 049 (after +324)
    mobile_prefix = rng.choice(BE_MOBILE_PREFIXES)  # 3 digits: 047, 048, or 049
    # Generate 5 digits (total 8 digits after +324)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(5))
    return f"+324{mobile_prefix}{rest}"


def _generate_be_name(rng: random.Random, gender: str) -> str:
    """Generate Belgian name - Dutch/French/German with diacritics, flexible: 1-3 words, can have middle name"""
    first = rng.choice(BE_NAMES["male"] if gender == "male" else BE_NAMES["female"])
    last = rng.choice(BE_NAMES["last"])
    
    # 20% chance of first + last (2 words)
    if rng.random() < 0.2:
        return f"{first} {last}"
    
    # 50% chance of first + middle + last (3 words)
    if rng.random() < 0.7:
        middle = rng.choice(BE_NAMES["male"] if gender == "male" else BE_NAMES["female"])
        return f"{first} {middle} {last}"
    
    # 30% chance of first + last (2 words) - simple case
    return f"{first} {last}"


def _generate_be_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_be_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for BE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Belgium standards:
    - Full Name: Dutch/French/German with diacritics (é, è, ë, ç, ï…), 2-80 characters (flexible: 1-3 words, can have middle name)
    - Region/Province: Must be in BE_ADMIN (Belgium uses "Region" or "Province" not "State")
    - City: Must belong to province
    - Postal Code: 4 digits, very reliable, can cross-check City ↔ ZIP
    - Phone: +324XXXXXXXX (8 digits after +324, mobile prefix 047/048/049, NO leading 0 after +32)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18, DOB very accurate (linked to NISS)
    - Street: Street + house number usually required, apartment: bus/boîte/apt, address quite standardized
    - National ID (NISS): Optional field (11 digits, format YY.MM.DD-XXX.CC with dots/dashes or 11 digits, DOB must match NISS)
    
    NOTE: Belgium is "EU-standard & data-clean" market:
    - Phone: Common mistake is +3204... (extra 0) - should be +324...
    - Address: Quite standardized (street + house number usually required), don't hard-validate apartment format
    - Name: Flexible (2-80 chars, 1-3 words), support diacritics (é, è, ë, ç, ï…)
    - Postal Code: Very reliable (4 digits), can cross-check City ↔ ZIP
    - National ID (NISS): Strong but should not hard-block signup (11 digits, DOB must match NISS)
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Dutch/French/German with diacritics, 2-80 characters
    # IMPORTANT: Flexible - can be 1-3 words, can have middle name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin with diacritics (À-ÖØ-öø-ÿ) + spaces + apostrophes + hyphens
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name can be 1-3 words (flexible, no minimum word count)
    # No validation on word count - Belgian names are flexible
    
    # Rule 3: Region/Province exists - Belgium uses "Region" or "Province" not "State"
    region_or_province = str(profile.get("state_or_region", "")).strip()
    province_found = False
    for region_data in BE_ADMIN.values():
        if region_or_province in region_data["provinces"]:
            province_found = True
            break
    if not province_found:
        return False
    
    # Rule 4: City exists in province
    city = str(profile.get("city", "")).strip()
    city_found = False
    for region_data in BE_ADMIN.values():
        for province_name, province_data in region_data["provinces"].items():
            if region_or_province == province_name:
                if city in province_data["cities"]:
                    city_found = True
                    break
        if city_found:
            break
    if not city_found:
        return False
    
    # Rule 5: Postal Code - 4 digits, very reliable, can cross-check City ↔ ZIP
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code or len(postal_code) != 4 or not postal_code.isdigit():
        return False
    
    postal_code_int = int(postal_code)
    
    # Cross-check: postal code must be in range for the province
    postal_code_valid = False
    for region_data in BE_ADMIN.values():
        for province_name, province_data in region_data["provinces"].items():
            if region_or_province == province_name:
                for postcode_range in province_data["postcode_ranges"]:
                    if postcode_range[0] <= postal_code_int <= postcode_range[1]:
                        postal_code_valid = True
                        break
                if postal_code_valid:
                    break
        if postal_code_valid:
            break
    
    if not postal_code_valid:
        return False
    
    # Rule 6: Street - Street + house number usually required, apartment: bus/boîte/apt
    # Belgium addresses are quite standardized
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False
    
    # Basic format check: must contain some letters and be reasonable length
    # Allow Latin with diacritics, numbers, spaces, commas, periods, etc.
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{5,200}$', street_address):
        return False
    
    # Rule 7: Phone - Must be +324XXXXXXXX (9 digits after +32, 8 digits after +324)
    # CRITICAL: NO leading 0 after +32 (common mistake: +3204... should be +324...)
    phone = str(profile.get("phone", "")).strip()
    
    # Normalize: Remove 0032 prefix if present (convert to +32)
    if phone.startswith("0032"):
        phone = "+32" + phone[4:]
    
    if not phone.startswith("+32"):
        return False
    
    # Extract digits after +32
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total after +32 (4 + 8 digits = 9 digits after +32)
    # Format: +324XXXXXXXX means +32 + 4 + 8 digits = 9 digits after +32
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First digit after +32 must be 4 (mobile indicator)
    # CRITICAL: Must NOT start with 0 (common mistake: +3204...)
    if phone_digits[0] != "4":
        return False
    
    # Next 3 digits must be mobile prefix (047, 048, or 049)
    mobile_prefix = phone_digits[1:4]
    if mobile_prefix not in BE_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age ≥18
    # DOB is very accurate (linked to NISS)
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
    
    # Rule 9: National ID (NISS) - Optional field, DOB must match NISS
    # Format: YY.MM.DD-XXX.CC (with dots/dashes) or 11 digits
    # Encode: DOB (YYMMDD) + sequence (XXX) + checksum (CC)
    national_id = profile.get("national_id", "").strip() if profile.get("national_id") else ""
    if national_id:
        # Remove dots and dashes for validation
        niss_clean = national_id.replace(".", "").replace("-", "")
        
        # Must be 11 digits
        if not niss_clean.isdigit() or len(niss_clean) != 11:
            return False
        
        # Extract DOB from NISS (first 6 digits: YYMMDD)
        niss_yy = niss_clean[0:2]
        niss_mm = niss_clean[2:4]
        niss_dd = niss_clean[4:6]
        
        # Extract DOB from profile
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        profile_yy = str(birth_date.year)[-2:]
        profile_mm = f"{birth_date.month:02d}"
        profile_dd = f"{birth_date.day:02d}"
        
        # DOB in NISS must match DOB in profile
        if niss_yy != profile_yy or niss_mm != profile_mm or niss_dd != profile_dd:
            return False
        
        # Validate checksum
        digits_for_checksum = niss_clean[0:9]
        checksum_calculated = _calculate_niss_checksum(digits_for_checksum)
        checksum_provided = int(niss_clean[9:11])
        
        if checksum_calculated != checksum_provided:
            return False
    
    return True


def generate_be_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Select region and province
    region = rng.choice(list(BE_ADMIN.keys()))
    region_data = BE_ADMIN[region]
    
    province_name = rng.choice(list(region_data["provinces"].keys()))
    province_data = region_data["provinces"][province_name]

    city_name = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city_name]

    street_name = rng.choice(list(city_data.keys()))
    postal_code = str(city_data[street_name])

    gender = rng.choice(["male", "female"])
    birthday = _generate_be_dob(rng, 25, 65)
    full_name = _generate_be_name(rng, gender)

    phone = _generate_be_phone(rng)
    
    # Generate street address (street + house number, apartment optional)
    house_number = rng.randint(1, 200)
    if rng.random() < 0.3:
        # 30% chance of apartment
        apartment_type = rng.choice(["bus", "boîte", "apt"])
        apartment_number = rng.randint(1, 50)
        street_address = f"{street_name} {house_number}, {apartment_type} {apartment_number}"
    else:
        street_address = f"{street_name} {house_number}"

    profile = {
        "country_iso_code": "BE",
        "country_name": get_country_name("BE"),
        "full_name": full_name,
        "city": city_name,
        "state_or_region": province_name,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }
    
    # National ID (NISS) is optional (40% chance - strong but should not hard-block signup)
    if rng.random() < 0.4:
        niss = _generate_be_niss(rng, birthday, gender)
        profile["national_id"] = niss

    if not _validate_be_profile(profile):
        raise RuntimeError("BE profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
BE_POSTCODE_RANGES = {}
for region_data in BE_ADMIN.values():
    for province_data in region_data["provinces"].values():
        for postcode_range in province_data["postcode_ranges"]:
            BE_POSTCODE_RANGES[postcode_range[0]] = postcode_range[1]

