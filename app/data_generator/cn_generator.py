"""
China (CN) synthetic data generator (deterministic).
- COUNTRY-ISOLATED (no mixing province/city/district/street)
- ALWAYS-PASS internal validation (schema + hierarchy + formats)
- CLEARLY FAKE (names/streets are "测试/示例", phone uses obvious pattern)
"""
from __future__ import annotations

import random
from typing import Dict, Any, List, Tuple, Optional
from datetime import date

from .base import get_country_name


# Synthetic-but-structured CN admin hierarchy:
# 省/直辖市 -> 市 -> 区 -> (postcode_ranges + streets)
# NOTE: streets are intentionally "示例/测试" to avoid producing real-looking addresses.
CN_ADMIN: Dict[str, Dict[str, Any]] = {
    "北京市": {
        "cities": {
            "北京市": {
                "districts": {
                    "朝阳区": {
                        "postcode_ranges": [(100020, 100026)],
                        "streets": ["示例建国路", "示例朝阳北路", "测试东三环中路", "测试三里屯路", "示例工体北路"],
                    },
                    "海淀区": {
                        "postcode_ranges": [(100080, 100089)],
                        "streets": ["示例中关村大街", "测试学院路", "示例知春路", "测试成府路", "示例北四环西路"],
                    },
                    "东城区": {
                        "postcode_ranges": [(100010, 100012)],
                        "streets": ["示例王府井大街", "测试东直门外大街", "示例东单北大街", "测试建国门内大街"],
                    },
                    "西城区": {
                        "postcode_ranges": [(100032, 100036)],
                        "streets": ["示例金融街", "测试西单北大街", "示例西直门外大街", "测试复兴门内大街"],
                    },
                    "丰台区": {
                        "postcode_ranges": [(100070, 100079)],
                        "streets": ["示例丰台北路", "测试丽泽路", "示例南三环西路", "测试方庄路"],
                    },
                    "石景山区": {
                        "postcode_ranges": [(100040, 100049)],
                        "streets": ["示例石景山路", "测试八角西街", "示例鲁谷路", "测试苹果园大街"],
                    },
                }
            }
        }
    },
    "上海市": {
        "cities": {
            "上海市": {
                "districts": {
                    "浦东新区": {
                        "postcode_ranges": [(200120, 200137), (201200, 201210)],
                        "streets": ["示例世纪大道", "测试张杨路", "示例浦东南路", "测试陆家嘴环路", "示例花木路"],
                    },
                    "黄浦区": {
                        "postcode_ranges": [(200001, 200023)],
                        "streets": ["示例南京东路", "测试淮海中路", "示例人民广场路", "测试外滩路", "示例福州路"],
                    },
                    "徐汇区": {
                        "postcode_ranges": [(200030, 200032), (200231, 200237)],
                        "streets": ["示例衡山路", "测试肇嘉浜路", "示例华山路", "测试漕溪北路", "示例淮海中路"],
                    },
                    "静安区": {
                        "postcode_ranges": [(200040, 200043), (200070, 200072)],
                        "streets": ["示例南京西路", "测试共和新路", "示例延安中路", "测试北京西路"],
                    },
                    "长宁区": {
                        "postcode_ranges": [(200050, 200052), (200335, 200336)],
                        "streets": ["示例虹桥路", "测试延安西路", "示例中山西路", "测试仙霞路"],
                    },
                    "普陀区": {
                        "postcode_ranges": [(200060, 200065), (200331, 200333)],
                        "streets": ["示例曹杨路", "测试真北路", "示例金沙江路", "测试长寿路"],
                    },
                }
            }
        }
    },
    "广东省": {
        "cities": {
            "广州市": {
                "districts": {
                    "天河区": {
                        "postcode_ranges": [(510620, 510635)],
                        "streets": ["示例天河路", "测试黄埔大道", "示例体育西路", "测试天河北路"],
                    },
                    "越秀区": {
                        "postcode_ranges": [(510030, 510060)],
                        "streets": ["示例北京路", "测试中山五路", "示例环市东路", "测试解放北路"],
                    },
                    "海珠区": {
                        "postcode_ranges": [(510220, 510235)],
                        "streets": ["示例新港东路", "测试江南大道", "示例滨江东路", "测试广州大道南"],
                    },
                    "荔湾区": {
                        "postcode_ranges": [(510140, 510170)],
                        "streets": ["示例上下九路", "测试中山七路", "示例龙津西路", "测试康王中路"],
                    },
                }
            },
            "深圳市": {
                "districts": {
                    "南山区": {
                        "postcode_ranges": [(518052, 518072)],
                        "streets": ["示例深南大道", "测试科技园路", "示例南海大道", "测试后海大道"],
                    },
                    "福田区": {
                        "postcode_ranges": [(518000, 518040)],
                        "streets": ["示例福华路", "测试深南中路", "示例华强北路", "测试中心区路"],
                    },
                    "罗湖区": {
                        "postcode_ranges": [(518001, 518029)],
                        "streets": ["示例东门路", "测试人民南路", "示例深南东路", "测试宝安南路"],
                    },
                    "宝安区": {
                        "postcode_ranges": [(518100, 518110)],
                        "streets": ["示例宝安大道", "测试西乡大道", "示例创业一路", "测试新安路"],
                    },
                }
            },
        }
    },
    "江苏省": {
        "cities": {
            "南京市": {
                "districts": {
                    "鼓楼区": {"postcode_ranges": [(210008, 210020)], "streets": ["示例中山路", "测试中央路", "示例湖南路", "测试北京西路"]},
                    "玄武区": {"postcode_ranges": [(210018, 210029)], "streets": ["示例中山东路", "测试珠江路", "示例太平北路"]},
                    "秦淮区": {"postcode_ranges": [(210001, 210009)], "streets": ["示例中华路", "测试长乐路", "示例中山南路", "测试夫子庙路"]},
                    "建邺区": {"postcode_ranges": [(210004, 210019)], "streets": ["示例江东中路", "测试奥体大街", "示例庐山路", "测试应天大街"]},
                }
            },
            "苏州市": {
                "districts": {
                    "姑苏区": {"postcode_ranges": [(215000, 215009)], "streets": ["示例观前街", "测试人民路", "示例干将路"]},
                    "工业园区": {"postcode_ranges": [(215021, 215028)], "streets": ["示例星海街", "测试现代大道", "示例金鸡湖大道"]},
                    "高新区": {"postcode_ranges": [(215010, 215012)], "streets": ["示例狮山路", "测试长江路", "示例竹园路", "测试滨河路"]},
                }
            },
        }
    },
    "浙江省": {
        "cities": {
            "杭州市": {
                "districts": {
                    "西湖区": {"postcode_ranges": [(310012, 310014)], "streets": ["示例文三路", "测试文二路", "示例天目山路", "测试曙光路"]},
                    "上城区": {"postcode_ranges": [(310002, 310009)], "streets": ["示例解放路", "测试延安路", "示例湖滨路"]},
                    "下城区": {"postcode_ranges": [(310006, 310009)], "streets": ["示例武林路", "测试环城北路", "示例中山北路"]},
                    "江干区": {"postcode_ranges": [(310016, 310021)], "streets": ["示例庆春东路", "测试秋涛北路", "示例钱江路", "测试新塘路"]},
                }
            },
            "宁波市": {
                "districts": {
                    "海曙区": {"postcode_ranges": [(315000, 315099)], "streets": ["示例中山路", "测试天一广场路", "示例中山西路"]},
                    "江北区": {"postcode_ranges": [(315020, 315040)], "streets": ["示例人民路", "测试大闸路", "示例环城北路", "测试湾头路"]},
                    "鄞州区": {"postcode_ranges": [(315100, 315199)], "streets": ["示例天童北路", "测试钱湖北路", "示例四明中路", "测试鄞州大道"]},
                }
            },
        }
    },
    "四川省": {
        "cities": {
            "成都市": {
                "districts": {
                    "锦江区": {"postcode_ranges": [(610021, 610023)], "streets": ["示例春熙路", "测试红星路", "示例总府路", "测试东大街"]},
                    "青羊区": {"postcode_ranges": [(610031, 610033)], "streets": ["示例人民中路", "测试宽窄巷子路", "示例天府广场路"]},
                    "武侯区": {"postcode_ranges": [(610041, 610045)], "streets": ["示例人民南路", "测试科华北路", "示例武侯祠大街"]},
                    "成华区": {"postcode_ranges": [(610066, 610070)], "streets": ["示例建设路", "测试二仙桥路", "示例府青路", "测试东风路"]},
                }
            },
            "绵阳市": {
                "districts": {
                    "涪城区": {"postcode_ranges": [(621000, 621099)], "streets": ["示例临园路", "测试长虹大道", "示例涪城路"]},
                    "游仙区": {"postcode_ranges": [(621000, 621099)], "streets": ["示例游仙路", "测试科学城大道", "示例东津路"]},
                }
            },
        }
    },
}

CN_MOBILE_SECOND_DIGITS = ["3", "4", "5", "6", "7", "8", "9"]


def _pick_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]], width: int) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):0{width}d}"


def _generate_cn_phone(rng: random.Random) -> str:
    """
    Clearly fake but format-valid CN mobile:
    +86 1[3-9] + 9 digits
    We use an obvious pattern in the last 8 digits to avoid "real-looking" numbers.
    """
    second = rng.choice(CN_MOBILE_SECOND_DIGITS)
    # 9 digits after "+861{second}" -> 9 digits
    # Use "0000" blocks + rng for minimal variability but still deterministic
    tail = f"{rng.randint(0, 99):02d}" + "0000000"  # total 9 digits
    return f"+861{second}{tail}"


def _generate_cn_name(gender: str) -> str:
    """
    Clearly fake CN name (2-3 CJK chars) so it won't resemble a real identity.
    """
    if gender.lower() == "male":
        return "测试强"  # 3 chars
    return "示例丽"      # 3 chars


def _generate_cn_dob(
    rng: random.Random,
    reference_date: date,
    min_age: int = 25,
    max_age: int = 65,
) -> str:
    current_year = reference_date.year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _resolve_city_district(province_data: Dict[str, Any], city_field: str) -> Optional[Tuple[str, str]]:
    """
    city_field is expected to be '{city}{district}' exactly.
    """
    for city_name, city_data in province_data["cities"].items():
        for district in city_data["districts"].keys():
            if city_field == f"{city_name}{district}":
                return city_name, district
    return None


def _validate_cn_profile(profile: Dict[str, Any], reference_date: Optional[date] = None) -> bool:
    """
    Auto-reject rules for CN profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on China standards:
    - Full Name: Simplified Chinese characters (Unicode \u4E00-\u9FFF), 2-6 characters
    - Province/Municipality: Must be in CN_ADMIN (China uses "Province" / "Municipality" not "State")
    - City/District: Combined format "{city}{district}" (e.g., "上海市黄浦区")
    - Postal Code: 6 digits, must be within district postcode_ranges
    - Phone: +86 + mobile (13-19) + 9 digits = 11 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + number + 号 format, supports Chinese characters
    
    NOTE: This generator creates synthetic data (测试, 示例 keywords, synthetic phone patterns).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Names containing 测试, 示例, 假, 样例
    - Streets containing 示例, 测试
    - Phone numbers with placeholder patterns (e.g., repeated zeros)
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Simplified Chinese characters, 2-6 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 6:
        return False
    
    # Check if all characters are Chinese (CJK Unified Ideographs)
    if not all("\u4e00" <= ch <= "\u9fff" for ch in full_name):
        return False
    
    # Rule 2: Gender must be valid
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    # Rule 3: Province/Municipality exists - China uses "Province" / "Municipality" not "State"
    # Valid values: 北京市, 上海市, 广东省, 江苏省, 浙江省, 四川省, etc.
    province = str(profile.get("state_or_region", "")).strip()
    if province not in CN_ADMIN:
        return False
    
    province_data = CN_ADMIN[province]
    
    # Rule 4: City+District must be resolvable and valid
    # Schema: city field contains "{city}{district}" (e.g., "上海市黄浦区")
    city_field = str(profile.get("city", "")).strip()
    resolved = _resolve_city_district(province_data, city_field)
    if not resolved:
        return False
    
    city_name, district = resolved
    district_data = province_data["cities"][city_name]["districts"][district]
    
    # Rule 5: Postal Code - Must be 6 digits
    postcode = str(profile.get("postal_code", "")).strip()
    if len(postcode) != 6 or not postcode.isdigit():
        return False
    
    pc_int = int(postcode)
    
    # Rule 6: Postcode must be within district range(s)
    if not any(lo <= pc_int <= hi for lo, hi in district_data["postcode_ranges"]):
        return False
    
    # Rule 7: Phone - Must be +86 + mobile (13-19) + 9 digits
    # China mobile: domestic 13x/14x/15x/16x/17x/18x/19x, international +8613x/+8614x/...
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+86"):
        return False
    
    # Extract digits after +86
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 11 digits total (mobile 13-19 + 9 more digits)
    if len(phone_digits) != 11 or not phone_digits.isdigit():
        return False
    
    # First digit must be 1, second digit must be 3-9
    if phone_digits[0] != "1" or phone_digits[1] not in CN_MOBILE_SECOND_DIGITS:
        return False
    
    # Rule 8: Street - Must end with 号 and use a known street for district
    street_addr = str(profile.get("street_address", "")).strip()
    m = re.match(r"^(?P<street>.+?)(?P<num>\d{1,4})号$", street_addr)
    if not m:
        return False
    if m.group("street") not in district_data["streets"]:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = reference_date or date.today()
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


def generate_cn_profile(seed: Optional[int] = None, reference_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    Output schema kept compatible with your original keys:
      city = "{city}{district}"
    """
    rng = random.Random(seed)
    ref_date = reference_date or (date(2025, 1, 1) if seed is not None else date.today())

    # Pick province -> city -> district
    province = rng.choice(list(CN_ADMIN.keys()))
    province_data = CN_ADMIN[province]

    city_name = rng.choice(list(province_data["cities"].keys()))
    city_data = province_data["cities"][city_name]

    district = rng.choice(list(city_data["districts"].keys()))
    district_data = city_data["districts"][district]

    street_name = rng.choice(district_data["streets"])
    street_no = rng.randint(1, 999)
    street_address = f"{street_name}{street_no}号"

    postcode = _pick_from_ranges(rng, district_data["postcode_ranges"], width=6)

    gender = rng.choice(["male", "female"])
    full_name = _generate_cn_name(gender)
    phone = _generate_cn_phone(rng)
    birthday = _generate_cn_dob(rng, ref_date, 25, 65)

    profile = {
        "country_iso_code": "CN",
        "country_name": get_country_name("CN"),
        "full_name": full_name,
        "city": f"{city_name}{district}",
        "state_or_region": province,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    # Always ensure pass (hard fail if bug)
    if not _validate_cn_profile(profile, reference_date=ref_date):
        raise RuntimeError("CN profile generation failed validation unexpectedly.")

    return profile


# Export province-level postcode ranges for compatibility
def _province_ranges_from_districts(province_data: Dict[str, Any]) -> List[Tuple[int, int]]:
    ranges: List[Tuple[int, int]] = []
    for city_data in province_data["cities"].values():
        for district_data in city_data["districts"].values():
            ranges.extend(district_data["postcode_ranges"])
    if not ranges:
        return [(0, 0)]
    lo = min(r[0] for r in ranges)
    hi = max(r[1] for r in ranges)
    return [(lo, hi)]


CN_POSTCODE_RANGES = {
    province: _province_ranges_from_districts(data)
    for province, data in CN_ADMIN.items()
}
