"""
South Sudan (SS) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/counties/cities)
- State -> County -> City/Town -> Area/Block/Landmark-based address (no street numbers)
- NO postal code (South Sudan does not have postal codes)
- Deterministic via seed (same seed => same output)

NOTE: South Sudan is an "extreme fragile edge-case" market:
- Phone rules are country-specific (+211, 9 digits after +211, mobile starts with 9, prefixes: 91, 92, 95, 97)
- Address format is landmark/block-based (State -> County -> City/Town -> Area/Block/Landmark, no street/house numbers)
- Name supports English/African (1-4 words, no accents, no strict family name)
- Postal code does NOT exist (should be empty/nullable, not validated)
- National ID does NOT exist (not required for signup, only passport/residence card for KYC)
- Minimal required fields, soft validation, normalize phone strictly, OTP best-effort + fallback, avoid hard-block address & ID
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# South Sudan administrative hierarchy (State -> County -> City/Town -> Area/Block/Landmark)
# South Sudan does NOT have postal codes
SS_ADMIN: Dict[str, Dict[str, Any]] = {
    "Central Equatoria": {
        "is_capital": True,
        "counties": {
            "Juba": {
                "cities": {
                    "Juba": {
                        "areas": [
                            "Munuki Area",
                            "Konyo Konyo",
                            "Hai Malakal",
                            "Gudele",
                            "Thongpiny",
                            "Jebel",
                        ],
                        "landmarks": [
                            "Near Juba Teaching Hospital",
                            "Near Main Market",
                            "Near Airport",
                            "Near University",
                            "Near Government Building",
                            "Near Church",
                        ],
                    },
                },
            },
        },
    },
    "Eastern Equatoria": {
        "is_capital": False,
        "counties": {
            "Torit": {
                "cities": {
                    "Torit": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                            "Near School",
                        ],
                    },
                },
            },
        },
    },
    "Western Equatoria": {
        "is_capital": False,
        "counties": {
            "Yambio": {
                "cities": {
                    "Yambio": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Jonglei": {
        "is_capital": False,
        "counties": {
            "Bor": {
                "cities": {
                    "Bor": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Upper Nile": {
        "is_capital": False,
        "counties": {
            "Malakal": {
                "cities": {
                    "Malakal": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Unity": {
        "is_capital": False,
        "counties": {
            "Bentiu": {
                "cities": {
                    "Bentiu": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Warrap": {
        "is_capital": False,
        "counties": {
            "Kuajok": {
                "cities": {
                    "Kuajok": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Lakes": {
        "is_capital": False,
        "counties": {
            "Rumbek": {
                "cities": {
                    "Rumbek": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Northern Bahr el Ghazal": {
        "is_capital": False,
        "counties": {
            "Aweil": {
                "cities": {
                    "Aweil": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Western Bahr el Ghazal": {
        "is_capital": False,
        "counties": {
            "Wau": {
                "cities": {
                    "Wau": {
                        "areas": [
                            "City Center",
                            "Residential Area",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
}


# English/African names dataset (1-4 words, no accents, no strict family name)
SS_NAMES = {
    "male": [
        "John", "Michael", "David", "James", "Robert", "William", "Peter", "Paul",
        "Mark", "Luke", "Matthew", "Thomas", "Joseph", "Daniel", "Andrew", "Stephen",
        "Peter", "Simon", "Philip", "Bartholomew", "James", "John", "Andrew",
        "Akot", "Deng", "Garang", "Kuol", "Malual", "Nyok", "Riak", "Wol",
        "Akol", "Bol", "Chol", "Deng", "Gatluak", "Kur", "Machar", "Nuer",
    ],
    "female": [
        "Mary", "Elizabeth", "Sarah", "Anna", "Maria", "Susan", "Linda", "Patricia",
        "Jennifer", "Lisa", "Karen", "Nancy", "Betty", "Helen", "Margaret", "Dorothy",
        "Rebecca", "Rachel", "Leah", "Ruth", "Esther", "Hannah", "Deborah",
        "Achol", "Adut", "Ajak", "Akec", "Aluel", "Amon", "Ayen", "Chol",
        "Deng", "Garang", "Kur", "Machar", "Nuer", "Nyok", "Riak", "Wol",
    ],
    "last": [
        "Deng", "Garang", "Kuol", "Malual", "Nyok", "Riak", "Wol", "Akol",
        "Bol", "Chol", "Gatluak", "Kur", "Machar", "Nuer", "Ajak", "Akec",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Wilson", "Taylor",
        "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin",
    ],
}


# South Sudan mobile phone format: +2119XXXXXXXX (9 digits after +211)
# Domestic: 09XXXXXXXX (10 digits starting with 09)
# International: +2119XXXXXXXX (9 digits after +211)
# Mobile prefixes: 91, 92, 95, 97
# Common mistakes:
# - +21109... (extra 0) - should be +2119...
# - 00211... (not normalized) - should be +211...
# - Missing +211 prefix
# - Validate like Sudan (+249) - WRONG


def _generate_ss_phone(rng: random.Random) -> str:
    """
    Generate South Sudan phone number: +2119XXXXXXXX (9 digits after +211).
    Mobile starts with 9, common prefixes: 91, 92, 95, 97.
    """
    # Mobile prefix (first digit after +211, must be 9)
    # Second digit: 1, 2, 5, or 7 (common prefixes: 91, 92, 95, 97)
    second_digit = rng.choice(["1", "2", "5", "7"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2119{second_digit}{rest}"


def _generate_ss_name(rng: random.Random, gender: str) -> str:
    """
    Generate South Sudan name - English/African, 1-4 words, no accents, no strict family name.
    """
    first = rng.choice(SS_NAMES["male"] if gender == "male" else SS_NAMES["female"])

    # 15% chance of single word name (first name only)
    if rng.random() < 0.15:
        return first

    # 40% chance of first + last (2 words)
    if rng.random() < 0.571:
        last = rng.choice(SS_NAMES["last"])
        return f"{first} {last}"

    # 35% chance of first + middle + last (3 words)
    if rng.random() < 0.875:
        middle = rng.choice(SS_NAMES["male"] if gender == "male" else SS_NAMES["female"])
        last = rng.choice(SS_NAMES["last"])
        return f"{first} {middle} {last}"

    # 10% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(SS_NAMES["male"] if gender == "male" else SS_NAMES["female"])
    middle2 = rng.choice(SS_NAMES["male"] if gender == "male" else SS_NAMES["female"])
    last = rng.choice(SS_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_ss_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ss_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for SS profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on South Sudan standards:
    - Full Name: English/African (1-4 words), 1-80 characters, no accents
    - State: Must be in SS_ADMIN
    - City: Must belong to county in state
    - Postal Code: NOT REQUIRED (South Sudan does not have postal codes, should be empty/nullable)
    - Phone: +2119XXXXXXXX (9 digits after +211, starts with 9)
      Common mistakes: +21109... (extra 0), 00211... (not normalized), missing +211, validate like Sudan (+249)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Landmark/block-based address (no street numbers, no house numbers)
    - National ID: NOT REQUIRED (does not exist, only passport/residence card for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/African, 1-80 chars, 1-4 words, no accents
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 1 or len(full_name) > 80:
        return False

    # Allow Latin letters + spaces + apostrophes + hyphens (no accents)
    if not re.match(r"^[A-Za-z\s'-]{1,80}$", full_name):
        return False

    # Must have 1-4 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 4:
        return False

    # Rule 2: State exists
    state = str(profile.get("state_or_region", "")).strip()
    if state not in SS_ADMIN:
        return False

    # Rule 3: City exists in county in state
    city = str(profile.get("city", "")).strip()
    state_data = SS_ADMIN[state]
    
    # Check if city exists in any county
    city_found = False
    for county_name, county_data in state_data["counties"].items():
        if city in county_data["cities"]:
            city_found = True
            break
    
    if not city_found:
        return False

    # Rule 4: Postal Code – NOT REQUIRED (South Sudan does not have postal codes)
    # Should be empty, "00000", "N/A", or nullable
    postal_code = str(profile.get("postal_code", "")).strip()
    # Allow empty, "00000", "N/A", or None
    if postal_code and postal_code not in ["00000", "N/A", "n/a", "NA", "na"]:
        # If provided, it should be one of the accepted placeholder values
        # But we don't reject if it's empty (which is the correct case)
        pass

    # Rule 5: Street – Landmark/block-based address (no street numbers, no house numbers)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc. (landmark/block-based)
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2119XXXXXXXX (9 digits after +211)
    # CRITICAL: NO leading 0 after +211 (common mistake: +21109... should be +2119...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00211 prefix if present (convert to +211)
    if phone.startswith("00211"):
        phone = "+211" + phone[5:]

    if not phone.startswith("+211"):
        return False

    # Extract digits after +211
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +211
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +211 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +21109...)
    if phone_digits[0] != "9":
        return False

    # Second digit should be 1, 2, 5, or 7 (common prefixes: 91, 92, 95, 97)
    if phone_digits[1] not in ["1", "2", "5", "7"]:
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

    # Rule 8: National ID – NOT REQUIRED (does not exist, only passport/residence card for KYC)
    # We don't validate national_id field as it doesn't exist in South Sudan

    return True


def generate_ss_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    state = rng.choice(list(SS_ADMIN.keys()))
    state_data = SS_ADMIN[state]

    county = rng.choice(list(state_data["counties"].keys()))
    county_data = state_data["counties"][county]

    city = rng.choice(list(county_data["cities"].keys()))
    city_data = county_data["cities"][city]

    area = rng.choice(city_data["areas"])
    landmark = rng.choice(city_data["landmarks"])

    # South Sudan does NOT have postal codes
    # Use empty string or "00000" or "N/A" as placeholder (30% chance of "00000", 10% "N/A", 60% empty)
    postal_code_choice = rng.random()
    if postal_code_choice < 0.30:
        postal_code = "00000"
    elif postal_code_choice < 0.40:
        postal_code = "N/A"
    else:
        postal_code = ""  # Empty is the most correct

    gender = rng.choice(["male", "female"])
    birthday = _generate_ss_dob(rng, 25, 65)
    full_name = _generate_ss_name(rng, gender)

    phone = _generate_ss_phone(rng)

    # Generate landmark/block-based address (no street numbers, no house numbers)
    address_formats = [
        f"Near {landmark}",
        f"{landmark}\n{city}",
        f"Block {rng.randint(1, 10)}\n{area}",
        f"{area}\n{city}",
        f"Near {landmark}\n{area}",
        f"Block {rng.randint(1, 10)}\n{area}\n{city}",
    ]

    street_address = rng.choice(address_formats)

    profile = {
        "country_iso_code": "SS",
        "country_name": get_country_name("SS"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID does NOT exist in South Sudan (not included in profile)

    if not _validate_ss_profile(profile):
        raise RuntimeError("SS profile generation failed validation unexpectedly.")

    return profile


# Export empty postcode ranges for compatibility (South Sudan does not have postal codes)
SS_POSTCODE_RANGES: Dict[str, Any] = {}

