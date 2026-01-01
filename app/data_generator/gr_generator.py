"""
Greece (GR) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact postal code (TKT) (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Greece administrative hierarchy (Periphery/Region -> City -> Streets with specific TKT postal codes)
# Greece postal codes (TKT): 5 digits
GR_ADMIN: Dict[str, Dict[str, Any]] = {
    "Attica": {
        "postcode_ranges": [(10000, 19999)],
        "cities": {
            "Athens": {
                "Λεωφόρος Συγγρού": 11743,
                "Οδός Πατησίων": 10433,
                "Λεωφόρος Κηφισίας": 11526,
                "Οδός Ερμού": 10563,
                "Λεωφόρος Βασιλίσσης Σοφίας": 10675,
                "Οδός Ακαδημίας": 10671,
                "Πλατεία Συντάγματος": 10563,
                "Οδός Πανεπιστημίου": 10679,
            },
        },
    },
    "Central Macedonia": {
        "postcode_ranges": [(50000, 59999)],
        "cities": {
            "Thessaloniki": {
                "Λεωφόρος Νίκης": 54621,
                "Οδός Τσιμισκή": 54623,
                "Λεωφόρος Βασιλίσσης Όλγας": 54623,
                "Οδός Εγνατία": 54625,
                "Πλατεία Αριστοτέλους": 54624,
            },
        },
    },
    "Crete": {
        "postcode_ranges": [(70000, 79999)],
        "cities": {
            "Heraklion": {
                "Λεωφόρος 25ης Αυγούστου": 71202,
                "Οδός Δαίδαλου": 71201,
                "Λεωφόρος Ελευθερίου Βενιζέλου": 71202,
            },
        },
    },
    "Peloponnese": {
        "postcode_ranges": [(20000, 29999)],
        "cities": {
            "Patras": {
                "Οδός Γεωργίου": 26221,
                "Λεωφόρος Αγίου Ανδρέα": 26221,
            },
        },
    },
}

# Greek names dataset (common Greek names)
GR_NAMES = {
    "male": [
        "Γιάννης", "Δημήτρης", "Κώστας", "Νίκος", "Γιώργος", "Αλέξανδρος",
        "Αντώνης", "Παύλος", "Σπύρος", "Μιχάλης", "Χρήστος", "Αθανάσιος",
        "Βασίλης", "Θεόδωρος", "Ευάγγελος", "Σταύρος", "Ανδρέας", "Πέτρος",
    ],
    "female": [
        "Μαρία", "Ελένη", "Κατερίνα", "Σοφία", "Αννα", "Ειρήνη",
        "Χριστίνα", "Δήμητρα", "Παναγιώτα", "Αθηνά", "Βασιλική", "Αγγελική",
        "Νικολέτα", "Γεωργία", "Αναστασία", "Δέσποινα", "Ευαγγελία",
    ],
    "last": [
        "Παπαδόπουλος", "Γεωργίου", "Δημητρίου", "Ιωάννου", "Παπαγεωργίου",
        "Νικολάου", "Παπανδρέου", "Γιαννόπουλος", "Αντωνίου", "Πέτρου",
        "Κωνσταντίνου", "Βασιλείου", "Αθανασίου", "Χριστοδούλου", "Σπύρου",
        "Μιχαήλ", "Θεοδώρου", "Ευαγγέλου", "Σταύρου", "Ανδρέου",
    ],
}

# Greece mobile phone prefix (after +30): 10 digits total, mobile starts with 69
# Landlines start with 2, but we generate mobile numbers only
GR_MOBILE_PREFIX = "69"

# Determinism anchor for seeded runs
GR_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_gr_phone(rng: random.Random) -> str:
    """Generate Greece phone number: +30 + 10 digits (mobile starts with 69)."""
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+30{GR_MOBILE_PREFIX}{rest}"


def _generate_gr_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(GR_NAMES["male"] if gender == "male" else GR_NAMES["female"])
    last = rng.choice(GR_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        # Handle Feb 29 -> Feb 28 for non-leap years
        return d.replace(year=y, day=28)


def _generate_gr_dob(
    rng: random.Random,
    today: date,
    min_age: int = 25,
    max_age: int = 65
) -> str:
    """
    Generate a date of birth that ensures the person's age on 'today' is strictly
    within [min_age, max_age] inclusive.
    """
    # Birthdate must be between:
    # earliest = today - (max_age+1 years) + 1 day
    # latest   = today - (min_age years)
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)

    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _postcode_in_region_range(region_data: Dict[str, Any], postcode: int) -> bool:
    for lo, hi in region_data.get("postcode_ranges", []):
        if lo <= postcode <= hi:
            return True
    return False


def _validate_gr_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    import re
    from datetime import datetime, date as _date

    today = today or _date.today()

    # Region/Periphery exists
    region = str(profile.get("state_or_region", "")).strip()
    if region not in GR_ADMIN:
        return False
    region_data = GR_ADMIN[region]

    # City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in region_data["cities"]:
        return False
    city_data = region_data["cities"][city]

    # Street address: require leading number + exact street name
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False

    parts = street_address.split()
    if len(parts) < 2:
        return False

    house_no = parts[0]
    if not house_no.isdigit():
        return False
    house_int = int(house_no)
    if not (1 <= house_int <= 999):
        return False

    street_name = " ".join(parts[1:]).strip()
    if street_name not in city_data:
        return False

    # Postal code format (TKT) + exact street mapping + in-region range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 5 or not postcode_str.isdigit():
        return False
    postcode_int = int(postcode_str)

    expected_postcode = int(city_data[street_name])
    if postcode_int != expected_postcode:
        return False

    if not _postcode_in_region_range(region_data, postcode_int):
        return False

    # Phone: +30 + 10 digits, mobile starts with 69
    phone = str(profile.get("phone", "")).replace(" ", "").replace("-", "")
    if not phone.startswith("+30"):
        return False
    digits = phone[3:]
    if len(digits) != 10 or not digits.isdigit():
        return False
    if digits[:2] != GR_MOBILE_PREFIX:
        return False

    # Gender + first name check
    gender = str(profile.get("gender", "")).lower().strip()
    full_name = str(profile.get("full_name", "")).strip()
    if gender not in {"male", "female"}:
        return False

    # Full name validation: Greek alphabet + spaces, 2-50 characters
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Greek alphabet (Unicode \u0370-\u03FF) + spaces
    if not re.match(r'^[\u0370-\u03FF\s]{2,50}$', full_name):
        return False

    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    first = name_parts[0]
    if gender == "male" and first not in GR_NAMES["male"]:
        return False
    if gender == "female" and first not in GR_NAMES["female"]:
        return False

    # Birthday: ISO, valid, not future, age 18-100
    birthday = str(profile.get("birthday", "")).strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
        return False
    try:
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
    except ValueError:
        return False

    if birth_date > today:
        return False

    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
    if age < 18 or age > 100:
        return False

    return True


def generate_gr_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    if today is None:
        today = GR_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    region = rng.choice(list(GR_ADMIN.keys()))
    region_data = GR_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{int(city_data[street_name]):05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_gr_name(rng, gender)

    phone = _generate_gr_phone(rng)
    birthday = _generate_gr_dob(rng, today, 25, 65)

    street_number = rng.randint(1, 999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "GR",
        "country_name": get_country_name("GR"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_gr_profile(profile, today=today):
        raise RuntimeError("GR profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
GR_POSTCODE_RANGES = {region: data["postcode_ranges"] for region, data in GR_ADMIN.items()}

