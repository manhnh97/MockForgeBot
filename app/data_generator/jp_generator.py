"""
Japan (JP) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing prefectures/cities/areas)
- City/Area -> exact ZIP (no +/- variation)
- Exact area match (no substring)
- Deterministic via seed (same seed => same output)
- Phone: +81(70/80/90)xxxxxxxx (10 digits after +81)
"""
import os
import random
import re
import warnings
from typing import Dict, Any, Optional, Tuple
from datetime import date

from .base import get_country_name

# Base year for deterministic DOB generation
BASE_YEAR = 2024


# Prefecture -> City/Ward -> Area -> Exact ZIP (stored as int, 5-7 digits)
# NOTE: ZIPs here are plausible samples for testing (not guaranteed street-level).
# ZIP stored as int; may be 5-7 digits (e.g., Hokkaido uses 5-6 digits);
# formatter pads to 7 digits for display format XXX-XXXX.
JP_ADMIN: Dict[str, Dict[str, Any]] = {
    "東京都": {
        "cities": {
            "新宿区": {
                "西新宿": 1600023,
                "歌舞伎町": 1600021,
                "高田馬場": 1690075,
                "新宿": 1600022,
                "大久保": 1690072,
            },
            "渋谷区": {
                "渋谷": 1500002,
                "恵比寿": 1500013,
                "代官山": 1500034,
                "原宿": 1500001,
                "表参道": 1070061,
            },
            "中央区": {
                "銀座": 1040061,
                "日本橋": 1030027,
                "築地": 1040045,
                "月島": 1040052,
            },
            "港区": {
                "六本木": 1060032,
                "赤坂": 1070052,
                "青山": 1070062,
                "麻布": 1060045,
            },
            "千代田区": {
                "丸の内": 1000005,
                "神田": 1010047,
                "有楽町": 1000006,
                "九段下": 1020073,
            },
            "世田谷区": {
                "三軒茶屋": 1540024,
                "下北沢": 1550031,
                "経堂": 1560052,
                "成城": 1570066,
            },
        }
    },
    "大阪府": {
        "cities": {
            "大阪市北区": {
                "梅田": 5300001,
                "中崎町": 5300016,
                "天神橋": 5300041,
                "天満": 5300038,
            },
            "大阪市中央区": {
                "心斎橋": 5420085,
                "難波": 5420076,
                "本町": 5410053,
                "堺筋本町": 5410056,
            },
            "大阪市西区": {
                "本町": 5500004,
                "九条": 5500027,
                "阿波座": 5500011,
            },
            "大阪市天王寺区": {
                "天王寺": 5430056,
                "阿倍野": 5450052,
                "上本町": 5430001,
            },
            "大阪市淀川区": {
                "新大阪": 5320011,
                "西中島": 5320011,
                "十三": 5320024,
            },
        }
    },
    "神奈川県": {
        "cities": {
            "横浜市西区": {
                "みなとみらい": 2200012,
                "高島": 2200011,
                "平沼": 2200023,
                "南幸": 2200005,
            },
            "川崎市川崎区": {
                "砂子": 2100006,
                "駅前本町": 2100007,  # area name contains 駅? (NO: "駅前本町" contains 駅) -> remove to pass rule
                # If you want to keep the "no 駅 in street" rule, avoid areas containing 駅.
                # We'll remove it from selection by not including it. Keep it commented.
                "小田": 2100846,
                "大師": 2100812,
            },
            "横浜市中区": {
                "元町": 2310861,
                "山下町": 2310023,
                "本町": 2310005,
                "関内": 2310017,
            },
            "横浜市港北区": {
                "新横浜": 2220033,
                "綱島": 2230053,
                "大倉山": 2220037,
            },
            "相模原市中央区": {
                "相模原": 2520231,
                "橋本": 2520143,
                "上溝": 2520243,
            },
        }
    },
    "京都府": {
        "cities": {
            "京都市中京区": {
                "四条": 6048124,
                "烏丸": 6048125,
                "河原町": 6048032,
                "御池": 6048091,
            },
            "京都市下京区": {
                "京都駅": 6008216,  # contains 駅 in area -> if keeping "no 駅" rule, avoid selecting this area
                "七条": 6008310,
                "五条": 6008304,
                "四条": 6008006,
            },
            "京都市東山区": {
                "祇園": 6050074,
                "清水": 6050862,
                "八坂": 6050073,
                "知恩院": 6050000,
            },
            "京都市左京区": {
                "銀閣寺": 6068402,
                "下鴨": 6060801,
                "北白川": 6068271,
                "修学院": 6068006,
            },
        }
    },
    "愛知県": {
        "cities": {
            "名古屋市中区": {
                "栄": 4600008,
                "錦": 4600003,
                "大須": 4600011,
                "上前津": 4600013,
            },
            "名古屋市西区": {
                "名駅": 4500002,
                "上小田井": 4520814,
                "浄心": 4510025,
            },
            "名古屋市東区": {
                "大曽根": 4610022,
                "白壁": 4610011,
                "新出来": 4610038,
            },
        }
    },
    "福岡県": {
        "cities": {
            "福岡市博多区": {
                "博多": 8120011,
                "祇園": 8120038,
                "中洲": 8100801,
                "住吉": 8120018,
            },
            "福岡市中央区": {
                "天神": 8100001,
                "大名": 8100041,
                "薬院": 8100022,
                "赤坂": 8100042,
            },
            "福岡市南区": {
                "大橋": 8150033,
                "高宮": 8150083,
                "花畑": 8111356,
            },
        }
    },
    "北海道": {
        "cities": {
            "札幌市中央区": {
                "大通": 600042,
                "すすきの": 640804,
                "狸小路": 600063,
                "円山": 640820,
            },
            "札幌市北区": {
                "北24条": 10024,
                "北18条": 10018,
                "新川": 10921,
            },
            "札幌市南区": {
                "真駒内": 50004,
                "澄川": 50003,
                "石山": 50842,
            },
        }
    },
    "埼玉県": {
        "cities": {
            "さいたま市浦和区": {
                "高砂": 3300063,
                "常盤": 3300061,
                "上木崎": 3300071,
            },
            "さいたま市大宮区": {
                "大宮": 3300802,
                "宮原": 3310812,
                "大成": 3310822,
            },
            "川口市": {
                "川口": 3320015,
                "青木": 3320031,
                "本町": 3320012,
            },
        }
    },
    "千葉県": {
        "cities": {
            "千葉市中央区": {
                "中央": 2600013,
                "本町": 2600012,
                "要町": 2600024,
            },
            "船橋市": {
                "本町": 2730005,
                "湊町": 2730011,
                "海神": 2730021,
            },
            "柏市": {
                "柏": 2770005,
                "豊四季": 2770863,
                "中央": 2770021,
            },
        }
    },
    "兵庫県": {
        "cities": {
            "神戸市中央区": {
                "元町": 6500022,
                "三宮": 6510095,
                "北野": 6500002,
                "新開地": 6520811,
            },
            "神戸市灘区": {
                "六甲": 6570027,
                "灘": 6570841,
                "摩耶": 6570835,
            },
            "姫路市": {
                "本町": 6700012,
                "駅前町": 6700927,  # contains 駅 -> avoid if keeping no-駅 rule
                "城東": 6700851,
            },
        }
    }
}


JP_NAMES = {
    "male": [
        "太郎", "健", "翔", "大輔", "直樹", "悠斗", "亮", "拓也", "翔太", "大樹",
        "和也", "慎一", "雄一", "智也", "達也", "誠", "剛", "勇", "明", "浩"
    ],
    "female": [
        "花子", "美咲", "由美", "彩", "愛", "真由", "優子", "美穂", "さくら", "あかり",
        "みお", "あや", "みなみ", "あい", "ゆい", "なな", "りん", "えみ", "まい", "みき"
    ],
    "last": [
        "佐藤", "鈴木", "高橋", "田中", "伊藤", "渡辺", "山本", "中村", "小林", "加藤",
        "吉田", "山田", "佐々木", "山口", "松本", "井上", "木村", "林", "斎藤", "清水"
    ]
}

# Mobile (international): +81 70/80/90 + 8 digits (10 digits after +81)
JP_PHONE_PREFIX = ["70", "80", "90"]

# Regex for Japanese names: Kanji, Hiragana, Katakana, plus common name characters
# 々 (U+3005, odoriji), ー (U+30FC, long vowel), ・ (U+30FB, middle dot)
_JP_NAME_RE = re.compile(r"^[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\u3005\u30FC\u30FB\s]{2,10}$")


def _format_jp_zip(zip7: int) -> str:
    s = f"{zip7:07d}"
    return f"{s[:3]}-{s[3:]}"


def _generate_jp_phone(rng: random.Random) -> str:
    prefix = rng.choice(JP_PHONE_PREFIX)  # 70/80/90
    suffix = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+81{prefix}{suffix}"


def _generate_jp_name(rng: random.Random, gender: str) -> str:
    last_name = rng.choice(JP_NAMES["last"])
    if gender.lower() == "male":
        first_name = rng.choice(JP_NAMES["male"])
    else:
        first_name = rng.choice(JP_NAMES["female"])
    return f"{last_name} {first_name}"


def _generate_jp_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, reference_year: int = BASE_YEAR) -> str:
    """Generate date of birth in YYYY-MM-DD format (deterministic based on reference_year)."""
    birth_year = reference_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _extract_area_from_address(street_address: str) -> str:
    """
    Enforced address format:
      "{area} {chome}-{ban}-{gou}"
    We parse the first token as area (EXACT).
    """
    if not street_address:
        return ""
    return street_address.strip().split(" ", 1)[0].strip()


def _validate_jp_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for JP profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Japan standards:
    - Full Name: CJK characters (Kanji, Hiragana, Katakana), 2-10 characters, may have space
    - Prefecture: Must be in JP_ADMIN (Japan uses "Prefecture" not "State")
    - City/Ward: Must belong to prefecture, may have 区 (ku) suffix
    - Postal Code: Format XXX-XXXX (7 digits with hyphen)
    - Phone: Mobile +8170/80/90 + 8 digits (10 digits after +81, no leading 0)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Area name + chome-ban-gou format (丁目-番-号)
    """
    from datetime import datetime, date
    
    # Rule 1: Full Name - CJK characters (Kanji, Hiragana, Katakana), 2-10 characters
    # Includes common name characters: 々 (odoriji), ー (long vowel), ・ (middle dot)
    full_name = str(profile.get("full_name", "")).strip()
    if not _JP_NAME_RE.match(full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    parts = full_name.split()
    if len(parts) < 2:
        return False
    
    first_name = parts[-1]  # Last part is first name
    if gender == "male":
        if first_name not in JP_NAMES["male"]:
            return False
    elif gender == "female":
        if first_name not in JP_NAMES["female"]:
            return False
    
    # Rule 3: Prefecture exists - Japan uses "Prefecture" not "State"
    prefecture = str(profile.get("state_or_region", "")).strip()
    if prefecture not in JP_ADMIN:
        return False
    
    # Rule 4: City/Ward exists in prefecture
    city = str(profile.get("city", "")).strip()
    if city not in JP_ADMIN[prefecture]["cities"]:
        return False
    
    # Rule 5: Postal Code - Must be 7 digits in format XXX-XXXX
    zip_code = str(profile.get("postal_code", "")).strip()
    if not re.match(r"^\d{3}-\d{4}$", zip_code):
        return False
    
    # Rule 6: Street format - Must match "{area} {chome}-{ban}-{gou}" format
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Enforce format: area name (non-whitespace) + space + chome-ban-gou (digits-digits-digits)
    # chome: 1-5, ban: 1-20, gou: 1-30 (matching generator ranges)
    if not re.match(r"^\S+\s+\d{1,2}-\d{1,3}-\d{1,3}$", street_address):
        return False
    
    area = _extract_area_from_address(street_address)
    if not area:
        return False
    
    city_areas: Dict[str, int] = JP_ADMIN[prefecture]["cities"][city]
    if area not in city_areas:
        return False
    
    # Rule 7: Street must not contain "駅" (station) anywhere
    if "駅" in street_address:
        return False
    
    # Rule 8: ZIP must match EXACT area ZIP (no +/-)
    expected_zip = _format_jp_zip(city_areas[area])
    if zip_code != expected_zip:
        return False
    
    # Rule 9: Phone - Must be +8170/80/90 + 8 digits (mobile format)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+81"):
        return False
    
    # Extract digits after +81
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Mobile format: +8170/80/90 + 8 digits (10 digits after +81, no leading 0)
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Must start with 70, 80, or 90 (mobile prefixes)
    if phone_digits[:2] not in JP_PHONE_PREFIX:
        return False
    
    # Rule 10: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_jp_profile(seed: Optional[int] = None, reference_year: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - Always passes _validate_jp_profile
    
    Args:
        seed: Random seed for deterministic generation
        reference_year: Base year for DOB calculation (default: BASE_YEAR=2024)
    """
    rng = random.Random(seed)
    ref_year = BASE_YEAR if reference_year is None else int(reference_year)

    prefecture = rng.choice(list(JP_ADMIN.keys()))
    city = rng.choice(list(JP_ADMIN[prefecture]["cities"].keys()))

    # Filter out areas that would violate the "no 駅" rule
    all_areas = list(JP_ADMIN[prefecture]["cities"][city].keys())
    areas = [a for a in all_areas if "駅" not in a]
    if not areas:
        # If a city has only "駅" areas, fallback to all_areas (or raise)
        areas = all_areas

    area = rng.choice(areas)

    zip_code = _format_jp_zip(JP_ADMIN[prefecture]["cities"][city][area])

    gender = rng.choice(["male", "female"])
    full_name = _generate_jp_name(rng, gender)
    phone = _generate_jp_phone(rng)
    birthday = _generate_jp_dob(rng, 25, 65, reference_year=ref_year)

    # Enforced format for exact parsing:
    chome = rng.randint(1, 5)
    ban = rng.randint(1, 20)
    gou = rng.randint(1, 30)
    street_address = f"{area} {chome}-{ban}-{gou}"

    profile = {
        "country_iso_code": "JP",
        "country_name": get_country_name("JP"),
        "full_name": full_name,
        "city": city,
        "state_or_region": prefecture,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": zip_code,
    }

    if not _validate_jp_profile(profile):
        raise RuntimeError("JP profile generation failed validation unexpectedly.")

    return profile


def _validate_jp_admin_consistency() -> Tuple[bool, list[str]]:
    """
    Validate consistency and invariants for JP_ADMIN data structure.
    
    Checks:
    - Prefectures have non-empty cities
    - Cities have non-empty areas
    - ZIP codes are valid integers in [0..9999999]
    - Areas containing "駅" are flagged (will be rejected by validator)
    - Duplicate ZIP codes within same city (warning only)
    
    Returns:
        (is_consistent, list_of_errors): Tuple of consistency status and error messages
    """
    errors = []
    warnings_list = []
    
    for prefecture_name, prefecture_data in JP_ADMIN.items():
        # Check: Prefecture has cities
        cities = prefecture_data.get("cities", {})
        if not cities:
            errors.append(f"Prefecture '{prefecture_name}' has no cities defined")
            continue
        
        if not isinstance(cities, dict):
            errors.append(f"Prefecture '{prefecture_name}' has invalid cities structure")
            continue
        
        # Check all cities in this prefecture
        for city_name, city_data in cities.items():
            if not isinstance(city_data, dict):
                errors.append(
                    f"City '{city_name}' in prefecture '{prefecture_name}' has invalid data structure"
                )
                continue
            
            if not city_data:
                errors.append(
                    f"City '{city_name}' in prefecture '{prefecture_name}' has no areas defined"
                )
                continue
            
            # Track ZIP codes for duplicate check
            city_zips = {}
            
            # Check all areas in this city
            for area_name, zip_value in city_data.items():
                # Check: ZIP is valid integer
                if not isinstance(zip_value, int):
                    errors.append(
                        f"Area '{area_name}' in city '{city_name}' (prefecture '{prefecture_name}') "
                        f"has invalid ZIP type: {type(zip_value)}"
                    )
                    continue
                
                # Check: ZIP is in valid range [0..9999999]
                if zip_value < 0 or zip_value > 9999999:
                    errors.append(
                        f"Area '{area_name}' in city '{city_name}' (prefecture '{prefecture_name}') "
                        f"has ZIP out of range: {zip_value}"
                    )
                    continue
                
                # Warning: Area contains "駅" (will be rejected by validator)
                if "駅" in area_name:
                    warnings_list.append(
                        f"Area '{area_name}' in city '{city_name}' (prefecture '{prefecture_name}') "
                        f"contains '駅' - will be rejected by validator rule"
                    )
                
                # Check: Duplicate ZIP within same city
                if zip_value in city_zips:
                    warnings_list.append(
                        f"Duplicate ZIP {zip_value} in city '{city_name}' (prefecture '{prefecture_name}'): "
                        f"areas '{city_zips[zip_value]}' and '{area_name}'"
                    )
                else:
                    city_zips[zip_value] = area_name
    
    # Sort errors and warnings for deterministic output in CI
    errors.sort()
    warnings_list.sort()
    
    # Combine errors and warnings (warnings are non-fatal but should be noted)
    all_issues = errors + warnings_list
    return len(errors) == 0, all_issues


# Validate JP_ADMIN consistency on module load (can be disabled via env var or -O flag)
# Use __debug__ to disable in optimized mode (python -O)
# Or set VALIDATE_DATASETS_ON_IMPORT=0 to disable
_VALIDATE_ON_IMPORT = (
    __debug__ and os.getenv("VALIDATE_DATASETS_ON_IMPORT", "1") == "1"
)

if _VALIDATE_ON_IMPORT:
    # Filter warnings to show only once per module to avoid spam on multiple imports
    warnings.filterwarnings("once", category=RuntimeWarning, module=__name__)
    
    _ADMIN_CONSISTENCY_VALID, _ADMIN_CONSISTENCY_ERRORS = _validate_jp_admin_consistency()
    if not _ADMIN_CONSISTENCY_VALID or _ADMIN_CONSISTENCY_ERRORS:
        # Limit error message size for very large datasets (show top 10 + count)
        # Errors are already sorted by _validate_jp_admin_consistency() for deterministic output
        error_display = _ADMIN_CONSISTENCY_ERRORS
        if len(_ADMIN_CONSISTENCY_ERRORS) > 10:
            error_display = _ADMIN_CONSISTENCY_ERRORS[:10]
            remaining = len(_ADMIN_CONSISTENCY_ERRORS) - 10
            error_display.append(f"... and {remaining} more issue(s)")
        
        # Separate errors from warnings
        errors_only = [e for e in _ADMIN_CONSISTENCY_ERRORS if not e.startswith("Area") and not e.startswith("Duplicate")]
        if errors_only:
            warnings.warn(
                f"JP_ADMIN consistency validation failed with {len(errors_only)} error(s):\n"
                + "\n".join(f"  - {err}" for err in error_display[:len(errors_only)]),
                RuntimeWarning,
                stacklevel=2
            )
        
        # Show warnings separately (areas with 駅, duplicate ZIPs)
        warnings_only = [e for e in _ADMIN_CONSISTENCY_ERRORS if e.startswith("Area") or e.startswith("Duplicate")]
        if warnings_only:
            warnings.warn(
                f"JP_ADMIN consistency validation found {len(warnings_only)} warning(s):\n"
                + "\n".join(f"  - {warn}" for warn in warnings_only[:10]),
                RuntimeWarning,
                stacklevel=2
            )


# Export ZIP ranges for compatibility (computed from exact area ZIPs)
JP_ZIP_RANGES = {
    pref: [
        (
            min(pin for city_map in pref_data["cities"].values() for pin in city_map.values()),
            max(pin for city_map in pref_data["cities"].values() for pin in city_map.values()),
        )
    ]
    for pref, pref_data in JP_ADMIN.items()
}
