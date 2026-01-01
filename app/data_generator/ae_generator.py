"""
United Arab Emirates (AE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing emirates/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)

NOTE: UAE does not have standardized residential postcodes in real-world.
This dataset uses synthetic 5-digit postcodes per (emirate, city, street) for
deterministic mapping and internal consistency. These are NOT real UAE postal codes.
"""
import os
import random
import warnings
from typing import Dict, Any, Optional, Tuple
from datetime import date

from .base import get_country_name


# UAE administrative hierarchy (Emirate -> City -> Streets with specific postal codes)
# UAE postal codes: Synthetic 5-digit codes for deterministic mapping (not real-world standard)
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

# Base year for deterministic date generation (fixed to avoid time-dependent output)
# Same seed will produce same DOB regardless of when code runs
BASE_YEAR = 2024


def _generate_ae_phone(rng: random.Random) -> str:
    """Generate UAE phone number: +971 + 2-digit prefix (50/52/54/55/56/58) + 7 digits = 9 digits total"""
    prefix = rng.choice(AE_MOBILE_PREFIXES)  # 2 digits: 50, 52, 54, 55, 56, 58
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))  # 7 digits
    return f"+971{prefix}{rest}"


def _generate_ae_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(AE_NAMES["male"] if gender == "male" else AE_NAMES["female"])
    last = rng.choice(AE_NAMES["last"])
    return f"{first} {last}"


def _generate_ae_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, reference_year: Optional[int] = None) -> str:
    """
    Generate UAE date of birth.
    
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


def _validate_ae_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for AE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on United Arab Emirates standards:
    - Full Name: Latin letters + spaces (Arabic transliteration), 2-60 characters
      (May contain "Al" prefix, e.g., "Faisal Al Zaabi")
    - Emirate: Must be in AE_ADMIN (UAE uses "Emirate" not "State")
    - City: Must belong to emirate, may be same name as emirate
    - Postal Code: Synthetic 5-digit code matching (emirate, city, street) mapping
      NOTE: UAE does not have standardized residential postcodes in real-world.
      This dataset uses synthetic 5-digit postcodes for deterministic mapping.
    - Phone: +971 + mobile (50/52/54/55/56/58) + 7 digits = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Area-based address format (may not have detailed house numbers)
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
    
    # Rule 6: Postal Code (synthetic for deterministic mapping)
    # NOTE: UAE does not have standardized residential postcodes in real-world.
    # This dataset uses synthetic 5-digit postcodes per (emirate, city, street) for consistency.
    postcode = str(profile.get("postal_code", "")).strip()
    if not re.match(r"^\d{5}$", postcode):
        return False
    
    postcode_int = int(postcode)
    expected_postcode = city_data[street_name]
    if postcode_int != expected_postcode:
        return False
    
    # Sanity check: postcode must be within emirate range
    ranges = AE_ADMIN[emirate].get("postcode_ranges", [])
    if not any(start <= postcode_int <= end for (start, end) in ranges):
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


def _validate_ae_admin_consistency() -> Tuple[bool, list[str]]:
    """
    Validate consistency and invariants for AE_ADMIN data structure.
    
    Checks:
    - Every street postcode falls within its emirate's postcode range(s)
    - postcode_ranges are not empty, and start <= end
    - All postcodes are unique across streets/cities/emirates (optional, for deterministic mapping)
    - Cities have non-empty streets
    - Emirates have non-empty cities
    - Postcode ranges don't overlap between emirates (optional strict check)
    
    Returns:
        (is_consistent, list_of_errors): Tuple of consistency status and error messages
    """
    errors = []
    all_postcodes = {}  # postcode -> (emirate, city, street) for uniqueness check
    all_ranges = []  # (emirate, start_num, end_num) for overlap check
    
    for emirate_name, emirate_data in AE_ADMIN.items():
        # Check: Emirate has cities
        cities = emirate_data.get("cities", {})
        if not cities:
            errors.append(f"Emirate '{emirate_name}' has no cities defined")
            continue
        
        # Check: postcode_ranges are not empty
        ranges = emirate_data.get("postcode_ranges", [])
        if not ranges:
            errors.append(f"Emirate '{emirate_name}' has no postcode_ranges defined")
            continue
        
        # Check: Each range is valid (start <= end)
        for range_start, range_end in ranges:
            try:
                if not isinstance(range_start, int) or not isinstance(range_end, int):
                    errors.append(f"Invalid range type in emirate '{emirate_name}': must be integers")
                    continue
                
                if range_start > range_end:
                    errors.append(
                        f"Emirate '{emirate_name}' has invalid range: start '{range_start}' > end '{range_end}'"
                    )
                    continue
                
                all_ranges.append((emirate_name, range_start, range_end))
            except (ValueError, TypeError) as e:
                errors.append(f"Error parsing range '{range_start}-{range_end}' in emirate '{emirate_name}': {e}")
        
        # Check all cities in this emirate
        for city_name, city_data in cities.items():
            if not isinstance(city_data, dict):
                errors.append(f"City '{city_name}' in emirate '{emirate_name}' has invalid data structure")
                continue
            
            # Check: City has non-empty streets
            if not city_data:
                errors.append(f"City '{city_name}' in emirate '{emirate_name}' has no streets")
                continue
            
            # Check each street postcode
            for street_name, postcode in city_data.items():
                # Check: Postcode is integer
                if not isinstance(postcode, int):
                    errors.append(
                        f"Invalid postcode type '{type(postcode).__name__}' for street '{street_name}' "
                        f"in city '{city_name}' (emirate '{emirate_name}')"
                    )
                    continue
                
                # Check: Postcode is 5 digits (10000-99999)
                if postcode < 10000 or postcode > 99999:
                    errors.append(
                        f"Postcode '{postcode}' for street '{street_name}' in city '{city_name}' "
                        f"(emirate '{emirate_name}') is not a valid 5-digit code"
                    )
                    continue
                
                # Check: Postcode is within emirate range
                in_range = False
                for range_start, range_end in ranges:
                    if range_start <= postcode <= range_end:
                        in_range = True
                        break
                
                if not in_range:
                    errors.append(
                        f"Postcode '{postcode}' for street '{street_name}' in city '{city_name}' "
                        f"(emirate '{emirate_name}') is not within any emirate range {ranges}"
                    )
                
                # Check: Postcode uniqueness (optional, for deterministic mapping)
                # Note: In real-world scenarios, different streets may share postcodes,
                # but for our synthetic dataset, we require unique postcodes for deterministic generation
                if postcode in all_postcodes:
                    existing_emirate, existing_city, existing_street = all_postcodes[postcode]
                    errors.append(
                        f"Duplicate postcode '{postcode}': found in both "
                        f"'{existing_street}' (city '{existing_city}', emirate '{existing_emirate}') and "
                        f"'{street_name}' (city '{city_name}', emirate '{emirate_name}')"
                    )
                else:
                    all_postcodes[postcode] = (emirate_name, city_name, street_name)
    
    # Check: Postcode range overlaps between emirates (optional strict check)
    # This helps catch data entry mistakes
    for i, (emirate1, start1, end1) in enumerate(all_ranges):
        for j, (emirate2, start2, end2) in enumerate(all_ranges):
            if i >= j:
                continue
            # Check if ranges overlap (inclusive ranges)
            overlap_start = max(start1, start2)
            overlap_end = min(end1, end2)
            if overlap_start <= overlap_end:
                errors.append(
                    f"Overlapping postcode ranges: "
                    f"Emirate '{emirate1}' [{start1}-{end1}] overlaps with "
                    f"Emirate '{emirate2}' [{start2}-{end2}]"
                )
    
    # Sort errors for deterministic output in CI
    errors.sort()
    return len(errors) == 0, errors


# Validate AE_ADMIN consistency on module load (can be disabled via env var or -O flag)
# Use __debug__ to disable in optimized mode (python -O)
# Or set VALIDATE_DATASETS_ON_IMPORT=0 to disable
_VALIDATE_ON_IMPORT = (
    __debug__ and os.getenv("VALIDATE_DATASETS_ON_IMPORT", "1") == "1"
)

if _VALIDATE_ON_IMPORT:
    # Filter warnings to show only once per module to avoid spam on multiple imports
    warnings.filterwarnings("once", category=RuntimeWarning, module=__name__)
    
    _ADMIN_CONSISTENCY_VALID, _ADMIN_CONSISTENCY_ERRORS = _validate_ae_admin_consistency()
    if not _ADMIN_CONSISTENCY_VALID:
        # Limit error message size for very large datasets (show top 10 + count)
        # Errors are already sorted by _validate_ae_admin_consistency() for deterministic output
        error_display = _ADMIN_CONSISTENCY_ERRORS
        if len(_ADMIN_CONSISTENCY_ERRORS) > 10:
            error_display = _ADMIN_CONSISTENCY_ERRORS[:10]
            remaining = len(_ADMIN_CONSISTENCY_ERRORS) - 10
            error_display.append(f"... and {remaining} more error(s)")
        
        warnings.warn(
            f"AE_ADMIN consistency validation failed with {len(_ADMIN_CONSISTENCY_ERRORS)} error(s):\n"
            + "\n".join(f"  - {err}" for err in error_display),
            RuntimeWarning,
            stacklevel=2
        )


def generate_ae_profile(seed: Optional[int] = None, reference_year: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed + reference_year => same output 100%
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        reference_year: Reference year for age calculation (default: BASE_YEAR=2024 for deterministic output).
                       When None, uses BASE_YEAR to ensure same seed produces same DOB regardless of when code runs.
    
    Returns:
        Dict containing AE profile with all required fields (country, name, city, emirate, gender,
        birthday, phone, street_address, postal_code).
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
    birthday = _generate_ae_dob(rng, 25, 65, reference_year=reference_year)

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

