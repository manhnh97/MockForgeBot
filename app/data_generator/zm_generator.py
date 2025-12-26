"""
Zambia (ZM) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/districts/cities/compounds)
- Province -> District -> City/Township -> Area/Compound -> Street/Plot/Landmark
- NO postal code (Zambia does not have standard personal postal code system)
- Deterministic via seed (same seed => same output)

NOTE: Zambia is a "Southern Africa – phone-first & NRC-based" market:
- Phone rules are country-specific (+260, 9 digits after +260, mobile starts with 9)
- Address format is semi-structured (compound-based, plot numbers optional, landmark-based)
- Name supports English/African (1-4 words, may have middle name, no accents)
- Postal code does NOT exist for personal use (should be empty/nullable/PO Box)
- National ID (NRC) exists and is important for KYC (format: XXXXXX/XX/1, optional for signup)
- Soft validation, normalize phone strictly, progressive KYC (NRC after signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Zambia administrative hierarchy (Province -> District -> City/Township -> Area/Compound)
# Zambia does NOT have standard personal postal code system
ZM_ADMIN: Dict[str, Dict[str, Any]] = {
    "Lusaka": {
        "is_capital": True,
        "districts": {
            "Lusaka": {
                "cities": {
                    "Lusaka": {
                        "compounds": [
                            "Kalingalinga Compound",
                            "Chawama Compound",
                            "Matero Compound",
                            "Kanyama Compound",
                            "Mandevu Compound",
                            "Chilenje Compound",
                            "Kabwata Compound",
                            "Northmead",
                            "Woodlands",
                            "Roma",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                            "Near School",
                            "Near Church",
                            "Near Shopping Mall",
                        ],
                    },
                },
            },
        },
    },
    "Copperbelt": {
        "is_capital": False,
        "districts": {
            "Kitwe": {
                "cities": {
                    "Kitwe": {
                        "compounds": [
                            "Nkana East Compound",
                            "Nkana West Compound",
                            "Wusakile Compound",
                            "Ndeke Compound",
                            "Parklands",
                            "Riverside",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                            "Near Mine",
                            "Near School",
                        ],
                    },
                },
            },
            "Ndola": {
                "cities": {
                    "Ndola": {
                        "compounds": [
                            "Kawama Compound",
                            "Chifubu Compound",
                            "Nkwazi Compound",
                            "Hillcrest",
                            "Northrise",
                        ],
                        "landmarks": [
                            "Near Main Market",
                            "Near Hospital",
                            "Near Airport",
                        ],
                    },
                },
            },
        },
    },
    "Central": {
        "is_capital": False,
        "districts": {
            "Kabwe": {
                "cities": {
                    "Kabwe": {
                        "compounds": [
                            "Makululu Compound",
                            "Ndeke Compound",
                            "Kasanda Compound",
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
    "Southern": {
        "is_capital": False,
        "districts": {
            "Livingstone": {
                "cities": {
                    "Livingstone": {
                        "compounds": [
                            "Dambwa Compound",
                            "Maramba Compound",
                            "Nakatindi Compound",
                        ],
                        "landmarks": [
                            "Near Victoria Falls",
                            "Near Main Market",
                            "Near Hospital",
                        ],
                    },
                },
            },
        },
    },
    "Eastern": {
        "is_capital": False,
        "districts": {
            "Chipata": {
                "cities": {
                    "Chipata": {
                        "compounds": [
                            "Kawaza Compound",
                            "Msekera Compound",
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
    "Western": {
        "is_capital": False,
        "districts": {
            "Mongu": {
                "cities": {
                    "Mongu": {
                        "compounds": [
                            "Limulunga Compound",
                            "Nalikwanda Compound",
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
    "Northern": {
        "is_capital": False,
        "districts": {
            "Kasama": {
                "cities": {
                    "Kasama": {
                        "compounds": [
                            "Chilubi Compound",
                            "Mpika Compound",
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
    "Muchinga": {
        "is_capital": False,
        "districts": {
            "Chinsali": {
                "cities": {
                    "Chinsali": {
                        "compounds": [
                            "Nakonde Compound",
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
    "North-Western": {
        "is_capital": False,
        "districts": {
            "Solwezi": {
                "cities": {
                    "Solwezi": {
                        "compounds": [
                            "Kansanshi Compound",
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
    "Luapula": {
        "is_capital": False,
        "districts": {
            "Mansa": {
                "cities": {
                    "Mansa": {
                        "compounds": [
                            "Mwense Compound",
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


# English/African names dataset (1-4 words, may have middle name, no accents)
ZM_NAMES = {
    "male": [
        "John", "Michael", "David", "James", "Robert", "William", "Peter", "Paul",
        "Mark", "Luke", "Matthew", "Thomas", "Joseph", "Daniel", "Andrew", "Stephen",
        "Chanda", "Mwansa", "Mwape", "Mwila", "Mwamba", "Mwango", "Mwale", "Mwenda",
        "Banda", "Tembo", "Mbewe", "Phiri", "Kunda", "Mwanza", "Mwanza", "Mwanza",
    ],
    "female": [
        "Mary", "Elizabeth", "Sarah", "Anna", "Maria", "Susan", "Linda", "Patricia",
        "Jennifer", "Lisa", "Karen", "Nancy", "Betty", "Helen", "Margaret", "Dorothy",
        "Chilufya", "Mwape", "Mwila", "Mwamba", "Mwango", "Mwale", "Mwenda",
        "Banda", "Tembo", "Mbewe", "Phiri", "Kunda", "Mwanza",
    ],
    "last": [
        "Banda", "Tembo", "Mbewe", "Phiri", "Kunda", "Mwanza", "Mwale", "Mwenda",
        "Mwape", "Mwila", "Mwamba", "Mwango", "Chanda", "Mwansa", "Mwape",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Wilson", "Taylor",
        "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin",
    ],
}


# Zambia mobile phone format: +2609XXXXXXXX (9 digits after +260)
# Domestic: 09XXXXXXXX (9 digits starting with 09)
# International: +2609XXXXXXXX (9 digits after +260)
# Mobile prefixes: 095, 096, 097 (MTN / Airtel / Zamtel)
# Common mistakes:
# - +26009... (extra 0) - should be +2609...
# - 00260... (not normalized) - should be +260...
# - Missing +260 prefix
# - Using landline for OTP (should be mobile-only)


def _generate_zm_phone(rng: random.Random) -> str:
    """
    Generate Zambia phone number: +2609XXXXXXXX (9 digits after +260).
    Mobile starts with 9, common prefixes: 095, 096, 097.
    """
    # Mobile prefix (first digit after +260, must be 9)
    # Second digit: 5, 6, or 7 (common prefixes: 095, 096, 097)
    second_digit = rng.choice(["5", "6", "7"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+2609{second_digit}{rest}"


def _generate_zm_name(rng: random.Random, gender: str) -> str:
    """
    Generate Zambia name - English/African, 1-4 words, may have middle name, no accents.
    """
    first = rng.choice(ZM_NAMES["male"] if gender == "male" else ZM_NAMES["female"])

    # 10% chance of single word name (first name only)
    if rng.random() < 0.10:
        return first

    # 40% chance of first + last (2 words)
    if rng.random() < 0.556:
        last = rng.choice(ZM_NAMES["last"])
        return f"{first} {last}"

    # 35% chance of first + middle + last (3 words)
    if rng.random() < 0.875:
        middle = rng.choice(ZM_NAMES["male"] if gender == "male" else ZM_NAMES["female"])
        last = rng.choice(ZM_NAMES["last"])
        return f"{first} {middle} {last}"

    # 15% chance of first + middle1 + middle2 + last (4 words)
    middle1 = rng.choice(ZM_NAMES["male"] if gender == "male" else ZM_NAMES["female"])
    middle2 = rng.choice(ZM_NAMES["male"] if gender == "male" else ZM_NAMES["female"])
    last = rng.choice(ZM_NAMES["last"])
    return f"{first} {middle1} {middle2} {last}"


def _generate_zm_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_zm_nrc(rng: random.Random) -> str:
    """
    Generate Zambia National Registration Card (NRC) - XXXXXX/XX/1 format.
    Format: 6 digits / 2 digits / 1 digit
    """
    # 6 digits
    part1 = "".join(str(rng.randint(0, 9)) for _ in range(6))
    # 2 digits
    part2 = "".join(str(rng.randint(0, 9)) for _ in range(2))
    # 1 digit
    part3 = str(rng.randint(0, 9))
    return f"{part1}/{part2}/{part3}"


def _validate_zm_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for ZM profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Zambia standards:
    - Full Name: English/African (1-4 words), 2-80 characters, no accents
    - Province: Must be in ZM_ADMIN
    - City: Must belong to district in province
    - Postal Code: NOT REQUIRED (Zambia does not have standard personal postal code, should be empty/nullable/PO Box)
    - Phone: +2609XXXXXXXX (9 digits after +260, starts with 9)
      Common mistakes: +26009... (extra 0), 00260... (not normalized), missing +260
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: Compound-based address (plot numbers optional, landmark-based)
    - National ID (NRC): Optional field (XXXXXX/XX/1 format, not required for signup, important for KYC)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – English/African, 2-80 chars, 1-4 words, no accents
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow Latin letters + spaces + apostrophes + hyphens (no accents)
    if not re.match(r"^[A-Za-z\s'-]{2,80}$", full_name):
        return False

    # Must have 1-4 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 4:
        return False

    # Rule 2: Province exists
    province = str(profile.get("state_or_region", "")).strip()
    if province not in ZM_ADMIN:
        return False

    # Rule 3: City exists in district in province
    city = str(profile.get("city", "")).strip()
    province_data = ZM_ADMIN[province]
    
    # Check if city exists in any district
    city_found = False
    for district_name, district_data in province_data["districts"].items():
        if city in district_data["cities"]:
            city_found = True
            break
    
    if not city_found:
        return False

    # Rule 4: Postal Code – NOT REQUIRED (Zambia does not have standard personal postal code)
    # Should be empty, "00000", "PO Box XXX", or nullable
    postal_code = str(profile.get("postal_code", "")).strip()
    # Allow empty, "00000", "N/A", or PO Box format
    if postal_code:
        postal_upper = postal_code.upper()
        if postal_upper in ["00000", "N/A", "NA"]:
            pass  # Valid placeholder
        elif postal_upper.startswith("PO BOX") or postal_upper.startswith("P.O. BOX"):
            pass  # Valid PO Box format
        elif len(postal_code) == 5 and postal_code.isdigit():
            pass  # Accept 5-digit placeholder
        else:
            # Reject invalid formats
            return False

    # Rule 5: Street – Compound-based address (plot numbers optional, landmark-based)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 3:
        return False

    # Allow Latin letters, numbers, spaces, commas, etc. (compound-based, plot numbers optional)
    if not re.match(r"^[A-Za-z0-9\s/.,-]{3,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +2609XXXXXXXX (9 digits after +260)
    # CRITICAL: NO leading 0 after +260 (common mistake: +26009... should be +2609...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00260 prefix if present (convert to +260)
    if phone.startswith("00260"):
        phone = "+260" + phone[5:]

    if not phone.startswith("+260"):
        return False

    # Extract digits after +260
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +260
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +260 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +26009...)
    if phone_digits[0] != "9":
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

    # Rule 8: National ID (NRC) – Optional field (XXXXXX/XX/1 format)
    # Not required for signup, important for KYC
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Format: XXXXXX/XX/1 (6 digits / 2 digits / 1 digit)
        if not re.match(r"^\d{6}/\d{2}/\d$", national_id):
            return False

    return True


def generate_zm_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    province = rng.choice(list(ZM_ADMIN.keys()))
    province_data = ZM_ADMIN[province]

    district = rng.choice(list(province_data["districts"].keys()))
    district_data = province_data["districts"][district]

    city = rng.choice(list(district_data["cities"].keys()))
    city_data = district_data["cities"][city]

    compound = rng.choice(city_data["compounds"])
    landmark = rng.choice(city_data["landmarks"])

    # Zambia does NOT have standard personal postal code
    # Use empty string, "00000", or PO Box (40% chance of empty, 30% "00000", 30% PO Box)
    postal_code_choice = rng.random()
    if postal_code_choice < 0.40:
        postal_code = ""  # Empty is the most correct
    elif postal_code_choice < 0.70:
        postal_code = "00000"
    else:
        po_box_num = rng.randint(100, 9999)
        postal_code = f"PO Box {po_box_num}"

    gender = rng.choice(["male", "female"])
    birthday = _generate_zm_dob(rng, 25, 65)
    full_name = _generate_zm_name(rng, gender)

    phone = _generate_zm_phone(rng)

    # Generate compound-based address (plot numbers optional, landmark-based)
    address_formats = [
        f"Plot {rng.randint(1, 9999)}\n{compound}",
        f"{compound}",
        f"{compound}\n{landmark}",
        f"Plot {rng.randint(1, 9999)}\n{compound}\n{landmark}",
        f"Near {landmark}\n{compound}",
    ]

    street_address = rng.choice(address_formats)

    profile = {
        "country_iso_code": "ZM",
        "country_name": get_country_name("ZM"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (NRC) is optional (40% chance) – not required for signup, important for KYC
    if rng.random() < 0.40:
        profile["national_id"] = _generate_zm_nrc(rng)

    if not _validate_zm_profile(profile):
        raise RuntimeError("ZM profile generation failed validation unexpectedly.")

    return profile


# Export empty postcode ranges for compatibility (Zambia does not have postal codes)
ZM_POSTCODE_RANGES: Dict[str, Any] = {}

