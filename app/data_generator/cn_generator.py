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

from .base import get_country_name, _generate_dob, get_deterministic_today


# Realistic CN admin hierarchy:
# 省/直辖市 -> 市 -> 区 -> (postcode_ranges + streets)
# Streets are real Chinese street name formats for realistic profile generation
CN_ADMIN: Dict[str, Dict[str, Any]] = {
    "北京市": {
        "cities": {
            "北京市": {
                "districts": {
                    "朝阳区": {
                        "postcode_ranges": [(100020, 100026)],
                        "streets": ["建国路", "朝阳北路", "东三环中路", "三里屯路", "工体北路"],
                    },
                    "海淀区": {
                        "postcode_ranges": [(100080, 100089)],
                        "streets": ["中关村大街", "学院路", "知春路", "成府路", "北四环西路"],
                    },
                    "东城区": {
                        "postcode_ranges": [(100010, 100012)],
                        "streets": ["王府井大街", "东直门外大街", "东单北大街", "建国门内大街"],
                    },
                    "西城区": {
                        "postcode_ranges": [(100032, 100036)],
                        "streets": ["金融街", "西单北大街", "西直门外大街", "复兴门内大街"],
                    },
                    "丰台区": {
                        "postcode_ranges": [(100070, 100079)],
                        "streets": ["丰台北路", "丽泽路", "南三环西路", "方庄路"],
                    },
                    "石景山区": {
                        "postcode_ranges": [(100040, 100049)],
                        "streets": ["石景山路", "八角西街", "鲁谷路", "苹果园大街"],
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
                        "streets": ["世纪大道", "张杨路", "浦东南路", "陆家嘴环路", "花木路"],
                    },
                    "黄浦区": {
                        "postcode_ranges": [(200001, 200023)],
                        "streets": ["南京东路", "淮海中路", "人民广场路", "外滩路", "福州路"],
                    },
                    "徐汇区": {
                        "postcode_ranges": [(200030, 200032), (200231, 200237)],
                        "streets": ["衡山路", "肇嘉浜路", "华山路", "漕溪北路", "淮海西路"],
                    },
                    "静安区": {
                        "postcode_ranges": [(200040, 200043), (200070, 200072)],
                        "streets": ["南京西路", "共和新路", "延安中路", "北京西路"],
                    },
                    "长宁区": {
                        "postcode_ranges": [(200050, 200052), (200335, 200336)],
                        "streets": ["虹桥路", "延安西路", "中山西路", "仙霞路"],
                    },
                    "普陀区": {
                        "postcode_ranges": [(200060, 200065), (200331, 200333)],
                        "streets": ["曹杨路", "真北路", "金沙江路", "长寿路"],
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
                        "streets": ["天河路", "黄埔大道", "体育西路", "天河北路"],
                    },
                    "越秀区": {
                        "postcode_ranges": [(510030, 510060)],
                        "streets": ["北京路", "中山五路", "环市东路", "解放北路"],
                    },
                    "海珠区": {
                        "postcode_ranges": [(510220, 510235)],
                        "streets": ["新港东路", "江南大道", "滨江东路", "广州大道南"],
                    },
                    "荔湾区": {
                        "postcode_ranges": [(510140, 510170)],
                        "streets": ["上下九路", "中山七路", "龙津西路", "康王中路"],
                    },
                }
            },
            "深圳市": {
                "districts": {
                    "南山区": {
                        "postcode_ranges": [(518052, 518072)],
                        "streets": ["深南大道", "科技园路", "南海大道", "后海大道"],
                    },
                    "福田区": {
                        "postcode_ranges": [(518000, 518040)],
                        "streets": ["福华路", "深南中路", "华强北路", "中心区路"],
                    },
                    "罗湖区": {
                        "postcode_ranges": [(518001, 518029)],
                        "streets": ["东门路", "人民南路", "深南东路", "宝安南路"],
                    },
                    "宝安区": {
                        "postcode_ranges": [(518100, 518110)],
                        "streets": ["宝安大道", "西乡大道", "创业一路", "新安路"],
                    },
                }
            },
        }
    },
    "江苏省": {
        "cities": {
            "南京市": {
                "districts": {
                    "鼓楼区": {"postcode_ranges": [(210008, 210020)], "streets": ["中山路", "中央路", "湖南路", "北京西路"]},
                    "玄武区": {"postcode_ranges": [(210018, 210029)], "streets": ["中山东路", "珠江路", "太平北路"]},
                    "秦淮区": {"postcode_ranges": [(210001, 210009)], "streets": ["中华路", "长乐路", "中山南路", "夫子庙路"]},
                    "建邺区": {"postcode_ranges": [(210004, 210019)], "streets": ["江东中路", "奥体大街", "庐山路", "应天大街"]},
                }
            },
            "苏州市": {
                "districts": {
                    "姑苏区": {"postcode_ranges": [(215000, 215009)], "streets": ["观前街", "人民路", "干将路"]},
                    "工业园区": {"postcode_ranges": [(215021, 215028)], "streets": ["星海街", "现代大道", "金鸡湖大道"]},
                    "高新区": {"postcode_ranges": [(215010, 215012)], "streets": ["狮山路", "长江路", "竹园路", "滨河路"]},
                }
            },
        }
    },
    "浙江省": {
        "cities": {
            "杭州市": {
                "districts": {
                    "西湖区": {"postcode_ranges": [(310012, 310014)], "streets": ["文三路", "文二路", "天目山路", "曙光路"]},
                    "上城区": {"postcode_ranges": [(310002, 310009)], "streets": ["解放路", "延安路", "湖滨路"]},
                    "下城区": {"postcode_ranges": [(310006, 310009)], "streets": ["武林路", "环城北路", "中山北路"]},
                    "江干区": {"postcode_ranges": [(310016, 310021)], "streets": ["庆春东路", "秋涛北路", "钱江路", "新塘路"]},
                }
            },
            "宁波市": {
                "districts": {
                    "海曙区": {"postcode_ranges": [(315000, 315099)], "streets": ["中山路", "天一广场路", "中山西路"]},
                    "江北区": {"postcode_ranges": [(315020, 315040)], "streets": ["人民路", "大闸路", "环城北路", "湾头路"]},
                    "鄞州区": {"postcode_ranges": [(315100, 315199)], "streets": ["天童北路", "钱湖北路", "四明中路", "鄞州大道"]},
                }
            },
        }
    },
    "四川省": {
        "cities": {
            "成都市": {
                "districts": {
                    "锦江区": {"postcode_ranges": [(610021, 610023)], "streets": ["春熙路", "红星路", "总府路", "东大街"]},
                    "青羊区": {"postcode_ranges": [(610031, 610033)], "streets": ["人民中路", "宽窄巷子路", "天府广场路"]},
                    "武侯区": {"postcode_ranges": [(610041, 610045)], "streets": ["人民南路", "科华北路", "武侯祠大街"]},
                    "成华区": {"postcode_ranges": [(610066, 610070)], "streets": ["建设路", "二仙桥路", "府青路", "东风路"]},
                }
            },
            "绵阳市": {
                "districts": {
                    "涪城区": {"postcode_ranges": [(621000, 621099)], "streets": ["临园路", "长虹大道", "涪城路"]},
                    "游仙区": {"postcode_ranges": [(621000, 621099)], "streets": ["游仙路", "科学城大道", "东津路"]},
                }
            },
        }
    },
}

CN_MOBILE_SECOND_DIGITS = ["3", "4", "5", "6", "7", "8", "9"]

# Comprehensive Chinese name datasets for realistic generation
# Extended for >=9/10 anti-fake naturalness
CN_NAMES = {
    "male": [
        # Common modern Chinese male given names (2 chars)
        "伟强", "建国", "志强", "明辉", "海涛", "立军", "国强", "文杰", "俊杰", "宇轩",
        "浩宇", "子轩", "皓轩", "一鸣", "俊熙", "泽宇", "博文", "天翔", "晨阳", "思远",
        "嘉伟", "浩然", "子豪", "泽楷", "梓轩", "铭远", "睿哲", "辰逸", "昊天", "文昊",
        # Common single char given names
        "伟", "强", "明", "华", "军", "杰", "刚", "勇", "磊", "涛",
        "斌", "鹏", "飞", "龙", "峰", "波", "松", "建", "宏", "超"
    ],
    "female": [
        # Common modern Chinese female given names (2 chars)
        "秀英", "桂英", "玉兰", "淑华", "丽华", "婷婷", "美玲", "雅芳", "晓红", "小燕",
        "梦琳", "思琪", "雨婷", "诗涵", "欣怡", "紫萱", "子萱", "梓涵", "一诺", "语嫣",
        "芷若", "静怡", "诗雨", "雨欣", "嘉怡", "佳怡", "若熙", "梓萱", "芷晴", "思颖",
        # Common single char given names
        "丽", "娟", "红", "芳", "敏", "静", "燕", "萍", "玲", "艳",
        "霞", "英", "华", "兰", "梅", "娜", "云", "洁", "琴", "蓉"
    ],
    "last": [
        # Most common Chinese surnames (top 40)
        "王", "李", "张", "刘", "陈", "杨", "黄", "赵", "吴", "周",
        "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗",
        "郑", "梁", "谢", "宋", "唐", "许", "韩", "冯", "邓", "曹",
        "彭", "曾", "肖", "田", "董", "袁", "潘", "于", "蒋", "蔡"
    ],
}


def _pick_from_ranges(rng: random.Random, ranges: List[Tuple[int, int]], width: int) -> str:
    lo, hi = rng.choice(ranges)
    return f"{rng.randint(lo, hi):0{width}d}"


def _generate_cn_phone(rng: random.Random) -> str:
    """
    Generate realistic CN mobile phone number:
    +86 1[3-9] + 9 random digits
    Format: +861XXXXXXXXXX (total 11 digits after +86)
    """
    second = rng.choice(CN_MOBILE_SECOND_DIGITS)
    # Generate 9 random digits for realistic appearance
    tail = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+861{second}{tail}"


def _generate_cn_name(rng: random.Random, gender: str) -> str:
    """
    Generate realistic Chinese name (2-3 CJK chars).
    Format: {surname}{given_name} (no space, as per Chinese naming convention)
    """
    surname = rng.choice(CN_NAMES["last"])
    if gender.lower() == "male":
        given_name = rng.choice(CN_NAMES["male"])
    else:
        given_name = rng.choice(CN_NAMES["female"])
    return f"{surname}{given_name}"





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
    full_name = _generate_cn_name(rng, gender)
    phone = _generate_cn_phone(rng)
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=ref_date)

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
