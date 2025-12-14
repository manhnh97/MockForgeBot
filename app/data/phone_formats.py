"""
Country-specific phone number format generators
Replaces Faker library to ensure accurate phone number formats
"""

import random

PHONE_FORMATS = {
    "VN": lambda code: f"+{code} {random.choice(['3', '5', '7', '8', '9'])}{random.randint(0, 9)} {random.randint(1000000, 9999999)}",
    "US": lambda code: f"+{code} {random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}",
    "CA": lambda code: f"+{code} {random.randint(200, 999)}-{random.randint(200, 999)}-{random.randint(1000, 9999)}",
    "GB": lambda code: f"+{code} {random.randint(7000, 7999)} {random.randint(100000, 999999)}",
    "DE": lambda code: f"+{code} {random.randint(100, 999)} {random.randint(1000000, 9999999)}",
    "FR": lambda code: f"+{code} {random.randint(1, 9)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)}",
    "TR": lambda code: f"+{code} {random.randint(500, 599)} {random.randint(100, 999)} {random.randint(10, 99)} {random.randint(10, 99)}",
    "IR": lambda code: f"+{code} {random.randint(900, 999)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
    "AF": lambda code: f"+{code} {random.randint(20, 99)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
    "DZ": lambda code: f"+{code} {random.randint(500, 799)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)}",
    "AL": lambda code: f"+{code} {random.randint(60, 99)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
    "UA": lambda code: f"+{code} {random.randint(50, 99)} {random.randint(100, 999)} {random.randint(1000, 9999)}",
    "AW": lambda code: f"+{code} {random.randint(500, 999)} {random.randint(1000, 9999)}",
    "CI": lambda code: f"+{code} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)} {random.randint(10, 99)}",
    "HK": lambda code: f"+{code} {random.randint(10000000, 99999999)}",
    "AM": lambda code: f"+{code} {random.randint(10, 99)} {random.randint(100, 999)} {random.randint(100, 999)}",
    "JP": lambda code: f"+{code} {random.randint(10, 99)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
    "KR": lambda code: f"+{code} {random.choice(['10', '11', '16', '17', '19'])}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
}


def get_phone_format(iso_code: str, calling_code: str) -> str:
    """Get phone number for a country using country-specific format"""
    generator = PHONE_FORMATS.get(iso_code.upper())
    if generator:
        return generator(calling_code)
    else:
        # Generic format: +CODE XXX XXX XXXX
        return f"+{calling_code} {random.randint(100, 999)} {random.randint(100, 999)} {random.randint(1000, 9999)}"

