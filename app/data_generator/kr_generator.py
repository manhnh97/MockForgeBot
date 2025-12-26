"""
South Korea (KR) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing provinces/cities/streets)
- City/Street -> exact 5-digit ZIP (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
- Phone: Mobile format +8210 + 8 digits (international format, no extra 0 after +82)
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name


# Province -> City/District -> Street -> Exact ZIP (5 digits)
# NOTE: ZIPs here are plausible samples for testing (not guaranteed street-level).
KR_ADMIN: Dict[str, Dict[str, Any]] = {
    "서울특별시": {
        "cities": {
            "강남구": {
                "강남대로": 6134,
                "테헤란로": 6151,
                "선릉로": 6199,
                "역삼로": 6221,
            },
            "마포구": {
                "양화로": 4036,
                "홍익로": 4039,
                "합정로": 4043,
                "상암로": 3926,
            },
            "종로구": {
                "종로": 3154,
                "사직로": 3025,
                "세종대로": 3172,
                "인사동길": 3163,
            },
            "강동구": {
                "천호대로": 5312,
                "상일로": 5279,
                "고덕로": 5221,
            },
            "송파구": {
                "올림픽대로": 5544,
                "잠실로": 5510,
                "문정로": 5854,
            },
        }
    },
    "경기도": {
        "cities": {
            "수원시": {
                "권선로": 16643,
                "매산로": 16455,
                "영통로": 16703,
                "팔달로": 16261,
            },
            "성남시": {
                "분당로": 13524,
                "서현로": 13591,
                "정자로": 13609,
                "판교로": 13488,
            },
            "고양시": {
                "일산로": 10380,
                "화정로": 10497,
                "마두로": 10412,
            },
            "용인시": {
                "기흥로": 16977,
                "처인로": 17117,
                "동백로": 17010,
            },
            "부천시": {
                "소사로": 14711,
                "원미로": 14552,
                "상동로": 14616,
            },
        }
    },
    "부산광역시": {
        "cities": {
            "해운대구": {
                "해운대해변로": 48094,
                "중동로": 48105,
                "좌동로": 48086,
            },
            "사하구": {
                "낙동대로": 49324,
                "다대로": 49518,
                "장림로": 49466,
            },
            "수영구": {
                "광안해변로": 48303,
                "수영로": 48298,
                "민락로": 48262,
            },
        }
    },
    "인천광역시": {
        "cities": {
            "남동구": {
                "소래로": 21655,
                "논현로": 21673,
                "구월로": 21564,
            },
            "연수구": {
                "송도로": 21999,
                "인천타워대로": 22003,
                "컨벤시아대로": 21998,
            },
        }
    },
    "제주특별자치도": {
        "cities": {
            "제주시": {
                "연오로": 63149,
                "일주동로": 63309,
                "노형로": 63099,
            },
            "서귀포시": {
                "중앙로": 63592,
                "천지로": 63596,
                "성산로": 63638,
            },
        }
    },
}


KR_NAMES = {
    "male": [
        "영호", "동현", "민수", "재훈", "상훈", "준호", "성호", "지훈", "현우", "준서",
        "도현", "시우", "건우", "우진", "민준", "서준", "지호", "준영", "현준", "윤호"
    ],
    "female": [
        "지은", "수진", "미영", "지영", "은지", "혜진", "서연", "민지", "서현", "지원",
        "예진", "지우", "서윤", "채원", "지유", "수아", "하은", "지안", "소율", "예은"
    ],
    "last": [
        "김", "이", "박", "최", "정", "안", "조", "강", "윤", "장",
        "임", "한", "오", "서", "신", "권", "황", "송", "류", "고"
    ]
}

KR_MOBILE_PREFIX = "10"  # Mobile prefix (010 in domestic, 10 in international +82 format)


def _format_kr_zip(zip5: int) -> str:
    return f"{zip5:05d}"


def _generate_kr_phone(rng: random.Random) -> str:
    """
    Generate Korea mobile phone number: +8210 + 8 digits
    Mobile Korea format: +8210xxxxxxxx (no extra 0 after +82)
    Domestic format: 010-xxxx-xxxx
    International format: +8210xxxxxxxx
    """
    suffix = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+82{KR_MOBILE_PREFIX}{suffix}"


def _generate_kr_name(rng: random.Random, gender: str) -> str:
    last_name = rng.choice(KR_NAMES["last"])
    if gender.lower() == "male":
        first_name = rng.choice(KR_NAMES["male"])
    else:
        first_name = rng.choice(KR_NAMES["female"])
    # Korean format: no space (LastName+FirstName)
    return f"{last_name}{first_name}"


def _generate_kr_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    """
    Generate Korean date of birth.
    Extended range to include older users (up to 65 years old, ~1970s birth year).
    """
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_street_from_address(street_address: str) -> str:
    """
    Enforced address format:
      "{street_name} {building_no}"
    So we parse the first token as street_name (EXACT).
    """
    if not street_address:
        return ""
    return street_address.strip().split(" ", 1)[0].strip()


def _validate_kr_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for KR profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on South Korea standards:
    - Full Name: Hangul (Unicode \uAC00-\uD7AF), 2-5 characters
    - Province: Must be in KR_ADMIN (Korea uses "Province" / "Metropolitan City" not "State")
    - City/District: Must belong to province, may have 구 (gu) suffix
    - Postal Code: 5 digits, must match street exactly
    - Phone: Mobile +8210 + 8 digits (no extra 0 after +82)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + building number format (로/길 suffix)
    """
    from datetime import datetime, date
    
    # Rule 1: Full Name - Hangul Unicode range, 2-5 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 5:
        return False
    
    # Check if all characters are Hangul (Korean syllables: \uAC00-\uD7AF)
    if not all('\uAC00' <= char <= '\uD7AF' for char in full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    # Korean names: LastName + FirstName (no space)
    # Validate by checking if name ends with a valid first name from dataset
    if gender == "male":
        if not any(full_name.endswith(fn) for fn in KR_NAMES["male"]):
            return False
    elif gender == "female":
        if not any(full_name.endswith(fn) for fn in KR_NAMES["female"]):
            return False
    
    # Rule 3: Province exists - Korea uses "Province" / "Metropolitan City" not "State"
    province = str(profile.get("state_or_region", "")).strip()
    if province not in KR_ADMIN:
        return False
    
    # Rule 4: City/District exists in province
    city = str(profile.get("city", "")).strip()
    if city not in KR_ADMIN[province]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 5 digits
    zip_code = str(profile.get("postal_code", "")).strip()
    if not re.match(r"^\d{5}$", zip_code):
        return False
    
    # Rule 6: Street must belong to city (EXACT)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    street_name = _extract_street_from_address(street_address)
    city_streets: Dict[str, int] = KR_ADMIN[province]["cities"][city]
    if street_name not in city_streets:
        return False
    
    # Rule 7: ZIP must match EXACT street ZIP
    expected_zip = _format_kr_zip(city_streets[street_name])
    if zip_code != expected_zip:
        return False
    
    # Rule 8: Phone - Must be +8210 + 8 digits (mobile format)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+82"):
        return False
    
    # Extract digits after +82
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Mobile format: +8210 + 8 digits (no extra 0 after +82)
    # Should be exactly 10 digits after +82, starting with 10
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Must start with 10 (mobile prefix)
    if phone_digits[:2] != "10":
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


def generate_kr_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - Always passes _validate_kr_profile
    """
    rng = random.Random(seed)

    province = rng.choice(list(KR_ADMIN.keys()))
    city = rng.choice(list(KR_ADMIN[province]["cities"].keys()))
    street = rng.choice(list(KR_ADMIN[province]["cities"][city].keys()))

    zip_code = _format_kr_zip(KR_ADMIN[province]["cities"][city][street])

    gender = rng.choice(["male", "female"])
    full_name = _generate_kr_name(rng, gender)
    phone = _generate_kr_phone(rng)
    birthday = _generate_kr_dob(rng, 25, 65)

    building_no = rng.randint(1, 999)
    street_address = f"{street} {building_no}"

    profile = {
        "country_iso_code": "KR",
        "country_name": get_country_name("KR"),
        "full_name": full_name,
        "city": city,
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": zip_code,
    }

    if not _validate_kr_profile(profile):
        raise RuntimeError("KR profile generation failed validation unexpectedly.")

    return profile


# Export ranges for compatibility (computed from exact ZIPs)
KR_ZIP_RANGES = {
    prov: [
        (
            min(z for city_map in prov_data["cities"].values() for z in city_map.values()),
            max(z for city_map in prov_data["cities"].values() for z in city_map.values()),
        )
    ]
    for prov, prov_data in KR_ADMIN.items()
}
