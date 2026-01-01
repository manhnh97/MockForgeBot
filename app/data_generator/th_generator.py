"""
Thailand (TH) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> exact postal code (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Thailand administrative hierarchy (Province -> City -> Streets with specific postal codes)
# Thailand postal codes: 5 digits
TH_ADMIN: Dict[str, Dict[str, Any]] = {
    "Bangkok": {
        "postcode_ranges": [(10000, 10999)],
        "cities": {
            "Bangkok": {
                "Sukhumvit Road": 10110,
                "Silom Road": 10500,
                "Ratchadamri Road": 10330,
                "Phetchaburi Road": 10400,
                "Rama IV Road": 10500,
            },
        },
    },
    "Chiang Mai": {
        "postcode_ranges": [(50000, 50999)],
        "cities": {
            "Chiang Mai": {
                "Tha Pae Road": 50100,
                "Nimmanhaemin Road": 50200,
                "Charoen Prathet Road": 50100,
            },
        },
    },
    "Phuket": {
        "postcode_ranges": [(83000, 83999)],
        "cities": {
            "Phuket": {
                "Patong Beach Road": 83150,
                "Rat-U-Thit Road": 83150,
                "Bangla Road": 83150,
            },
        },
    },
    # NOTE: Pattaya is modeled as a "province" here to keep your existing hierarchy stable.
    "Pattaya": {
        "postcode_ranges": [(20000, 20999)],
        "cities": {
            "Pattaya": {
                "Beach Road": 20150,
                "Walking Street": 20150,
                "Second Road": 20150,
            },
        },
    },
}

# Thai names dataset
TH_NAMES = {
    "male": [
        "สมชาย", "วิชัย", "ประเสริฐ", "สุรชัย", "สมศักดิ์", "วรวิทย์", "ธนพล",
        "กิตติ", "ณัฐพล", "ธีรพงศ์", "พงศ์เทพ", "อรรถพล", "ชาญชัย", "วิศวะ",
        "ปิยะ", "ธนกฤต", "ภูวดล", "อานนท์", "กฤษณะ", "ณัฐวุฒิ",
    ],
    "female": [
        "สมหญิง", "วรรณา", "สุภาพ", "นงเยาว์", "กัญญา", "ปิยะมาศ", "ศิริพร",
        "อัจฉรา", "วิไล", "รัตนา", "สุดา", "มาลี", "จันทร์เพ็ญ", "ประภา",
        "อรทัย", "นภัสสร", "ปวีณา", "สุชาดา", "อารียา", "กมลชนก",
    ],
    "last": [
        "สุนทร", "วิเศษ", "ประเสริฐ", "ทองดี", "ศรีสุข", "วัฒนา", "เจริญ",
        "สมบูรณ์", "สุขสวัสดิ์", "รุ่งเรือง", "มงคล", "เกษม", "สุขใจ", "เจริญสุข",
        "ประจักษ์", "ศรีนวล", "ทองคำ", "แสงทอง", "สุขสม", "รุ่งโรจน์",
    ],
}

# Thailand mobile phone prefixes (after +66): 9 digits total, first digit usually 8 or 9
TH_MOBILE_PREFIX = ["8", "9"]

# Determinism anchor for seeded runs
TH_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_th_phone(rng: random.Random) -> str:
    """Generate Thailand phone number: +66 + 9 digits (mobile starts with 8 or 9)."""
    mobile_digit = rng.choice(TH_MOBILE_PREFIX)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+66{mobile_digit}{rest}"


def _generate_th_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(TH_NAMES["male"] if gender == "male" else TH_NAMES["female"])
    last = rng.choice(TH_NAMES["last"])
    return f"{first} {last}"


def _generate_th_dob(
    rng: random.Random,
    today: date,
    min_age: int = 25,
    max_age: int = 65
) -> str:
    birth_year = today.year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _postcode_in_province_range(province_data: Dict[str, Any], postcode: int) -> bool:
    for lo, hi in province_data.get("postcode_ranges", []):
        if lo <= postcode <= hi:
            return True
    return False


def _validate_th_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    import re
    from datetime import datetime, date as _date

    today = today or _date.today()

    # Province exists
    province = str(profile.get("state_or_region", "")).strip()
    if province not in TH_ADMIN:
        return False
    province_data = TH_ADMIN[province]

    # City exists in province
    city = str(profile.get("city", "")).strip()
    if city not in province_data["cities"]:
        return False
    city_data = province_data["cities"][city]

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

    # Postal code format + exact street mapping + in-province range
    postcode_str = str(profile.get("postal_code", "")).strip()
    if len(postcode_str) != 5 or not postcode_str.isdigit():
        return False
    postcode_int = int(postcode_str)

    expected_postcode = int(city_data[street_name])
    if postcode_int != expected_postcode:
        return False

    if not _postcode_in_province_range(province_data, postcode_int):
        return False

    # Phone: +66 + 9 digits, first digit 8 or 9
    phone = str(profile.get("phone", "")).replace(" ", "").replace("-", "")
    if not phone.startswith("+66"):
        return False
    digits = phone[3:]
    if len(digits) != 9 or not digits.isdigit():
        return False
    if digits[0] not in TH_MOBILE_PREFIX:
        return False

    # Gender + first name check
    gender = str(profile.get("gender", "")).lower().strip()
    full_name = str(profile.get("full_name", "")).strip()
    if gender not in {"male", "female"}:
        return False

    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    first = name_parts[0]
    if gender == "male" and first not in TH_NAMES["male"]:
        return False
    if gender == "female" and first not in TH_NAMES["female"]:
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


def generate_th_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100% (time-stable via anchor)
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    if today is None:
        today = TH_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    province = rng.choice(list(TH_ADMIN.keys()))
    province_data = TH_ADMIN[province]

    city = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    postcode = f"{int(city_data[street_name]):05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_th_name(rng, gender)

    phone = _generate_th_phone(rng)
    birthday = _generate_th_dob(rng, today, 25, 65)

    street_number = rng.randint(1, 999)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "TH",
        "country_name": get_country_name("TH"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_th_profile(profile, today=today):
        raise RuntimeError("TH profile generation failed validation unexpectedly.")

    return profile


# Export postal code ranges for compatibility
TH_POSTCODE_RANGES = {province: data["postcode_ranges"] for province, data in TH_ADMIN.items()}
