"""
Albania (AL) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/municipalities/cities)
- County -> Municipality -> City -> postal code (4 digits, optional/soft-required, format-only validation)
- Semi-structured address validation (street + building/landmark)
- Deterministic via seed (same seed => same output)

NOTE: Albania is "Balkan – phone & ID-aware but address light" market:
- Phone rules are country-specific (+355, 9 digits after +355, mobile prefixes: 067, 068, 069)
- Address format is semi-structured (County -> Municipality -> City -> Street + Building/Landmark)
- Name supports Albanian names (Latin with ë/ç diacritics), 2–3 words
- Postal code exists but optional/soft-required (4 digits, format-only, not widely used)
- National ID (Personal Number) exists but optional (10 digits encodes DOB: YYMMDDXXXX, not for signup)
"""
import os
import random
import warnings
from typing import Dict, Any, Optional, Tuple
from datetime import date, datetime

from .base import get_country_name


# Albania administrative hierarchy (County -> Municipality -> City/Town)
# Albania postal codes: 4 digits, optional/soft-required, format-only validation
AL_ADMIN: Dict[str, Dict[str, Any]] = {
    "Tiranë": {
        "municipalities": {
            "Tiranë": {
                "cities": {
                    "Tiranë": {
                        "areas": [
                            "Blloku", "Kombinati", "Kashar", "Lapraka", "Selita",
                        ],
                    },
                },
            },
        },
    },
    "Durrës": {
        "municipalities": {
            "Durrës": {
                "cities": {
                    "Durrës": {
                        "areas": [
                            "Centrum", "Port", "Plazh", "Lalëz",
                        ],
                    },
                },
            },
        },
    },
    "Shkodër": {
        "municipalities": {
            "Shkodër": {
                "cities": {
                    "Shkodër": {
                        "areas": [
                            "Centrum", "Marinë", "Gjuhadol",
                        ],
                    },
                },
            },
        },
    },
    "Fier": {
        "municipalities": {
            "Fier": {
                "cities": {
                    "Fier": {
                        "areas": [
                            "Centrum", "Apollonia",
                        ],
                    },
                },
            },
        },
    },
    "Elbasan": {
        "municipalities": {
            "Elbasan": {
                "cities": {
                    "Elbasan": {
                        "areas": [
                            "Centrum", "Labinot",
                        ],
                    },
                },
            },
        },
    },
    "Korçë": {
        "municipalities": {
            "Korçë": {
                "cities": {
                    "Korçë": {
                        "areas": [
                            "Centrum", "Dritan",
                        ],
                    },
                },
            },
        },
    },
    "Vlorë": {
        "municipalities": {
            "Vlorë": {
                "cities": {
                    "Vlorë": {
                        "areas": [
                            "Centrum", "Plazh", "Uji i Ftohtë",
                        ],
                    },
                },
            },
        },
    },
    "Berat": {
        "municipalities": {
            "Berat": {
                "cities": {
                    "Berat": {
                        "areas": [
                            "Centrum", "Mangalem",
                        ],
                    },
                },
            },
        },
    },
}


# Albanian names dataset (2–3 words, Latin, no special diacritics)
AL_NAMES = {
    "male": [
        "Arben", "Ardian", "Blerim", "Dritan", "Edi", "Ermal", "Fisnik", "Gent",
        "Genti", "Ilir", "Kastriot", "Lorik", "Marin", "Naim", "Olti", "Përparim",
        "Redi", "Sokol", "Taulant", "Valon", "Ylli", "Zef", "Agron", "Besnik",
        "Driton", "Erion", "Flamur", "Genc", "Hekuran", "Indrit", "Jeton", "Krenar",
        "Luan", "Mentor", "Nertil", "Orges", "Pëllumb", "Qazim", "Rinor", "Saimir",
        "Toni", "Urim", "Veton", "Ylber", "Zamir",
    ],
    "female": [
        "Albana", "Arta", "Besarta", "Dafina", "Era", "Fjolla", "Gentiana", "Hana",
        "Iris", "Jona", "Klea", "Liridona", "Marta", "Nora", "Ornela", "Pranvera",
        "Rina", "Sara", "Teuta", "Uarda", "Valbona", "Yllka", "Zana", "Adelina",
        "Blerina", "Diana", "Elona", "Fjoralba", "Gresa", "Hana", "Ilda", "Jeta",
        "Klaudia", "Lorena", "Mimoza", "Nertila", "Olta", "Pëllumbesha", "Rovena",
        "Suela", "Tringa", "Uarda", "Valdeta", "Yllka", "Zamira",
    ],
    "last": [
        "Hoxha", "Krasniqi", "Gashi", "Berisha", "Morina", "Kastrati", "Gjoka", "Dervishi",
        "Maliqi", "Shala", "Bajrami", "Rexhepi", "Mehmeti", "Halili", "Osmani", "Pajaziti",
        "Kadriu", "Thaçi", "Krasniqi", "Gashi", "Berisha", "Morina", "Kastrati", "Gjoka",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
    ],
}


# Albania mobile phone format: +3556XXXXXXXX (9 digits after +355)
# Domestic: 06XXXXXXXX (10 digits starting with 06)
# International: +3556XXXXXXXX (9 digits after +355)
# Mobile prefixes: 067, 068, 069
# Common mistakes:
# - +35506... (extra 0) - should be +3556...
# - 00355... (not normalized) - should be +355...
# - Missing +355 prefix
# - Using landline for OTP - WRONG

# Base year for deterministic date generation (fixed to avoid time-dependent output)
# Same seed will produce same DOB regardless of when code runs
BASE_YEAR = 2024


def _generate_al_phone(rng: random.Random) -> str:
    """
    Generate Albania phone number: +3556XXXXXXXX (9 digits after +355).
    Mobile prefixes: 067, 068, 069.
    """
    # Mobile prefix (second digit after +3556, must be 7, 8, or 9)
    mobile_prefix = rng.choice(["7", "8", "9"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+3556{mobile_prefix}{rest}"


def _generate_al_name(rng: random.Random, gender: str) -> str:
    """
    Generate Albanian name - Latin with ë/ç diacritics, 2–3 words.
    """
    first = rng.choice(AL_NAMES["male"] if gender == "male" else AL_NAMES["female"])
    last = rng.choice(AL_NAMES["last"])

    # 60% chance of first + last (2 words)
    if rng.random() < 0.6:
        return f"{first} {last}"

    # 40% chance of first + middle + last (3 words)
    middle = rng.choice(AL_NAMES["male"] if gender == "male" else AL_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_al_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, reference_year: Optional[int] = None) -> str:
    """
    Generate Albania date of birth.
    
    Args:
        rng: Random instance for deterministic generation
        min_age: Minimum age (default: 25)
        max_age: Maximum age (default: 65)
        reference_year: Reference year for age calculation (default: BASE_YEAR for deterministic output)
    
    Returns:
        Birthday string in YYYY-MM-DD format
    """
    if reference_year is None:
        reference_year = BASE_YEAR
    birth_year = reference_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_al_personal_number(rng: random.Random, dob: str) -> str:
    """
    Generate Albanian Personal Number - 10 digits, encodes DOB (YYMMDDXXXX).
    Format: YYMMDDXXXX (year last 2 digits, month, day, 4-digit sequence)
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    # First 6 digits: YYMMDD (year last 2 digits, month, day)
    year_short = f"{birth_date.year % 100:02d}"
    month = f"{birth_date.month:02d}"
    day = f"{birth_date.day:02d}"
    
    # Last 4 digits: sequence number (simplified, random for testing)
    sequence = "".join(str(rng.randint(0, 9)) for _ in range(4))
    
    return f"{year_short}{month}{day}{sequence}"


def _validate_al_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AL profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Albania standards:
    - Full Name: Albanian names (Latin with ë/ç diacritics), 2–80 characters (2–3 words)
    - County: Must be in AL_ADMIN
    - Municipality: Must belong to county
    - City: Must belong to municipality (in profile, city field contains city name)
    - Postal Code: OPTIONAL/SOFT-REQUIRED (4 digits, format-only, not widely used)
    - Phone: +3556XXXXXXXX (9 digits after +355, mobile prefixes: 067, 068, 069)
      Common mistakes: +35506... (extra 0), 00355... (not normalized), missing +355
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Semi-structured address validation (street + building/landmark, house numbers optional)
    - National ID (Personal Number): Optional field (10 digits encodes DOB: YYMMDDXXXX, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Albanian names (Latin with ë/ç diacritics), 2–80 chars, 2–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters with diacritics (ë, ç, etc.), spaces, apostrophes, hyphens
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,80}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: County exists
    county = str(profile.get("state_or_region", "")).strip()
    if county not in AL_ADMIN:
        return False

    # Rule 3: Municipality and City hierarchy
    # Get municipality from profile (if provided) or infer from city
    municipality = str(profile.get("municipality", "")).strip()
    city = str(profile.get("city", "")).strip()
    county_data = AL_ADMIN[county]
    
    # If municipality is provided, validate it exists in county
    if municipality:
        if municipality not in county_data["municipalities"]:
            return False
        municipality_data = county_data["municipalities"][municipality]
        # City must exist in this municipality
        if city not in municipality_data["cities"]:
            return False
    else:
        # If municipality not provided, search for city across all municipalities in county
        municipality_found = False
        for muni_name, muni_data in county_data["municipalities"].items():
            if city in muni_data["cities"]:
                municipality_found = True
                break
        if not municipality_found:
            return False

    # Rule 4: Postal Code – OPTIONAL/SOFT-REQUIRED (4 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 4 digits
        if not re.match(r"^\d{4}$", postal_code):
            return False
    # Empty postal code is valid (optional/soft-required)

    # Rule 5: Street – Semi-structured address validation (street + building/landmark)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters with diacritics (ë, ç, etc.), numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,'-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +3556XXXXXXXX (9 digits after +355)
    # CRITICAL: NO leading 0 after +355 (common mistake: +35506... should be +3556...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00355 prefix if present (convert to +355)
    if phone.startswith("00355"):
        phone = "+355" + phone[5:]

    if not phone.startswith("+355"):
        return False

    # Extract digits after +355
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +355
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +355 must be 6 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +35506...)
    if phone_digits[0] != "6":
        return False

    # Second digit must be 7, 8, or 9 (mobile prefixes: 067, 068, 069)
    if phone_digits[1] not in ["7", "8", "9"]:
        return False

    # Rule 7: Birthday – ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

        if age < 18 or age > 100:
            return False

        if birth_date.month == 2 and birth_date.day == 29:
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False

        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False

    # Rule 8: National ID (Personal Number) – Optional field (10 digits encodes DOB: YYMMDDXXXX)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 10:
            return False
        
        # Check DOB consistency: first 6 digits should match YYMMDD
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        expected_prefix = f"{birth_date.year % 100:02d}{birth_date.month:02d}{birth_date.day:02d}"
        if national_id[:6] != expected_prefix:
            return False

    return True


def _validate_al_admin_consistency() -> Tuple[bool, list[str]]:
    """
    Validate consistency and invariants for AL_ADMIN data structure.
    
    Checks:
    - Counties have non-empty municipalities
    - Municipalities have non-empty cities
    - Cities have non-empty areas
    - Keys are unique (no duplicate county/municipality/city names)
    - Data structure is valid (nested dicts)
    
    Returns:
        (is_consistent, list_of_errors): Tuple of consistency status and error messages
    """
    errors = []
    all_counties = set()
    all_municipalities = {}  # municipality -> county for uniqueness check
    all_cities = {}  # (county, municipality) -> cities for uniqueness check
    
    for county_name, county_data in AL_ADMIN.items():
        # Check: County name uniqueness
        if county_name in all_counties:
            errors.append(f"Duplicate county name: '{county_name}'")
        all_counties.add(county_name)
        
        # Check: County has municipalities
        municipalities = county_data.get("municipalities", {})
        if not municipalities:
            errors.append(f"County '{county_name}' has no municipalities defined")
            continue
        
        if not isinstance(municipalities, dict):
            errors.append(f"County '{county_name}' has invalid municipalities structure")
            continue
        
        # Check all municipalities in this county
        for municipality_name, municipality_data in municipalities.items():
            # Check: Municipality name uniqueness across counties
            if municipality_name in all_municipalities:
                existing_county = all_municipalities[municipality_name]
                errors.append(
                    f"Duplicate municipality name '{municipality_name}': found in both "
                    f"county '{existing_county}' and county '{county_name}'"
                )
            else:
                all_municipalities[municipality_name] = county_name
            
            # Check: Municipality has cities
            cities = municipality_data.get("cities", {})
            if not cities:
                errors.append(
                    f"Municipality '{municipality_name}' in county '{county_name}' has no cities defined"
                )
                continue
            
            if not isinstance(cities, dict):
                errors.append(
                    f"Municipality '{municipality_name}' in county '{county_name}' has invalid cities structure"
                )
                continue
            
            # Check all cities in this municipality
            municipality_key = (county_name, municipality_name)
            if municipality_key not in all_cities:
                all_cities[municipality_key] = set()
            
            for city_name, city_data in cities.items():
                # Check: City name uniqueness within municipality
                if city_name in all_cities[municipality_key]:
                    errors.append(
                        f"Duplicate city name '{city_name}' in municipality '{municipality_name}' "
                        f"(county '{county_name}')"
                    )
                else:
                    all_cities[municipality_key].add(city_name)
                
                # Check: City has areas
                if not isinstance(city_data, dict):
                    errors.append(
                        f"City '{city_name}' in municipality '{municipality_name}' "
                        f"(county '{county_name}') has invalid data structure"
                    )
                    continue
                
                areas = city_data.get("areas", [])
                if not areas:
                    errors.append(
                        f"City '{city_name}' in municipality '{municipality_name}' "
                        f"(county '{county_name}') has no areas defined"
                    )
    
    # Sort errors for deterministic output in CI
    errors.sort()
    return len(errors) == 0, errors


# Validate AL_ADMIN consistency on module load (can be disabled via env var or -O flag)
# Use __debug__ to disable in optimized mode (python -O)
# Or set VALIDATE_DATASETS_ON_IMPORT=0 to disable
_VALIDATE_ON_IMPORT = (
    __debug__ and os.getenv("VALIDATE_DATASETS_ON_IMPORT", "1") == "1"
)

if _VALIDATE_ON_IMPORT:
    # Filter warnings to show only once per module to avoid spam on multiple imports
    warnings.filterwarnings("once", category=RuntimeWarning, module=__name__)
    
    _ADMIN_CONSISTENCY_VALID, _ADMIN_CONSISTENCY_ERRORS = _validate_al_admin_consistency()
    if not _ADMIN_CONSISTENCY_VALID:
        # Limit error message size for very large datasets (show top 10 + count)
        # Errors are already sorted by _validate_al_admin_consistency() for deterministic output
        error_display = _ADMIN_CONSISTENCY_ERRORS
        if len(_ADMIN_CONSISTENCY_ERRORS) > 10:
            error_display = _ADMIN_CONSISTENCY_ERRORS[:10]
            remaining = len(_ADMIN_CONSISTENCY_ERRORS) - 10
            error_display.append(f"... and {remaining} more error(s)")
        
        warnings.warn(
            f"AL_ADMIN consistency validation failed with {len(_ADMIN_CONSISTENCY_ERRORS)} error(s):\n"
            + "\n".join(f"  - {err}" for err in error_display),
            RuntimeWarning,
            stacklevel=2
        )


def generate_al_profile(seed: Optional[int] = None, reference_year: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed + reference_year => same output 100%
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        reference_year: Reference year for age calculation (default: BASE_YEAR=2024 for deterministic output).
                       When None, uses BASE_YEAR to ensure same seed produces same DOB regardless of when code runs.
    
    Returns:
        Dict containing AL profile with all required fields (country, name, city, municipality, county, gender,
        birthday, phone, street_address, postal_code). May include optional national_id.
    """
    rng = random.Random(seed)

    county = rng.choice(list(AL_ADMIN.keys()))
    county_data = AL_ADMIN[county]

    municipality = rng.choice(list(county_data["municipalities"].keys()))
    municipality_data = county_data["municipalities"][municipality]
    
    city = rng.choice(list(municipality_data["cities"].keys()))
    city_data = municipality_data["cities"][city]
    area = rng.choice(city_data["areas"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_al_dob(rng, 25, 65, reference_year=reference_year)
    full_name = _generate_al_name(rng, gender)

    phone = _generate_al_phone(rng)

    # Postal code: Optional/soft-required (60% chance of 4-digit code, 40% chance empty)
    if rng.random() < 0.6:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(4))
    else:
        postal_code = ""

    # Generate street address (semi-structured: street + building/landmark, house numbers optional)
    # Choose format type first, then use RNG for that specific format
    format_type = rng.random()
    
    if format_type < 0.4:
        # Include building/house number
        building_number = rng.randint(1, 100)
        street_name = rng.choice(["Rruga e Kavajës", "Rruga e Durrësit", "Rruga Dritan Hoxha"])
        street_address = f"{street_name}, Pallati {building_number}"
    elif format_type < 0.6:
        # Format: "Rruga [name]"
        street_name = rng.choice(['e Kavajës', 'e Durrësit', 'e Elbasanit', 'e Shkodrës', 'Dritan Hoxha', 'Myslym Shyri'])
        street_address = f"Rruga {street_name}"
    elif format_type < 0.8:
        # Format: "Pallati [number], [area]"
        building_number = rng.randint(1, 100)
        street_address = f"Pallati {building_number}, {area}"
    elif format_type < 0.9:
        # Format: "Near [landmark], [area]"
        landmark = rng.choice(['Skanderbeg Square', 'Blloku', 'Market', 'School', 'Hospital'])
        street_address = f"Near {landmark}, {area}"
    else:
        # Format: "[area], Near [landmark]"
        landmark = rng.choice(['Skanderbeg Square', 'Blloku', 'Market'])
        street_address = f"{area}, Near {landmark}"

    profile = {
        "country_iso_code": "AL",
        "country_name": get_country_name("AL"),
        "full_name": full_name,
        "city": city,
        "municipality": municipality,
        "state_or_region": county,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (Personal Number) is optional (40% chance) – not for signup, only for KYC
    if rng.random() < 0.4:
        profile["national_id"] = _generate_al_personal_number(rng, birthday)

    if not _validate_al_profile(profile):
        raise RuntimeError("AL profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and format-only)
AL_POSTCODE_RANGES: Dict[str, Any] = {}

