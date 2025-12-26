"""
United Arab Emirates (AE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing emirates/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# UAE administrative hierarchy (Emirate -> City -> Streets with specific postal codes)
# UAE postal codes: 5 digits (though not always used, we'll use them for consistency)
AE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Dubai": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Dubai": {
                "Sheikh Zayed Road": 12500,
                "Jumeirah Beach Road": 12500,
                "Al Wasl Road": 12500,
                "Burj Khalifa Boulevard": 12500,
            },
        },
    },
    "Abu Dhabi": {
        "postcode_ranges": [(20000, 29999)],
        "cities": {
            "Abu Dhabi": {
                "Corniche Road": 21100,
                "Sheikh Zayed Street": 21100,
                "Al Markaziyah": 21100,
            },
        },
    },
    "Sharjah": {
        "postcode_ranges": [(30000, 39999)],
        "cities": {
            "Sharjah": {
                "Al Qasimia": 30000,
                "Al Majaz": 30000,
            },
        },
    },
    "Ajman": {
        "postcode_ranges": [(40000, 49999)],
        "cities": {
            "Ajman": {
                "Sheikh Rashid Bin Humaid Street": 40000,
            },
        },
    },
}

# UAE names dataset (mix of Arabic and international names)
AE_NAMES = {
    "male": [
        "Mohammed", "Ahmed", "Ali", "Khalid", "Abdullah", "Faisal", "Saeed",
        "Omar", "Youssef", "Hassan", "Ibrahim", "Mahmoud", "Nasser", "Salem",
        "James", "David", "Michael", "John", "Robert", "William",
    ],
    "female": [
        "Fatima", "Aisha", "Khadija", "Maryam", "Sarah", "Noora", "Layla",
        "Amina", "Zainab", "Hanan", "Emily", "Sophia", "Emma", "Olivia",
        "Isabella", "Charlotte", "Amelia", "Mia", "Harper", "Evelyn",
    ],
    "last": [
        "Al Maktoum", "Al Nahyan", "Al Qasimi", "Al Nuaimi", "Al Mualla",
        "Al Sharqi", "Al Mansouri", "Al Zaabi", "Al Suwaidi", "Al Dhaheri",
        "Khan", "Patel", "Singh", "Ahmed", "Hassan", "Ali", "Mohammed",
        "Ibrahim", "Malik", "Rahman",
    ],
}

# UAE mobile phone prefixes (after +971): 50, 52, 54, 55, 56, 58
# Format: +971 + 2-digit prefix + 7 digits = 9 digits total
AE_MOBILE_PREFIXES = ["50", "52", "54", "55", "56", "58"]


def _generate_ae_phone(rng: random.Random) -> str:
    """Generate UAE phone number: +971 + 2-digit prefix (50/52/54/55/56/58) + 7 digits = 9 digits total"""
    prefix = rng.choice(AE_MOBILE_PREFIXES)  # 2 digits: 50, 52, 54, 55, 56, 58
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))  # 7 digits
    return f"+971{prefix}{rest}"


def _generate_ae_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(AE_NAMES["male"] if gender == "male" else AE_NAMES["female"])
    last = rng.choice(AE_NAMES["last"])
    return f"{first} {last}"


def _generate_ae_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_ae_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on United Arab Emirates standards:
    - Full Name: Latin letters + spaces (Arabic transliteration), 2-60 characters
      (May contain "Al" prefix, e.g., "Faisal Al Zaabi")
    - Emirate: Must be in AE_ADMIN (UAE uses "Emirate" not "State")
    - City: Must belong to emirate, may be same name as emirate
    - Postal Code: UAE has NO standard postal code - must be "", "N/A", "NA", or "00000"
    - Phone: +971 + mobile (50/52/54/55/56/58) + 7 digits = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Area-based address format (may not have detailed house numbers)
    
    NOTE: UAE does not use standard postal codes. The postal_code field should be
    optional and accept "", "N/A", "NA", or placeholder values like "00000".
    For production use, consider making postal_code optional for UAE profiles.
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin letters + spaces, 2-60 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 60:
        return False
    
    # Regex: Only Latin letters and spaces (Arabic transliteration)
    # May contain "Al" prefix (e.g., "Faisal Al Zaabi")
    if not re.match(r'^[A-Za-z\s]{2,60}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in AE_NAMES["male"]:
        return False
    if gender == "female" and first not in AE_NAMES["female"]:
        return False
    
    # Rule 3: Emirate exists - UAE uses "Emirate" not "State"
    # Valid values: Dubai, Abu Dhabi, Sharjah, Ajman, etc.
    emirate = str(profile.get("state_or_region", "")).strip()
    if emirate not in AE_ADMIN:
        return False
    
    # Rule 4: City exists in emirate
    city = str(profile.get("city", "")).strip()
    if city not in AE_ADMIN[emirate]["cities"]:
        return False
    
    city_data = AE_ADMIN[emirate]["cities"][city]
    
    # Rule 5: Street must match City streets (area-based address)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street/area name: remove leading number if present
    # UAE addresses are often area-based (e.g., "6071 Al Majaz" or "Al Majaz")
    parts = street_address.split()
    if len(parts) < 1:
        return False
    
    # If first part is a number, skip it; otherwise use all parts
    if parts[0].isdigit():
        street_name = " ".join(parts[1:]) if len(parts) > 1 else ""
    else:
        street_name = " ".join(parts)
    
    if not street_name or street_name not in city_data:
        return False
    
    # Rule 6: Postal Code - UAE has NO standard postal code
    # Accept: "", "N/A", "NA", or "00000" (placeholder)
    postcode = str(profile.get("postal_code", "")).strip()
    if postcode and postcode.upper() not in ("N/A", "NA", "00000"):
        # If provided, it should be one of the accepted placeholder values
        # For generator consistency, we may use 5-digit codes, but validation is lenient
        if len(postcode) != 5 or not postcode.isdigit():
            return False
        # If it's a 5-digit number, check if it matches expected (for generator consistency)
        # But in real-world, UAE postal codes are not standardized
        postcode_int = int(postcode)
        expected_postcode = city_data[street_name]
        if postcode_int != expected_postcode:
            return False
    
    # Rule 7: Phone - Must be +971 + mobile (50/52/54/55/56/58) + 7 digits
    # UAE mobile: +971 + 2-digit prefix (50, 52, 54, 55, 56, 58) + 7 digits = 9 digits total
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+971"):
        return False
    
    # Extract digits after +971
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Must be 9 digits total (2-digit prefix + 7 digits)
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False
    
    # First 2 digits must be in AE_MOBILE_PREFIXES (50, 52, 54, 55, 56, 58)
    prefix = phone_digits[0:2]
    if prefix not in AE_MOBILE_PREFIXES:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_ae_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    emirate = rng.choice(list(AE_ADMIN.keys()))
    emirate_data = AE_ADMIN[emirate]

    city = rng.choice(list(emirate_data["cities"].keys()))
    city_data = emirate_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_ae_name(rng, gender)

    phone = _generate_ae_phone(rng)
    birthday = _generate_ae_dob(rng, 25, 65)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "AE",
        "country_name": get_country_name("AE"),
        "full_name": full_name,
        "city": city,
        "state_or_region": emirate,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_ae_profile(profile):
        raise RuntimeError("AE profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
AE_POSTCODE_RANGES = {
    emirate: data["postcode_ranges"]
    for emirate, data in AE_ADMIN.items()
}

