"""
Taiwan (TW) specific data generation logic.
Contains county/city postcode prefixes and TW profile generation.
COUNTRY-ISOLATED GENERATOR - No mixing counties/districts/streets.
90-95% LEGIT - Ensures correct administrative hierarchy.
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import (
    get_country_name,
)

# Taiwan administrative hierarchy (縣市 -> 區 -> 路/街)
# CRITICAL: Streets must belong to district, district must belong to county/city
# Taiwan postcodes: 3-digit prefixes, can be formatted as 3 or 5 digits
TW_ADMIN = {
    "臺北市": {
        "postcode_prefixes": ["100", "103", "104", "105", "106", "108", "110", "111", "112", "114", "115", "116"],
        "districts": {
            "中正區": [
                "忠孝西路", "羅斯福路", "重慶南路", "中山南路", "愛國西路"
            ],
            "大安區": [
                "復興南路", "信義路", "敦化南路", "仁愛路", "安和路"
            ],
            "信義區": [
                "松仁路", "市府路", "信義路", "基隆路", "松高路"
            ],
            "中山區": [
                "南京東路", "民生東路", "長安東路", "松江路"
            ]
        }
    },
    "新北市": {
        "postcode_prefixes": ["220", "221", "231", "235", "242", "243", "244", "247", "248", "251"],
        "districts": {
            "板橋區": [
                "文化路", "中山路", "中正路", "民生路", "新站路"
            ],
            "新莊區": [
                "中正路", "幸福路", "新泰路", "思源路", "化成路"
            ],
            "淡水區": [
                "中正東路", "學府路", "英專路", "中山路", "真理街"
            ],
            "三重區": [
                "重新路", "三和路", "正義北路", "自強路"
            ]
        }
    },
    "臺中市": {
        "postcode_prefixes": ["400", "403", "407", "408", "411", "420", "428"],
        "districts": {
            "西屯區": [
                "臺灣大道", "福星路", "逢甲路", "青海路", "朝富路"
            ],
            "北區": [
                "中清路", "健行路", "學士路", "進化北路", "崇德路"
            ],
            "南屯區": [
                "文心路", "向上路", "大墩路", "公益路"
            ],
            "東區": [
                "復興路", "自由路", "建成路", "振興路"
            ]
        }
    },
    "高雄市": {
        "postcode_prefixes": ["800", "802", "806", "807", "811", "812", "813", "814", "815"],
        "districts": {
            "三民區": [
                "建工路", "九如路", "建國路", "民族路", "十全路"
            ],
            "苓雅區": [
                "三多一路", "中正一路", "四維路", "五福路", "中山路"
            ],
            "前金區": [
                "中正四路", "七賢路", "中華路", "河東路"
            ],
            "新興區": [
                "中山路", "中正路", "五福路", "七賢路"
            ]
        }
    },
    "桃園市": {
        "postcode_prefixes": ["320", "324", "330", "333", "334", "335"],
        "districts": {
            "桃園區": [
                "中正路", "中山路", "復興路", "三民路", "成功路"
            ],
            "中壢區": [
                "中正路", "中山路", "中央路", "元化路", "環北路"
            ]
        }
    },
    "臺南市": {
        "postcode_prefixes": ["700", "701", "702", "704", "708", "710"],
        "districts": {
            "東區": [
                "中華路", "長榮路", "大學路", "勝利路", "東門路"
            ],
            "北區": [
                "成功路", "公園路", "開元路", "和緯路"
            ],
            "中西區": [
                "中正路", "民族路", "民生路", "海安路"
            ]
        }
    }
}

# Taiwan names dataset
# CRITICAL: Names must match gender correctly
# Taiwan names: family (1 character) + given (2 characters) = 3 characters total
TW_NAMES = {
    "family": [
        "陳", "林", "黃", "張", "李", "王", "吳", "劉", "蔡", "楊",
        "許", "鄭", "謝", "洪", "郭", "邱", "曾", "廖", "賴", "周"
    ],
    "male_given": [
        "志明", "建宏", "冠宇", "柏翰", "承翰", "俊傑", "家豪",
        "志偉", "文傑", "志強", "建志", "俊宏", "志豪", "文豪",
        "家銘", "冠廷", "彥廷", "柏均", "承恩", "子翔"
    ],
    "female_given": [
        "怡君", "雅婷", "佳穎", "詩涵", "子晴", "佩珊", "美玲",
        "雅文", "淑芬", "雅玲", "美惠", "淑娟", "雅惠", "靜宜",
        "佳蓉", "思涵", "欣怡", "宜蓁", "婉婷", "詩婷"
    ]
}

# Taiwan mobile phone prefix (after +886)
# Mobile numbers: +8869 + 8 digits
TW_MOBILE_PREFIX = "9"

def _generate_tw_postcode(rng: random.Random, prefix3: str, five_digits: bool = True) -> str:
    """
    Generate Taiwan postcode from 3-digit prefix.
    Can be formatted as 3 digits or 5 digits (3 digits + 2 more digits).
    """
    if five_digits:
        # Make a plausible 5-digit code based on 3-digit prefix
        return prefix3 + f"{rng.randint(0, 99):02d}"
    return prefix3

def _generate_tw_phone(rng: random.Random) -> str:
    """
    Generate Taiwan phone number with +886 and valid mobile format.
    Format: +8869 + 8 digits (mobile)
    """
    # Mobile numbers start with 9 after +886
    # Remaining 8 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    
    return f"+886{TW_MOBILE_PREFIX}{rest}"

def _generate_tw_name(rng: random.Random, gender: str) -> str:
    """
    Generate Taiwan name from dataset, ensuring gender match.
    Format: family (1 character) + given (2 characters) = 3 characters total
    """
    family = rng.choice(TW_NAMES["family"])
    
    if gender.lower() == "male":
        given = rng.choice(TW_NAMES["male_given"])
    else:
        given = rng.choice(TW_NAMES["female_given"])
    
    return family + given

def _validate_tw_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for TW profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Taiwan standards:
    - Full Name: Traditional Chinese characters, 2-5 characters (typically 3: 1 family + 2 given)
    - State: Must use traditional Chinese (臺 not 台), must be in TW_ADMIN
    - District: Must end with 區, must belong to state
    - ZIP Code: 3 or 5 digits, must match state prefix
    - Phone: +8869 + 8 digits (mobile)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Must contain 路/街/大道 and 號, may contain 弄/巷/段
    """
    from datetime import datetime, date
    
    # Rule 1: Full Name - Traditional Chinese, 2-5 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 5:
        return False
    
    # Check if all characters are Chinese (Traditional/Simplified CJK Unified Ideographs)
    if not all('\u4e00' <= char <= '\u9fff' for char in full_name):
        return False
    
    # Rule 2: Name must match Gender (if 3 characters: 1 family + 2 given)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    # For 3-character names (standard Taiwan format), validate family and given names
    if len(full_name) == 3:
        family = full_name[0]
        given = full_name[1:]
        
        if family not in TW_NAMES["family"]:
            return False
        
        if gender == "male":
            if given not in TW_NAMES["male_given"]:
                return False
        elif gender == "female":
            if given not in TW_NAMES["female_given"]:
                return False
    
    # Rule 3: State (County/City) - Must use traditional Chinese, must be in TW_ADMIN
    county_city = str(profile.get("state_or_region", "")).strip()
    if county_city not in TW_ADMIN:
        return False
    
    # Note: TW_ADMIN only contains traditional Chinese (臺 not 台)
    # If simplified Chinese is used, it won't match TW_ADMIN and will be rejected above
    
    # Rule 4: District - Must end with 區, must belong to County/City
    district = str(profile.get("city", "")).strip()
    if not district.endswith("區"):
        return False
    
    if district not in TW_ADMIN[county_city]["districts"]:
        return False
    
    # Rule 5: ZIP Code - Must be 3 or 5 digits
    zip_code = str(profile.get("postal_code", "")).strip()
    if len(zip_code) not in [3, 5] or not zip_code.isdigit():
        return False
    
    # Validate ZIP code prefix matches state
    if len(zip_code) == 5:
        prefix3 = zip_code[:3]
        if prefix3 not in TW_ADMIN[county_city]["postcode_prefixes"]:
            return False
    elif len(zip_code) == 3:
        if zip_code not in TW_ADMIN[county_city]["postcode_prefixes"]:
            return False
    
    # Rule 6: Phone - Must match +8869 + 8 digits (mobile)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+8869"):
        return False
    
    # Extract digits after +8869
    phone_digits = phone[5:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False
    
    # Rule 7: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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
    
    # Rule 8: Street Address - Must contain 路/街/大道 and 號
    street = str(profile.get("street_address", "")).strip()
    if not street:
        return False
    
    # Must contain road pattern (路/街/大道/道)
    road_patterns = ["路", "街", "大道", "道"]
    has_road = any(pattern in street for pattern in road_patterns)
    
    # Must contain 號 (house number marker)
    has_number = "號" in street
    
    if not has_road or not has_number:
        return False
    
    # May contain 弄 (alley), 巷 (lane), 段 (section), 樓 (floor), 室 (room)
    # These are optional but valid
    
    # Rule 9: Street must belong to District
    street_found = False
    for valid_street in TW_ADMIN[county_city]["districts"][district]:
        if valid_street in street:
            street_found = True
            break
    
    if not street_found:
        return False
    
    return True

def _generate_tw_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    """Generate date of birth in YYYY-MM-DD format."""
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)  # Use 28 to avoid month-end issues
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"

def generate_tw_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Generate a complete Taiwan profile following strict administrative hierarchy.
    Flow: 縣市 → 區 → 路/街 → 郵遞區號 → Phone → 姓名
    Uses TW_ADMIN dataset to ensure no mixing of counties/districts/streets.
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)
    max_attempts = 10
    for attempt in range(max_attempts):
        # Step 1: Pick 縣市 (County/City)
        county_city = rng.choice(list(TW_ADMIN.keys()))
        county_data = TW_ADMIN[county_city]
        
        # Step 2: Pick 區 (District) ∈ 縣市
        district = rng.choice(list(county_data["districts"].keys()))
        
        # Step 3: Pick 路/街 (Road/Street) ∈ 區
        road = rng.choice(county_data["districts"][district])
        
        # Step 4: Generate Postcode from prefix (5 digits)
        prefix3 = rng.choice(county_data["postcode_prefixes"])
        zip_code = _generate_tw_postcode(rng, prefix3, five_digits=True)
        
        # Step 5: Pick Gender
        gender = rng.choice(["male", "female"])
        
        # Step 6: Pick Name ∈ Gender (from TW_NAMES dataset)
        full_name = _generate_tw_name(rng, gender)
        
        # Step 7: Generate Phone (+8869 with 8 digits)
        phone = _generate_tw_phone(rng)
        
        # Step 8: Pick DOB (age 25-65)
        birthday = _generate_tw_dob(rng, 25, 65)
        
        # Build Taiwan-style address: XX號 + 路 + optional 段/巷/弄
        no = rng.randint(1, 999)
        section = rng.choice([None, "一段", "二段", "三段"])
        lane = rng.choice([None, f"{rng.randint(1, 300)}巷"])
        alley = rng.choice([None, f"{rng.randint(1, 80)}弄"])
        
        parts = [road]
        if section:
            parts.append(section)
        if lane:
            parts.append(lane)
        if alley:
            parts.append(alley)
        
        street_address = "".join(parts) + f"{no}號"
        
        profile = {
            "country_iso_code": "TW",
            "country_name": get_country_name("TW"),
            "full_name": full_name,
            "city": district,  # 區 is stored in "city" field
            "state_or_region": county_city,  # 縣市
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": zip_code,
        }
        
        # Step 9: Validate profile (auto-reject if fails)
        if _validate_tw_profile(profile):
            return profile
    
    # If all attempts failed validation (shouldn't happen with correct data)
    # Return a fallback profile (but this should be rare)
    county_city = rng.choice(list(TW_ADMIN.keys()))
    county_data = TW_ADMIN[county_city]
    district = rng.choice(list(county_data["districts"].keys()))
    road = rng.choice(county_data["districts"][district])
    prefix3 = rng.choice(county_data["postcode_prefixes"])
    
    return {
        "country_iso_code": "TW",
        "country_name": get_country_name("TW"),
        "full_name": _generate_tw_name(rng, "male"),
        "city": district,
        "state_or_region": county_city,
        "gender": "male",
        "birthday": _generate_tw_dob(rng, 25, 65),
        "phone": _generate_tw_phone(rng),
        "street_address": f"{road}{rng.randint(1, 999)}號",
        "postal_code": _generate_tw_postcode(rng, prefix3, five_digits=True),
    }

# Export postcode prefixes for compatibility
TW_POSTCODE_PREFIXES = {
    county_city: data["postcode_prefixes"]
    for county_city, data in TW_ADMIN.items()
}

