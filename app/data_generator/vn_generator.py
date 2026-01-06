"""
Vietnam-specific data generation logic.
Contains province postal code ranges and VN profile generation.
COUNTRY-ISOLATED GENERATOR - No mixing provinces/districts/streets.

Notes:
- Vietnam mobile numbers (international/E.164): +84 + (mobile prefix without leading 0) + 7 digits.
  Example: domestic 090xxxxxxx -> international +8490xxxxxxx
- Vietnam postal codes are commonly represented as 6 digits in many systems.
  This module uses coarse 6-digit ranges per province for plausibility (not exact district codes).
"""
import random
import re
from typing import Dict, Any, Tuple, Optional
from datetime import date

from .base import get_country_name, _generate_dob, get_deterministic_today

# -----------------------------
# Admin hierarchy (Province -> District -> Streets)
# -----------------------------
VN_ADMIN: Dict[str, Dict[str, Any]] = {
    "Hà Nội": {
        # Coarse 6-digit range (not exact district-level codes)
        "zip_range": (100000, 140000),
        "districts": {
            "Hoàn Kiếm": ["Tràng Tiền", "Hàng Gai", "Hàng Bông", "Hàng Đào", "Hàng Trống", "Hàng Buồm"],
            "Ba Đình": ["Kim Mã", "Nguyễn Chí Thanh", "Điện Biên Phủ", "Hoàng Diệu"],
            "Đống Đa": ["Láng", "Tây Sơn", "Giải Phóng", "Lê Duẩn"],
            "Hai Bà Trưng": ["Bạch Mai", "Minh Khai", "Trần Phú", "Lê Đại Hành"],
        },
    },
    "Hồ Chí Minh": {
        "zip_range": (700000, 750000),
        "districts": {
            "Quận 1": ["Nguyễn Huệ", "Lê Lợi", "Đồng Khởi", "Pasteur"],
            "Quận 3": ["Võ Văn Tần", "Nguyễn Đình Chiểu", "Lý Chính Thắng"],
            "Quận 5": ["Châu Văn Liêm", "Hải Thượng Lãn Ông", "An Dương Vương"],
            "Bình Thạnh": ["Xô Viết Nghệ Tĩnh", "Điện Biên Phủ", "Bạch Đằng"],
        },
    },
    "Đà Nẵng": {
        "zip_range": (550000, 560000),
        "districts": {
            "Hải Châu": ["Trần Phú", "Lê Duẩn", "Bạch Đằng", "Nguyễn Văn Linh"],
            "Thanh Khê": ["Tôn Đức Thắng", "Điện Biên Phủ", "Lê Đình Lý"],
            "Sơn Trà": ["Võ Nguyên Giáp", "Hoàng Sa", "Trường Sa"],
        },
    },
    "Bến Tre": {
        "zip_range": (860000, 870000),
        "districts": {
            "TP Bến Tre": ["Đồng Khởi", "Nguyễn Huệ", "Trần Hưng Đạo", "Nguyễn Đình Chiểu"],
            "Châu Thành": ["Quốc lộ 60", "Đường tỉnh 885", "Nguyễn Thị Định"],
            "Ba Tri": ["Quốc lộ 57", "Đường Hùng Vương", "Đường Lê Lợi"],
        },
    },
    "Đắk Lắk": {
        "zip_range": (630000, 640000),
        "districts": {
            "Buôn Ma Thuột": ["Nguyễn Tất Thành", "Lê Duẩn", "Y Wang", "Phan Chu Trinh"],
            "Cư M'gar": ["Quốc lộ 14", "Đường Hùng Vương"],
            "Ea H'leo": ["Quốc lộ 14", "Đường trung tâm"],
        },
    },
    "Hưng Yên": {
        "zip_range": (160000, 170000),
        "districts": {
            "TP Hưng Yên": ["Minh Khai", "Bãi Sậy", "Lương Thế Vinh", "Trần Hưng Đạo"],
            "Văn Lâm": ["Quốc lộ 5", "Đường tỉnh 379"],
            "Mỹ Hào": ["Quốc lộ 5", "Đường Hùng Vương"],
        },
    },
    "Kiên Giang": {
        "zip_range": (910000, 920000),
        "districts": {
            "Rạch Giá": ["Nguyễn Trung Trực", "Nguyễn Du", "Trần Hưng Đạo", "Mạc Cửu"],
            "Hà Tiên": ["Mạc Thiên Tích", "Đông Hồ", "Phạm Ngũ Lão"],
            "Phú Quốc": ["Trần Hưng Đạo", "30 Tháng 4", "Nguyễn Trung Trực"],
        },
    },
    "Cần Thơ": {
        "zip_range": (940000, 950000),
        "districts": {
            "Ninh Kiều": ["Hòa Bình", "Nguyễn Thái Học", "Trần Hưng Đạo", "Mậu Thân"],
            "Bình Thủy": ["Bùi Hữu Nghĩa", "Lê Hồng Phong"],
            "Cái Răng": ["Quốc lộ 91", "Đường 30 Tháng 4"],
        },
    },
}

# -----------------------------
# Names (comprehensive Vietnamese name dataset)
# -----------------------------
# CRITICAL: Avoid titles/honorifics inside names; output format is "Last Given"
# Extended dataset for >=9/10 anti-fake naturalness score
VN_NAMES: Dict[str, list] = {
    "male": [
        # Popular modern names
        "Tuấn", "Thành", "Hùng", "Minh", "Dũng", "Nam", "Quang", "Huy", "Đức", "Long",
        "Phong", "Khoa", "Bảo", "Khôi", "Việt", "Hoàng", "Sơn", "Tùng", "Linh", "Anh",
        # Traditional and classic names
        "Hiếu", "Trung", "Cường", "Hải", "Đạt", "Kiên", "Nghĩa", "Nhân", "Tài", "Trọng",
        "Vinh", "Phúc", "Lộc", "Thắng", "Hòa", "Bình", "An", "Toàn", "Hưng", "Phát",
        # Additional popular names
        "Tiến", "Khang", "Đăng", "Công", "Thanh", "Quốc", "Khánh", "Lâm", "Thiện", "Duy",
        "Nhật", "Trí", "Tâm", "Hiển", "Thuận", "Vượng", "Sang", "Thịnh", "Phương", "Ngọc"
    ],
    "female": [
        # Popular modern names
        "Yến", "Duyên", "Lan", "Hương", "Mai", "Linh", "Hoa", "Nga", "Thảo", "Trang",
        "Phương", "Vy", "My", "Uyên", "Quỳnh", "Ngọc", "Hạnh", "Tâm", "Diệu", "Anh",
        # Traditional and classic names
        "Hà", "Hiền", "Hồng", "Huệ", "Loan", "Ly", "Ngân", "Nhung", "Thu", "Thủy",
        "Vân", "Xuân", "Yên", "Ánh", "Bích", "Châu", "Cúc", "Đào", "Giang", "Kim",
        # Additional popular names
        "Thanh", "Trâm", "Trinh", "Tuyết", "Như", "Nhi", "Khánh", "Thùy", "Hằng", "Hoài",
        "Minh", "Nhã", "Oanh", "Phượng", "Sen", "Thúy", "Trà", "Tuyền", "Vui", "Yến Vi"
    ],
    "last": [
        # Most common Vietnamese surnames (top 30+)
        "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ",
        "Hồ", "Ngô", "Dương", "Lý", "Trương", "Vương", "Đinh", "Đào", "Tạ", "Phan",
        "Huỳnh", "Mai", "Trịnh", "Lương", "Tô", "Chu", "Cao", "Lại", "Hà", "Đoàn",
        "Quách", "Tăng", "Từ", "Thái", "Kiều", "La", "Mạc", "Nghiêm", "Ông", "Sử"
    ],
}

# -----------------------------
# Phone prefixes (international format, after +84)
# Domestic mobile heads like 032..039 become +8432..+8439 (drop leading 0)
# We'll store as international heads (2 digits for most mobile ranges)
# NOTE: This is a supported prefixes subset for synthetic generation.
# Real-world Vietnam may have additional mobile prefixes not listed here.
# -----------------------------
VN_MOBILE_PREFIX_INTL = [
    # Viettel: 32–39
    "32", "33", "34", "35", "36", "37", "38", "39",
    # MobiFone: 70, 76–79
    "70", "76", "77", "78", "79",
    # VinaPhone: 81–85
    "81", "82", "83", "84", "85",
    # Others / legacy: 86, 90–99, 91–94, 96–98, etc.
    "86",
    "90", "91", "92", "93", "94", "96", "97", "98", "99",
]

# Honorifics to block ONLY when used as leading token (not as a given name like "Anh")
# Pattern uses ^ anchor and IGNORECASE, so we can use .match() directly
_LEADING_HONORIFIC_RE = re.compile(r"^(bác|chị|anh|chú|cô|dì|ông|bà|em|cháu)\b", re.IGNORECASE)

def _generate_vn_name(rng: random.Random, gender: str) -> str:
    """Generate Vietnamese name from dataset (Last + Given)."""
    given = rng.choice(VN_NAMES["male"] if gender.lower() == "male" else VN_NAMES["female"])
    last = rng.choice(VN_NAMES["last"])
    return f"{last} {given}"

def _generate_vn_phone(rng: random.Random) -> str:
    """
    Generate Vietnam phone number in international format:
    +84 + <2-digit mobile head> + 7 digits  => 9 digits after +84.
    Example: +84 90 1234567  (no domestic leading 0)
    """
    head = rng.choice(VN_MOBILE_PREFIX_INTL)
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+84{head}{rest}"


def _validate_vn_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for VN profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Note: VN postal codes are often optional in real systems.
    This validator accepts:
    - 6-digit postal codes (common representation)
    - Empty string or "000000" (many VN systems don't require postal codes)
    """
    # Rule 1: Province must exist
    province = str(profile.get("state_or_region", "")).strip()
    if province not in VN_ADMIN:
        return False

    # Rule 2: District must belong to province
    district = str(profile.get("city", "")).strip()
    if district not in VN_ADMIN[province]["districts"]:
        return False

    # Rule 3: Postal code validation (flexible for VN reality)
    postal = str(profile.get("postal_code", "")).strip()
    # Accept: empty, "000000", or valid 6-digit code within province range
    if postal:
        if postal == "000000":
            pass  # Accept placeholder
        elif len(postal) != 6 or not postal.isdigit():
            return False
        else:
            # Sanity check: postal code must be within province range
            zip_min, zip_max = VN_ADMIN[province]["zip_range"]
            postal_int = int(postal)
            if not (zip_min <= postal_int <= zip_max):
                return False
    # Empty postal code is also acceptable (many VN systems don't require it)

    # Rule 4: Street must belong to selected district (strict exact match)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False

    valid_streets = VN_ADMIN[province]["districts"][district]
    # Extract street token after "Đường " or "Phố " for exact match
    # Generator format: "Số <n>, Đường <token>"
    street_token_match = re.search(r"(?:Đường|Phố)\s+([^,\s]+(?:\s+[^,\s]+)*)", street_address, re.IGNORECASE)
    if street_token_match:
        extracted_token = street_token_match.group(1).strip()
        # Exact match (case-insensitive) with valid streets
        if not any(extracted_token.lower() == v.lower() for v in valid_streets):
            return False
    else:
        # Fallback: if pattern doesn't match, check substring (for backward compatibility)
        # but prefer exact match when possible
        if not any(v.lower() in street_address.lower() for v in valid_streets):
            return False

    # Rule 5: Name must not start with honorific tokens
    full_name = str(profile.get("full_name", "")).strip()
    if not full_name or len(full_name) < 2:
        return False
    # Use .match() since pattern has ^ anchor and IGNORECASE flag
    if _LEADING_HONORIFIC_RE.match(full_name):
        return False

    # Rule 6: Phone must be +84 + 9 digits, and mobile head allowed
    phone = str(profile.get("phone", "")).replace(" ", "").replace("-", "")
    if not phone.startswith("+84"):
        return False
    digits = phone[3:]
    if len(digits) != 9 or not digits.isdigit():
        return False
    head = digits[:2]
    if head not in VN_MOBILE_PREFIX_INTL:
        return False

    return True

def generate_vn_profile(seed: Optional[int] = None, include_postal_code: bool = True, reference_year: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a complete Vietnam profile following strict administrative hierarchy.
    Flow: Province -> District -> Street -> ZIP -> Phone -> Name

    Args:
        seed: Optional seed for deterministic generation
        include_postal_code: If True, generates 6-digit postal code.
                           If False, uses empty string (many VN systems don't require postal codes).
                           Default: True for backward compatibility.
        reference_year: Reference year for age calculation (default: BASE_YEAR=2024 for deterministic output).
                       When None, uses BASE_YEAR to ensure same seed produces same DOB regardless of when code runs.

    Deterministic generation:
    - Same seed + reference_year => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won\'t drift)
    today = get_deterministic_today(seed)

    max_attempts = 10
    for _ in range(max_attempts):
        province = rng.choice(list(VN_ADMIN.keys()))
        province_data = VN_ADMIN[province]

        district = rng.choice(list(province_data["districts"].keys()))
        street_token = rng.choice(province_data["districts"][district])

        # Generate postal code based on preference
        if include_postal_code:
            zip_min, zip_max = province_data["zip_range"]
            postal_code = f"{rng.randint(zip_min, zip_max):06d}"
        else:
            # Many VN systems don't require postal codes - use empty string
            postal_code = ""

        gender = rng.choice(["male", "female"])
        full_name = _generate_vn_name(rng, gender)

        phone = _generate_vn_phone(rng)
        birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)

        street_number = rng.randint(1, 999)
        # Common VN style: "Số <n> <Đường/Phố> <name>"
        street_address = f"Số {street_number}, Đường {street_token}"

        profile = {
            "country_iso_code": "VN",
            "country_name": get_country_name("VN"),
            "full_name": full_name,
            "city": district,              # District
            "state_or_region": province,   # Province
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postal_code,
        }

        if _validate_vn_profile(profile):
            return profile

    # Fallback (should be rare)
    province = rng.choice(list(VN_ADMIN.keys()))
    province_data = VN_ADMIN[province]
    district = rng.choice(list(province_data["districts"].keys()))
    street_token = rng.choice(province_data["districts"][district])
    
    # Generate postal code based on preference
    if include_postal_code:
        zip_min, zip_max = province_data["zip_range"]
        postal_code = f"{rng.randint(zip_min, zip_max):06d}"
    else:
        postal_code = ""

    return {
        "country_iso_code": "VN",
        "country_name": get_country_name("VN"),
        "full_name": _generate_vn_name(rng, "male"),
        "city": district,
        "state_or_region": province,
        "gender": "male",
        "birthday": _generate_dob(rng, min_age=25, max_age=65, reference_date=today),
        "phone": _generate_vn_phone(rng),
        "street_address": f"Số {rng.randint(1, 999)}, Đường {street_token}",
        "postal_code": postal_code,
    }

# Export postal ranges for compatibility
VN_PROVINCE_POSTAL_RANGES: Dict[str, Tuple[Tuple[int, int], ...]] = {
    province: (data["zip_range"],)
    for province, data in VN_ADMIN.items()
}
