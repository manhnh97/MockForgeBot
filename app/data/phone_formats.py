"""
phone_formats.py

Country-specific phone number generators (mobile-first).
Designed for fake data generation with realistic, modern formats.
Safe for form testing & bot usage.

Author: MockForgeBot
"""

import random
from typing import Callable, Optional


# =========================
# Helper utilities
# =========================

# Territories with no assigned calling code (research stations, uninhabited).
_NO_CALLING_CODE = {"AQ", "BV", "GS", "HM", "PN", "TF", "UM"}

# Territories whose numbers are issued from a parent plan. libphonenumber
# attributes every valid number to the parent, never to the territory.
_PARENT_REGION = {
    "AX": "FI", "BL": "GP", "MF": "GP", "CC": "AU", "CX": "AU",
    "EH": "MA", "SJ": "NO", "VA": "IT",
}

_example_cache: dict[str, Optional[tuple]] = {}


def _example_template(iso: str):
    """Return (calling_code, national_significant_number) for a country, cached."""
    iso = iso.upper()
    if iso in _example_cache:
        return _example_cache[iso]
    template = None
    try:
        import phonenumbers
        from phonenumbers import PhoneNumberType
        from phonenumbers.phonenumberutil import (
            country_code_for_region,
            example_number,
            example_number_for_type,
        )
        cc = country_code_for_region(iso)
        example = (
            example_number_for_type(iso, PhoneNumberType.MOBILE)
            or example_number(iso)
        )
        if cc and example and example.national_number:
            template = (int(cc), str(example.national_number))
    except Exception:
        template = None
    _example_cache[iso] = template
    return template


def _random_from_pattern(pattern: str, attempts: int = 80) -> Optional[str]:
    """Draw a national number that matches a phonenumbers regex, or None.

    Uses rstr when it is installed. Otherwise walks a small subset of the
    syntax these patterns actually use: digits, \\d, [], |, and groups.
    """
    if not pattern:
        return None
    try:
        import rstr
        for _ in range(6):
            value = rstr.xeger(pattern)
            if value and value.isdigit():
                return value
    except Exception:
        pass

    import re
    compiled = None
    try:
        compiled = re.compile("^(?:" + pattern + ")$")
    except re.error:
        return None

    def _walk(src: str, pos: int = 0):
        out = []
        while pos < len(src):
            ch = src[pos]
            if ch == "\\":
                if pos + 1 < len(src) and src[pos + 1] == "d":
                    out.append(str(random.randint(0, 9)))
                    pos += 2
                else:
                    return None, pos
            elif ch == "(":
                depth = 1
                i = pos + 1
                while i < len(src) and depth:
                    if src[i] == "(":
                        depth += 1
                    elif src[i] == ")":
                        depth -= 1
                    i += 1
                inner = src[pos + 1:i - 1]
                if inner.startswith("?:"):
                    inner = inner[2:]
                choice = random.choice(inner.split("|")) if "|" in inner else inner
                piece, _ = _walk(choice)
                if piece is None:
                    return None, pos
                out.append(piece)
                pos = i
            elif ch == "[":
                end = src.find("]", pos)
                if end < 0:
                    return None, pos
                body = src[pos + 1:end]
                options = []
                j = 0
                while j < len(body):
                    if j + 2 < len(body) and body[j + 1] == "-" and body[j] != "\\":
                        options.extend(chr(c) for c in range(ord(body[j]), ord(body[j + 2]) + 1))
                        j += 3
                    else:
                        options.append(body[j])
                        j += 1
                options = [o for o in options if o.isdigit()]
                if not options:
                    return None, pos
                out.append(random.choice(options))
                pos = end + 1
            elif ch == "{":
                end = src.find("}", pos)
                if end < 0 or not out:
                    return None, pos
                spec = src[pos + 1:end]
                if "," in spec:
                    a, b = spec.split(",", 1)
                    lo = int(a) if a else 0
                    hi = int(b) if b else lo
                else:
                    lo = hi = int(spec)
                count = random.randint(lo, max(lo, hi))
                last = out[-1]
                # {n} after a group applies to the group once already emitted,
                # so only the extra copies are single digits of the same length.
                if len(last) > 1:
                    extra = "".join(str(random.randint(0, 9)) for _ in range(len(last) * max(0, count - 1)))
                    out.append(extra)
                else:
                    out[-1] = last * count
                pos = end + 1
            elif ch.isdigit():
                out.append(ch)
                pos += 1
            elif ch in "|)":
                break
            else:
                return None, pos
        return "".join(out), pos

    for _ in range(attempts):
        top = random.choice(pattern.split("|")) if pattern.count("|") and not pattern.startswith("(") else pattern
        # Split only on top-level alternation.
        parts = []
        buf = []
        depth = 0
        for ch in pattern:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            if ch == "|" and depth == 0:
                parts.append("".join(buf))
                buf = []
            else:
                buf.append(ch)
        parts.append("".join(buf))
        chosen = random.choice([p for p in parts if p]) if parts else pattern
        value, _ = _walk(chosen)
        if value and compiled.match(value):
            return value
    return None


def generate_realistic_phone(iso_code: str, attempts: int = 40) -> str:
    """
    Build an E.164 number for a country.

    Uses the real calling code and the length of a published example number,
    then keeps the first valid candidate. Countries with no calling code
    (Antarctica and a few uninhabited territories) return an empty string.
    """
    iso = (iso_code or "").upper()
    if iso in _NO_CALLING_CODE:
        return ""

    template = _example_template(iso)
    if not template:
        return f"+{rand_digits(2)}{rand_digits(8)}"

    cc, national = template

    # Prefer a number drawn from the country's published mobile pattern.
    # Narrow plans (territories, shared calling codes) reject random tails.
    try:
        from phonenumbers import PhoneMetadata
        meta = PhoneMetadata.metadata_for_region(iso)
        pattern = ""
        if meta and meta.mobile and meta.mobile.national_number_pattern:
            pattern = meta.mobile.national_number_pattern
        elif meta and meta.general_desc and meta.general_desc.national_number_pattern:
            pattern = meta.general_desc.national_number_pattern
        if pattern:
            import phonenumbers
            from phonenumbers import PhoneNumberFormat
            # Shared calling codes (AX/FI, CC/AU, VA/IT, ...) need several draws
            # before one is attributed to this territory rather than the parent.
            for _ in range(12):
                drawn = _random_from_pattern(pattern)
                if not drawn:
                    break
                candidate = f"+{cc}{drawn}"
                try:
                    parsed = phonenumbers.parse(candidate, iso)
                except Exception:
                    continue
                region = phonenumbers.region_code_for_number(parsed)
                accepted = region == iso or region == _PARENT_REGION.get(iso)
                if phonenumbers.is_valid_number(parsed) and accepted:
                    return phonenumbers.format_number(parsed, PhoneNumberFormat.E164)
    except Exception:
        pass
    # Keep only the leading 1-2 digits (the operator/area hint). Copying a
    # longer slice of the published example often lands on a reserved test range.
    prefix_len = 1 if len(national) <= 6 else 2
    prefix = national[:prefix_len]
    tail_len = max(1, len(national) - prefix_len)

    try:
        import phonenumbers
        from phonenumbers import PhoneNumberFormat
    except Exception:
        phonenumbers = None
        PhoneNumberFormat = None

    for i in range(max(1, attempts)):
        # Nudge the example itself on the first try so well-known samples
        # are not copied verbatim, then randomise the subscriber portion.
        if i == 0 and tail_len >= 2:
            tail = national[prefix_len:-1] + str((int(national[-1]) + 1) % 10)
        else:
            tail = rand_digits(tail_len)
        candidate = f"+{cc}{prefix}{tail}"
        if phonenumbers is None:
            return candidate
        try:
            parsed = phonenumbers.parse(candidate, iso)
            if phonenumbers.is_valid_number(parsed) and phonenumbers.region_code_for_number(parsed) in (iso, None):
                return phonenumbers.format_number(parsed, PhoneNumberFormat.E164)
        except Exception:
            continue

    # Last resort: the published example, clearly a synthetic stand-in.
    return f"+{cc}{national}"


def rand_digits(n: int) -> str:
    """
    Generate a string of n random digits.
    
    Args:
        n: Number of digits to generate
    
    Returns:
        String of n random digits (0-9)
    """
    return "".join(str(random.randint(0, 9)) for _ in range(n))


# =========================
# Phone generators (STRICT)
# =========================

def phone_vn() -> str:
    """
    Generate Vietnam mobile phone number.
    Format: +84 xxx xxx xxx
    """
    return f"+84 {rand_digits(3)} {rand_digits(3)} {rand_digits(3)}"


def phone_us_ca(code: str) -> str:
    """
    Generate NANP (North American Numbering Plan) phone number.
    Format: +{code} {area}-{exchange}-{subscriber}
    
    Args:
        code: Country calling code (e.g., "1" for US/CA)
    
    Note:
        Area & exchange cannot start with 0 or 1
    """
    area = random.randint(201, 999)
    exchange = random.randint(201, 999)
    subscriber = random.randint(1000, 9999)
    return f"+{code} {area}-{exchange}-{subscriber}"


def phone_gb() -> str:
    # UK mobile: +44 7xxx xxxxxx
    return f"+44 7{random.randint(100,999)} {rand_digits(6)}"


def phone_de() -> str:
    # Germany mobile: +49 15x / 16x / 17x
    prefix = random.choice(["15", "16", "17"])
    return f"+49 {prefix}{random.randint(0,9)} {rand_digits(7)}"


def phone_fr() -> str:
    # France mobile: +33 6 xx xx xx xx or +33 7 xx xx xx xx
    prefix = random.choice(["6", "7"])
    return f"+33 {prefix} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)}"


def phone_jp() -> str:
    # Japan mobile: +81 70/80/90 xxxx xxxx
    prefix = random.choice(["70", "80", "90"])
    return f"+81 {prefix}-{rand_digits(4)}-{rand_digits(4)}"


def phone_kr() -> str:
    # South Korea mobile: +82 10 xxxx xxxx
    return f"+82 10-{rand_digits(4)}-{rand_digits(4)}"


def phone_ge() -> str:
    """
    Georgia mobile: +995 5xx xx xx xx
    """
    return f"+995 5{random.randint(0,9)} {rand_digits(2)} {rand_digits(2)} {rand_digits(2)}"

def phone_cn() -> str:
    # China mobile: +86 13x / 15x / 18x
    prefix = random.choice(["13", "15", "18"])
    return f"+86 {prefix}{random.randint(0,9)}{rand_digits(8)}"


def phone_sg() -> str:
    # Singapore mobile: +65 8xxx xxxx / 9xxx xxxx
    prefix = random.choice(["8", "9"])
    return f"+65 {prefix}{rand_digits(3)} {rand_digits(4)}"


def phone_th() -> str:
    # Thailand mobile: +66 8x / 9x xxxx xxxx
    prefix = random.choice(["8", "9"])
    return f"+66 {prefix}{random.randint(0,9)} {rand_digits(4)} {rand_digits(4)}"


def phone_in() -> str:
    # India mobile: +91 9xxxxxxxxx
    return f"+91 {random.choice(['9','8','7','6'])}{rand_digits(9)}"


def phone_br() -> str:
    # Brazil mobile: +55 xx 9xxxx xxxx
    area = random.randint(11, 99)
    return f"+55 {area} 9{rand_digits(4)} {rand_digits(4)}"


def phone_mx() -> str:
    # Mexico mobile: +52 xxx xxx xxxx
    return f"+52 {rand_digits(3)} {rand_digits(3)} {rand_digits(4)}"


def phone_ae() -> str:
    # UAE mobile: +971 5x xxx xxxx
    return f"+971 5{random.randint(0,9)} {rand_digits(3)} {rand_digits(4)}"


def phone_mm() -> str:
    # Myanmar mobile: +95 9xxxxxxxxx
    return f"+95 9{rand_digits(8)}"


def phone_gr() -> str:
    # Greece mobile: +30 6xxxxxxxxx or +30 9xxxxxxxxx
    prefix = random.choice(["6", "9"])
    return f"+30 {prefix}{rand_digits(9)}"


# =========================
# Registry
# =========================

PHONE_GENERATORS: dict[str, Callable[[], str]] = {
    "VN": phone_vn,
    "US": lambda: phone_us_ca("1"),
    "CA": lambda: phone_us_ca("1"),
    "GB": phone_gb,
    "DE": phone_de,
    "FR": phone_fr,
    "JP": phone_jp,
    "KR": phone_kr,
    "GE": phone_ge,
    "CN": phone_cn,
    "SG": phone_sg,
    "TH": phone_th,
    "IN": phone_in,
    "BR": phone_br,
    "MX": phone_mx,
    "AE": phone_ae,
    # =========================
    # Additional popular countries
    # =========================
    "IT": lambda: phone_us_ca("39"),
    "ES": lambda: phone_us_ca("34"),
    "NL": lambda: phone_us_ca("31"),
    "SE": lambda: phone_us_ca("46"),
    "PL": lambda: phone_us_ca("48"),
    "DK": lambda: phone_us_ca("45"),
    "FI": lambda: phone_us_ca("358"),
    "NO": lambda: phone_us_ca("47"),
    "AT": lambda: phone_us_ca("43"),
    "CH": lambda: phone_us_ca("41"),
    "PT": lambda: phone_us_ca("351"),
    "BE": lambda: phone_us_ca("32"),
    "RO": lambda: phone_us_ca("40"),
    "HU": lambda: phone_us_ca("36"),
    "CZ": lambda: phone_us_ca("420"),
    "SA": lambda: phone_us_ca("966"),
    "QA": lambda: phone_us_ca("974"),
    "KW": lambda: phone_us_ca("965"),
    "OM": lambda: phone_us_ca("968"),
    "BH": lambda: phone_us_ca("973"),
    "IL": lambda: phone_us_ca("972"),
    "EG": lambda: phone_us_ca("20"),
    "NG": lambda: phone_us_ca("234"),
    "KE": lambda: phone_us_ca("254"),
    "MA": lambda: phone_us_ca("212"),
    "TN": lambda: phone_us_ca("216"),
    "ZA": lambda: phone_us_ca("27"),
    "GH": lambda: phone_us_ca("233"),
    "ET": lambda: phone_us_ca("251"),
    "PK": lambda: phone_us_ca("92"),
    "BD": lambda: phone_us_ca("880"),
    "LK": lambda: phone_us_ca("94"),
    "NP": lambda: phone_us_ca("977"),
    "UA": lambda: phone_us_ca("380"),
    "PH": lambda: phone_us_ca("63"),
    "MY": lambda: phone_us_ca("60"),
    "MM": phone_mm,
    "GR": phone_gr,
    "TW": lambda: phone_us_ca("886"),
}


# =========================
# Public API
# =========================

def get_phone_number(iso_code: str) -> str:
    """
    Generate a realistic mobile phone number for a country.
    
    Args:
        iso_code: ISO 3166-1 alpha-2 country code (e.g., "US", "VN", "DE")
    
    Returns:
        Formatted phone number string with country code
    
    Note:
        Falls back to generic format if country not supported
    """
    iso = iso_code.upper()
    generator = PHONE_GENERATORS.get(iso)

    if generator:
        return generator()

    # Realistic fallback: real country calling code + a national number
    # whose length matches a published example (mobile preferred).
    return generate_realistic_phone(iso)
