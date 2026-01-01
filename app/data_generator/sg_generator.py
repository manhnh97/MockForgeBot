"""
Singapore (SG) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing planning areas/streets)
- Area/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
import re
import hashlib
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name

# Singapore administrative hierarchy (Planning Area/Town -> Streets)
# Singapore postal codes: 6 digits (synthetic mapping per street for determinism/validation)
SG_ADMIN: Dict[str, Dict[str, Any]] = {
    "Central Area": {
        "postal_ranges": [(1, 99), (100, 599)],
        "streets": [
            "Orchard Road", "Cecil Street", "Shenton Way", "Robinson Road",
            "Bukit Timah Road", "Raffles Place", "Marina Bay", "Clarke Quay"
        ],
    },
    "Bukit Merah": {
        "postal_ranges": [(140, 169)],
        "streets": [
            "Telok Blangah Crescent", "Henderson Road", "Alexandra Road",
            "Redhill Close", "Jalan Bukit Merah"
        ],
    },
    "Queenstown": {
        "postal_ranges": [(140, 149)],
        "streets": [
            "Commonwealth Drive", "Stirling Road", "Margaret Drive",
            "Dover Road", "Queensway"
        ],
    },
    "Ang Mo Kio": {
        "postal_ranges": [(560, 569)],
        "streets": [
            "Ang Mo Kio Ave 3", "Ang Mo Kio Ave 5", "Ang Mo Kio Ave 8",
            "Ang Mo Kio Ave 1", "Ang Mo Kio Ave 6", "Ang Mo Kio St 21"
        ],
    },
    "Tampines": {
        "postal_ranges": [(520, 529)],
        "streets": [
            "Tampines Ave 4", "Tampines Ave 7", "Tampines St 21",
            "Tampines Ave 1", "Tampines Ave 5", "Tampines St 11"
        ],
    },
    "Woodlands": {
        "postal_ranges": [(730, 739)],
        "streets": [
            "Woodlands Ave 1", "Woodlands Ave 6", "Woodlands St 41",
            "Woodlands Ave 3", "Woodlands Ave 9", "Woodlands St 13"
        ],
    },
    "Jurong East": {
        "postal_ranges": [(600, 609)],
        "streets": [
            "Jurong East Ave 1", "Jurong East St 13", "Jurong Gateway Road",
            "Jurong East Ave 2", "Jurong East Central"
        ],
    },
    "Toa Payoh": {
        "postal_ranges": [(310, 319)],
        "streets": [
            "Toa Payoh Lorong 1", "Toa Payoh Lorong 4", "Toa Payoh Central",
            "Toa Payoh Lorong 6", "Toa Payoh Lorong 8"
        ],
    },
    "Bedok": {
        "postal_ranges": [(460, 469)],
        "streets": [
            "Bedok North Ave 1", "Bedok South Ave 3", "Bedok Reservoir Road",
            "Bedok North Street 2", "Bedok South Road"
        ],
    },
    "Pasir Ris": {
        "postal_ranges": [(510, 519)],
        "streets": [
            "Pasir Ris Drive 1", "Pasir Ris Street 11", "Pasir Ris Way",
            "Pasir Ris Drive 3", "Pasir Ris Street 21"
        ],
    },
}

SG_NAMES = {
    "male": [
        "Wei Ming", "Jun Jie", "Daniel", "Ryan", "Muhammad", "Arjun",
        "Karthik", "Jia Hao", "Kai Wen", "Ethan", "Ahmad", "Hassan",
        "Ravi", "Kumar", "Benjamin", "Marcus", "Zhi Wei", "Yong Sheng",
    ],
    "female": [
        "Xin Yi", "Jia Hui", "Chloe", "Sophia", "Nur", "Aisha",
        "Ananya", "Priya", "Mei Ling", "Wei Ting", "Sarah", "Emma",
        "Fatimah", "Zara", "Kavya", "Divya", "Rachel", "Michelle",
    ],
    "last": [
        "Tan", "Lim", "Lee", "Wong", "Ng", "Goh", "Koh", "Chua",
        "Singh", "Kaur", "Rahman", "Hassan", "Ibrahim", "Ali",
        "Kumar", "Raj", "Chen", "Teo", "Ong", "Yeo", "Chong", "Ang",
    ],
}

SG_PHONE_PREFIX_MOBILE = ["8", "9"]
SG_PHONE_PREFIX_LANDLINE = ["6"]

SG_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)

# -----------------------------
# Exact Street -> Exact Postal
# -----------------------------

def _stable_sg_postal_code(area: str, street: str, postal_ranges: list) -> str:
    """
    Build a stable 6-digit numeric postal code for (area, street), constrained by the area's postal_ranges.
    Uses md5 for stability across runs/py versions.
    """
    h = hashlib.md5(f"SG|{area}|{street}".encode("utf-8")).digest()
    x = int.from_bytes(h, "big")

    # pick which range
    ridx = x % len(postal_ranges)
    lo, hi = postal_ranges[ridx]
    span = hi - lo + 1
    prefix = lo + ((x >> 8) % span)  # 1..999-ish
    suffix = (x >> 16) % 1000        # 000..999
    return f"{prefix:03d}{suffix:03d}"

# Precompute exact mapping used by BOTH generator and validator
SG_STREET_POSTCODES: Dict[str, Dict[str, str]] = {}
for _area, _data in SG_ADMIN.items():
    ranges = _data["postal_ranges"]
    streets = _data["streets"]
    SG_STREET_POSTCODES[_area] = {s: _stable_sg_postal_code(_area, s, ranges) for s in streets}

# Export postal ranges for compatibility
SG_POSTAL_RANGES = {area: data["postal_ranges"] for area, data in SG_ADMIN.items()}

# -----------------------------
# Generators
# -----------------------------

def _generate_sg_phone(rng: random.Random) -> str:
    # Force mobile (8 or 9)
    first_digit = rng.choice(["8", "9"])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+65{first_digit}{rest}"

def _generate_sg_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(SG_NAMES["male"] if gender == "male" else SG_NAMES["female"])
    last = rng.choice(SG_NAMES["last"])
    return f"{first} {last}"

def _generate_sg_dob(rng: random.Random, today: date, min_age: int = 25, max_age: int = 65) -> str:
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"

# -----------------------------
# Validation
# -----------------------------

_HDB_RE = re.compile(r"^Blk\s+(\d{1,3})\s+(.+?)\s+(#\d{2}-\d{3})$")

def _validate_sg_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for SG profiles.
    """
    from datetime import datetime, date as _date
    today = today or _date.today()

    # Rule 1: Full Name - Latin letters + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    if not re.match(r"^[A-Za-z\s]{2,50}$", full_name):
        return False

    # Rule 2: Gender + name match
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False

    parts = full_name.split()
    if len(parts) < 2:
        return False
    last = parts[-1]
    given = " ".join(parts[:-1])

    if last not in SG_NAMES["last"]:
        return False
    if gender == "male" and given not in SG_NAMES["male"]:
        return False
    if gender == "female" and given not in SG_NAMES["female"]:
        return False

    # Rule 3: City (planning area)
    city = str(profile.get("city", "")).strip()
    if city not in SG_ADMIN:
        return False

    # Rule 4: state_or_region optional, but if present must match city
    state = str(profile.get("state_or_region", "")).strip()
    if state and state not in {"", "Unknown", "N/A", "City"} and state != city:
        return False

    area_data = SG_ADMIN[city]

    # Rule 5: Street address - strict HDB format and exact street match
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False

    m = _HDB_RE.match(street_address)
    if not m:
        return False

    blk = int(m.group(1))
    street_name = m.group(2).strip()
    # unit = m.group(3)  # already validated by regex

    if not (1 <= blk <= 999):
        return False

    if street_name not in SG_STREET_POSTCODES[city]:
        return False

    # Rule 6: Postal code - exact mapping + within area ranges invariant
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 6 or not postal_code.isdigit():
        return False

    expected = SG_STREET_POSTCODES[city][street_name]
    if postal_code != expected:
        return False

    prefix_int = int(postal_code[:3])
    if not any(lo <= prefix_int <= hi for lo, hi in area_data["postal_ranges"]):
        return False

    # Rule 7: Phone - +65 + 8 digits, must be mobile (starts with 8/9)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+65"):
        return False

    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    # Require mobile (8 or 9)
    if phone_digits[0] not in ["8", "9"]:
        return False

    # Rule 8: Birthday - ISO, age 18-100
    birthday = str(profile.get("birthday", "")).strip()
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
        if age < 18 or age > 100:
            return False
        if birth_date > today:
            return False
    except Exception:
        return False

    return True

# -----------------------------
# Profile generator
# -----------------------------

def generate_sg_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    if today is None:
        today = SG_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    area = rng.choice(list(SG_ADMIN.keys()))
    street_name = rng.choice(SG_ADMIN[area]["streets"])
    postal_code = SG_STREET_POSTCODES[area][street_name]

    gender = rng.choice(["male", "female"])
    full_name = _generate_sg_name(rng, gender)

    phone = _generate_sg_phone(rng)
    birthday = _generate_sg_dob(rng, today, 25, 65)

    blk = rng.randint(1, 999)
    floor = rng.randint(1, 40)
    unit = rng.randint(1, 999)
    unit_str = f"#{floor:02d}-{unit:03d}"
    street_address = f"Blk {blk} {street_name} {unit_str}"

    profile = {
        "country_iso_code": "SG",
        "country_name": get_country_name("SG"),
        "full_name": full_name,
        "city": area,
        "state_or_region": area,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    if not _validate_sg_profile(profile, today=today):
        raise RuntimeError("SG profile generation failed validation unexpectedly.")

    return profile
