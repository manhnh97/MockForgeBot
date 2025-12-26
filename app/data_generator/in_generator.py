"""
India (IN) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact PIN (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# NOTE:
# For 100% deterministic + 100% pass validation, we store STREET -> EXACT PIN mapping.
# PINs below are plausible/commonly used city-head PINs for testing (not guaranteed "real street-level" PINs).
IN_ADMIN: Dict[str, Dict[str, Any]] = {
    "Maharashtra": {
        "cities": {
            "Mumbai": {
                "Marine Drive": 400020,
                "Linking Road": 400050,
                "SV Road": 400058,
                "Dr. D. N. Road": 400001,
                "Bandra Kurla Complex": 400051,
                "Worli Sea Face": 400018,
                "Pedder Road": 400026,
            },
            "Pune": {
                "FC Road": 411004,
                "JM Road": 411005,
                "Baner Road": 411045,
                "Karve Road": 411004,
                "Koregaon Park": 411001,
                "Hinjewadi": 411057,
                "Viman Nagar": 411014,
            },
        }
    },
    "Karnataka": {
        "cities": {
            "Bengaluru": {
                "MG Road": 560001,
                "Outer Ring Road": 560103,
                "Whitefield Main Road": 560066,
                "Bannerghatta Road": 560076,
                "Indiranagar": 560038,
                "Koramangala": 560034,
                "HSR Layout": 560102,
                "Electronic City": 560100,
            }
        }
    },
    "Delhi": {
        "cities": {
            "New Delhi": {
                "Connaught Place": 110001,
                "Janpath Road": 110001,
                "Sansad Marg": 110001,
                "Ashoka Road": 110001,
                "Khan Market": 110003,
                "Greater Kailash": 110048,
                "Saket": 110017,
                "Dwarka": 110075,
            }
        }
    },
    "Tamil Nadu": {
        "cities": {
            "Chennai": {
                "Anna Salai": 600002,
                "OMR": 600119,
                "ECR": 600041,
                "Poonamallee High Road": 600084,
                "T Nagar": 600017,
                "Adyar": 600020,
                "Velachery": 600042,
                "Porur": 600116,
            }
        }
    },
    "West Bengal": {
        "cities": {
            "Kolkata": {
                "Park Street": 700016,
                "AJC Bose Road": 700017,
                "Diamond Harbour Road": 700034,
                "Salt Lake": 700091,
                "New Town": 700156,
                "Howrah": 711101,
                "Dum Dum": 700074,
            }
        }
    },
    "Gujarat": {
        "cities": {
            "Ahmedabad": {
                "CG Road": 380009,
                "SG Highway": 380054,
                "Satellite": 380015,
                "Vastrapur": 380015,
                "Navrangpura": 380009,
                "Maninagar": 380008,
                "Bopal": 380058,
            }
        }
    },
    "Rajasthan": {
        "cities": {
            "Jaipur": {
                "MI Road": 302001,
                "Tonk Road": 302015,
                "Malviya Nagar": 302017,
                "Vaishali Nagar": 302021,
                "C Scheme": 302001,
                "Bani Park": 302016,
                "Mansarovar": 302020,
            }
        }
    }
}


IN_NAMES = {
    "male": [
        "Rahul", "Amit", "Arjun", "Vikram", "Rohit", "Sanjay", "Karan",
        "Raj", "Vivek", "Ankit", "Siddharth", "Aditya", "Kunal", "Nikhil",
        "Ravi", "Suresh", "Manoj", "Deepak", "Pradeep", "Ashish"
    ],
    "female": [
        "Priya", "Ananya", "Neha", "Kavya", "Aisha", "Pooja", "Sneha",
        "Divya", "Shreya", "Riya", "Anjali", "Meera", "Radha", "Kiran",
        "Sunita", "Kavita", "Ritu", "Swati", "Jyoti"
    ],
    "last": [
        "Sharma", "Verma", "Patel", "Gupta", "Singh", "Kumar", "Iyer",
        "Reddy", "Das", "Rao", "Nair", "Menon", "Joshi", "Malhotra",
        "Kapoor", "Agarwal", "Jain", "Mehta", "Shah", "Desai"
    ]
}

IN_PHONE_PREFIX = ["6", "7", "8", "9"]


def _generate_in_phone(rng: random.Random) -> str:
    first_digit = rng.choice(IN_PHONE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+91{first_digit}{rest}"


def _generate_in_name(rng: random.Random, gender: str) -> str:
    if gender.lower() == "male":
        first_name = rng.choice(IN_NAMES["male"])
    else:
        first_name = rng.choice(IN_NAMES["female"])
    last_name = rng.choice(IN_NAMES["last"])
    return f"{first_name} {last_name}"


def _generate_in_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_street_from_address(street_address: str) -> str:
    """
    Enforced address format:
      "{house} {street}, {locality}, {city}, {state}"
    We parse the first comma chunk, remove leading house number, return street EXACT.
    """
    if not street_address:
        return ""
    first_part = street_address.split(",", 1)[0].strip()
    # Remove leading "<number> " (house)
    m = re.match(r"^\s*\d+\s+(.*)\s*$", first_part)
    return (m.group(1) if m else "").strip()


def _validate_in_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for IN profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on India standards:
    - Full Name: Latin letters + spaces, 2-50 characters
    - State/UT: Must be in IN_ADMIN (India has States and Union Territories)
    - City: Must belong to state/UT
    - Postal Code (PIN): 6 digits, must match street exactly
    - Phone: +91 + 10 digits, mobile starts with 6-9
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Complex format with house, street, locality, city, state
    """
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
    
    parts = full_name.split()
    if not parts:
        return False
    
    first_name = parts[0]
    if gender == "male":
        if first_name not in IN_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in IN_NAMES["female"]:
            return False
    
    # Rule 3: State/UT exists - India has States and Union Territories
    state = str(profile.get("state_or_region", "")).strip()
    if state not in IN_ADMIN:
        return False
    
    # Rule 4: City exists in state/UT
    city = str(profile.get("city", "")).strip()
    if city not in IN_ADMIN[state]["cities"]:
        return False
    
    # Rule 5: PIN Code - Must be 6 digits
    pin = str(profile.get("postal_code", "")).strip()
    if len(pin) != 6 or not pin.isdigit():
        return False
    pin_int = int(pin)
    
    # Rule 6: Street must match EXACT (no substring)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    street = _extract_street_from_address(street_address)
    if not street:
        return False
    
    city_streets: Dict[str, int] = IN_ADMIN[state]["cities"][city]
    if street not in city_streets:
        return False
    
    # Rule 7: PIN must match EXACT street PIN (no +/- variation)
    expected_pin = city_streets[street]
    if pin_int != expected_pin:
        return False
    
    # Rule 8: Phone - Must be +91 + 10 digits (mobile starts with 6-9)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+91"):
        return False
    
    # Extract digits after +91
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 6, 7, 8, or 9
    if phone_digits[0] not in IN_PHONE_PREFIX:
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


def generate_in_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - Always passes _validate_in_profile
    """
    rng = random.Random(seed)

    state = rng.choice(list(IN_ADMIN.keys()))
    city = rng.choice(list(IN_ADMIN[state]["cities"].keys()))
    street = rng.choice(list(IN_ADMIN[state]["cities"][city].keys()))

    pin = f"{IN_ADMIN[state]['cities'][city][street]:06d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_in_name(rng, gender)
    phone = _generate_in_phone(rng)
    birthday = _generate_in_dob(rng, 25, 65)

    # IMPORTANT: Keep a strict, parseable format for exact street matching:
    # "{house} {street}, {locality}, {city}, {state}"
    house = rng.randint(1, 999)
    locality = rng.choice(["Sector", "Phase", "Layout", "Colony", "Nagar", "Extension"])
    locality_no = rng.randint(1, 99)
    street_address = f"{house} {street}, {locality} {locality_no}, {city}, {state}"

    profile = {
        "country_iso_code": "IN",
        "country_name": get_country_name("IN"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": pin,
    }

    if not _validate_in_profile(profile):
        raise RuntimeError("IN profile generation failed validation unexpectedly.")

    return profile


# Export PIN ranges for compatibility (computed from exact street PINs)
IN_PIN_RANGES = {
    state: [(min(city_map.values()), max(city_map.values()))]
    for state, st_data in IN_ADMIN.items()
    for city_map in [  # flatten all street pins in state
        {street: pin for city in st_data["cities"].values() for street, pin in city.items()}
    ]
}
