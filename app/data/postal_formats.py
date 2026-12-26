"""
Country-specific postal code format generators
Replaces Faker library to ensure accurate postal code formats
"""

import random
from typing import Callable

# Helper functions for common formats
def _format_5digit() -> str:
    """5-digit postal code (10000-99999)"""
    return f"{random.randint(10000, 99999)}"

def _format_4digit() -> str:
    """4-digit postal code (1000-9999)"""
    return f"{random.randint(1000, 9999)}"

def _format_6digit() -> str:
    """6-digit postal code (100000-999999)"""
    return f"{random.randint(100000, 999999)}"

def _format_3digit() -> str:
    """3-digit postal code (100-999)"""
    return f"{random.randint(100, 999)}"

# Countries grouped by format
_COUNTRIES_5DIGIT = [
    "US", "VN", "DE", "FR", "KR", "MX", "IT", "ES", "TR", "TH", "ID", "MY",
    "DZ", "UA", "BA", "RS", "XK", "FI", "SE", "GR", "IL", "SA", "AE",
    "IQ", "PK", "LK", "MM", "KH", "MN", "NP", "BT", "MV", "YE", "QA",
    "KW", "JO", "SY", "LY", "SD", "UG", "TZ", "RW", "SO", "SS", "CF",
    "TD", "CM", "GA", "CG", "CD", "ZM", "ZW", "BW", "NA", "SZ", "MW",
    "MU", "SC", "KM", "SL", "GH", "BF", "ML", "SN", "MR", "UY", "GY",
    "SR", "SB", "VU", "NC", "WS", "TO", "KI", "NR", "DO", "JM", "AG",
    "DM", "GD", "LC", "VC", "KN", "BS", "BZ", "GT", "HN", "NI", "CR",
    "PA", "CU", "EH", "AQ", "HM", "SJ", "TL", "MA", "PE"
]

_COUNTRIES_4DIGIT = [
    "AU", "PH", "AF", "AL", "AM", "AO", "AW", "CI", "MD", "MK", "NO",
    "DK", "CH", "AT", "BE", "LU", "CY", "BD", "LA", "MO", "LB", "TN",
    "ET", "BI", "DJ", "ER", "MZ", "CV", "GW", "LR", "TG", "BJ", "NE",
    "GM", "PY", "BO", "VE", "FJ", "TV", "HT", "NZ", "GE"
]

_COUNTRIES_6DIGIT = [
    "CN", "IN", "RU", "SG", "BY", "IR", "KZ", "UZ", "EC", "CO"
]
# VN uses 5-digit postal codes, not 6-digit

# Unique formats
POSTAL_FORMATS: dict[str, Callable[[], str]] = {
    # 5-digit format (most common)
    **{code: _format_5digit for code in _COUNTRIES_5DIGIT},
    
    # 4-digit format
    **{code: _format_4digit for code in _COUNTRIES_4DIGIT},
    
    # 6-digit format
    **{code: _format_6digit for code in _COUNTRIES_6DIGIT},
    
    # Unique formats
    "GB": lambda: f"{random.choice(['SW', 'NW', 'SE', 'NE', 'W', 'E', 'N', 'S'])}{random.randint(1, 9)} {random.randint(1, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "JP": lambda: f"{random.randint(100, 999)}-{random.randint(1000, 9999)}",
    "CA": lambda: f"{random.choice('ABCDEFGHJKLMNPRSTVWXYZ')}{random.randint(0, 9)}{random.choice('ABCDEFGHJKLMNPRSTVWXYZ')} {random.randint(0, 9)}{random.choice('ABCDEFGHJKLMNPRSTVWXYZ')}{random.randint(0, 9)}",
    "BR": lambda: f"{random.randint(10000, 99999)}-{random.randint(100, 999)}",
    "NL": lambda: f"{random.randint(1000, 9999)} {random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "PL": lambda: f"{random.randint(10, 99)}-{random.randint(100, 999)}",
    "AR": lambda: f"{random.choice(['A', 'B', 'C'])}{random.randint(1000, 9999)}{random.choice('ABCDEFGH')}{random.choice('ABCDEFGH')}",
    "ME": lambda: f"{random.randint(80000, 99999)}",
    "IS": _format_3digit,
    "IE": lambda: f"{random.choice(['D', 'A', 'C', 'W', 'L', 'K', 'R', 'T', 'F', 'G', 'E', 'N', 'P', 'M', 'Y', 'H'])}{random.randint(10, 99)} {random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.randint(0, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "PT": lambda: f"{random.randint(1000, 9999)}-{random.randint(100, 999)}",
    "MT": lambda: f"{random.choice(['VLT', 'NXR', 'ZTN', 'HMR', 'SLM', 'FRN', 'ATD', 'MST'])} {random.randint(1000, 9999)}",
    "BN": lambda: f"{random.choice(['KA', 'KB', 'KC', 'KD', 'KE', 'KG', 'KH', 'KL', 'KM', 'KP', 'KT', 'KU', 'PA', 'PB', 'PC', 'PD', 'PE', 'PG', 'PH', 'PK', 'PL', 'PM', 'PN', 'PP', 'PS', 'PT', 'PU', 'PV', 'PW', 'PX', 'PY', 'PZ', 'TA', 'TB', 'TC', 'TD', 'TE', 'TG', 'TH', 'TK', 'TL', 'TM', 'TP', 'TQ', 'TR', 'TS', 'TT', 'TU', 'TV', 'TW', 'TX', 'TY', 'TZ'])} {random.randint(1000, 9999)}",
    "TW": lambda: f"{random.randint(100, 999)}{random.randint(10, 99)}",
    "OM": _format_3digit,
    "BH": _format_3digit,
    "PS": _format_3digit,
    "LS": _format_3digit,
    "MG": _format_3digit,
    "PG": _format_3digit,
    "FO": _format_3digit,
    "SV": lambda: f"{random.randint(1001, 9999)}",
    "GF": lambda: f"{random.randint(97300, 97399)}",
    "FK": lambda: f"{random.choice(['FIQQ', 'FIQQ'])} {random.randint(1, 2)}{random.choice('ZZ')}",
    "GS": lambda: f"{random.choice(['SIQQ', 'SIQQ'])} {random.randint(1, 2)}{random.choice('ZZ')}",
    "PF": lambda: f"{random.randint(98700, 98799)}",
    "PW": lambda: f"{random.randint(96940, 96941)}",
    "FM": lambda: f"{random.randint(96941, 96944)}",
    "MH": lambda: f"{random.randint(96960, 96970)}",
    "AS": lambda: f"{random.randint(96799, 96799)}",
    "GU": lambda: f"{random.randint(96910, 96932)}",
    "MP": lambda: f"{random.randint(96950, 96952)}",
    "VI": lambda: f"{random.randint(801, 851)}",
    "PR": lambda: f"{random.randint(601, 998)}",
    "BB": lambda: f"{random.choice(['BB'])}{random.randint(10000, 99999)}",
    "KY": lambda: f"{random.choice(['KY'])}{random.randint(1000, 9999)}-{random.randint(1000, 9999)}",
    "BM": lambda: f"{random.choice(['AA', 'AB', 'DD', 'DV', 'FL', 'GE', 'HS', 'MA', 'PB', 'PG', 'SN', 'SO', 'WK'])} {random.randint(10, 99)}",
    "TC": lambda: f"{random.choice(['TKCA'])} {random.randint(1000, 9999)}",
    "VG": lambda: f"{random.choice(['VG'])}{random.randint(1000, 9999)}",
    "AI": lambda: f"{random.choice(['AI-'])}{random.randint(1000, 9999)}",
    "MS": lambda: f"{random.choice(['MSR'])}{random.randint(1000, 9999)}",
    "MQ": lambda: f"{random.randint(97200, 97299)}",
    "BL": lambda: f"{random.randint(97100, 97199)}",
    "MF": lambda: f"{random.randint(97100, 97199)}",
    "PM": lambda: f"{random.randint(97500, 97599)}",
    "SH": lambda: f"{random.choice(['STHL', 'TDCU', 'ASCN'])} 1ZZ",
    "AC": lambda: f"{random.choice(['ASCN'])} 1ZZ",
    "TA": lambda: f"{random.choice(['TDCU'])} 1ZZ",
    "IO": lambda: f"{random.choice(['BBND'])} 1ZZ",
    "CX": lambda: f"{random.randint(6798, 6798)}",
    "CC": lambda: f"{random.randint(6799, 6799)}",
    "NF": lambda: f"{random.randint(2899, 2899)}",
    "TF": lambda: f"{random.randint(98400, 98499)}",
    "PN": lambda: f"{random.choice(['PCRN'])} 1ZZ",
    "AX": lambda: f"{random.randint(22000, 22999)}",
    "GL": lambda: f"{random.randint(3900, 3999)}",
    "GI": lambda: f"{random.choice(['GX11'])} 1AA",
    "AD": lambda: f"{random.choice(['AD'])}{random.randint(100, 999)}",
    "MC": lambda: f"{random.randint(98000, 98099)}",
    "SM": lambda: f"{random.choice(['47890', '47891', '47892', '47893', '47894', '47895', '47896', '47897', '47898', '47899'])}",
    "VA": lambda: f"{random.randint(120, 120)}",
    "LI": lambda: f"{random.randint(9485, 9498)}",
    "JE": lambda: f"{random.choice(['JE'])}{random.randint(1, 4)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')} {random.randint(1, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "GG": lambda: f"{random.choice(['GY'])}{random.randint(1, 10)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')} {random.randint(1, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "IM": lambda: f"{random.choice(['IM'])}{random.randint(1, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')} {random.randint(1, 9)}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}",
    "CL": lambda: f"{random.randint(1000000, 9999999)}",
    # Hong Kong has no postal-code system.
    "HK": lambda: "N/A",
    # Qatar has no postal-code system in general use.
    "QA": lambda: "",
    # UAE uses PO boxes, not a public street postcode.
    "AE": lambda: "",
}


def get_postal_code(iso_code: str) -> str:
    """
    Generate postal code for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code
    
    Returns:
        Formatted postal code string
    
    Note:
        Falls back to 5-digit format if country not supported
    """
    generator = POSTAL_FORMATS.get(iso_code.upper(), _format_5digit)
    return generator()
