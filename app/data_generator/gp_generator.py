"""
Guadeloupe (GP) data generator.

Goal:
- Deterministic (seedable)
- Schema-correct and format-correct
- CLEARLY synthetic (tagged), not suitable for real-world identity / verification
- No "state" field for GP (single overseas department)
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Optional

from .base import get_country_name


# Commune -> postcode + streets (real place names, but output is tagged)
GP_ADMIN = {
    "Pointe-à-Pitre": {
        "postcode": 97110,
        "streets": [
            "Rue Frébault", "Rue de la République", "Boulevard Légitimus",
            "Rue Schoelcher", "Rue de Nozières", "Avenue de la Victoire",
        ],
    },
    "Basse-Terre": {
        "postcode": 97100,
        "streets": [
            "Rue du Docteur Cabre", "Rue de la République", "Boulevard du Général de Gaulle",
            "Rue Victor Hugo", "Rue de la Liberté", "Avenue Félix Éboué",
        ],
    },
    "Les Abymes": {
        "postcode": 97139,
        "streets": [
            "Rue de la République", "Avenue de l'Europe", "Rue de la Paix",
            "Boulevard de la Rénovation", "Rue de la Résistance",
        ],
    },
    "Baie-Mahault": {
        "postcode": 97122,
        "streets": [
            "Rue de la République", "Avenue de la Liberté", "Rue Victor Schoelcher",
            "Boulevard de la Paix", "Rue de la Résistance",
        ],
    },
    "Le Gosier": {
        "postcode": 97190,
        "streets": [
            "Rue de la Plage", "Avenue de la Mer", "Rue de la République",
            "Boulevard de la Marina", "Rue des Palmiers",
        ],
    },
    "Sainte-Anne": {
        "postcode": 97180,
        "streets": [
            "Rue de la Plage", "Avenue de la Mer", "Rue de la République",
            "Boulevard de la Marina", "Rue des Cocotiers",
        ],
    },
    "Le Moule": {
        "postcode": 97160,
        "streets": [
            "Rue de la République", "Avenue de la Liberté", "Rue Victor Schoelcher",
            "Boulevard de la Paix", "Rue de la Résistance",
        ],
    },
    "Sainte-Rose": {
        "postcode": 97115,
        "streets": [
            "Rue de la République", "Avenue de la Liberté", "Rue de la Paix",
            "Boulevard de la Mer", "Rue des Flamboyants",
        ],
    },
}

# GP mobile format (common): +590 690 xx xx xx or +590 691 xx xx xx
# We'll generate +590 + (690/691) + 6 digits
GP_MOBILE_PREFIXES = ("690", "691")

# Hard "marker" rules (keeps it clearly synthetic)
_NAME_RE = re.compile(r"^[A-Z0-9_-]{3,32}$")


def _digits(rng: random.Random, n: int) -> str:
    return "".join(str(rng.randint(0, 9)) for _ in range(n))


def _generate_gp_phone(rng: random.Random) -> str:
    # +590 + 690/691 + 6 digits  =>  +590690XXXXXX
    prefix = rng.choice(GP_MOBILE_PREFIXES)
    return f"+590{prefix}{_digits(rng, 6)}"


def _generate_gp_name(rng: random.Random, tag: str) -> str:
    # Clearly synthetic; avoids "realistic" personal names
    # Example: SYNTHETIC GP USER 042981
    return f"{tag} GP USER {_digits(rng, 6)}"


def _generate_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    year = date.today().year - rng.randint(min_age, max_age)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    return f"{year}-{month:02d}-{day:02d}"


def _normalize_street_only(street_address: str) -> str:
    # Remove leading house number and punctuation so we can match to a known street
    s = street_address.strip()
    s = re.sub(r"^\s*\d+\s*[,-]?\s*", "", s)  # leading "123 " or "123,"
    s = re.sub(r"\s+", " ", s).strip()
    return s


def validate_gp_profile(profile: Dict[str, Any], tag: str) -> bool:
    """
    Auto-reject rules for GP profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Guadeloupe standards:
    - Full Name: Allows synthetic data (tagged) for QA, may contain numbers
    - State: Guadeloupe has NO State - must be empty or "Guadeloupe" (for compatibility)
    - City/Commune: Must be in GP_ADMIN
    - Postal Code: 5 digits, must start with 971, must match commune exactly
    - Phone: +590 + mobile (690/691) + 6 digits = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format (may contain French diacritics)
    
    NOTE: This generator creates synthetic data (tagged prefix, synthetic phone patterns).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Names containing tag prefix, USER, numbers
    - Postal codes not starting with 971
    - State field should be empty (Guadeloupe has no State)
    """
    from datetime import datetime, date
    
    # Rule 1: Country ISO code
    if profile.get("country_iso_code") != "GP":
        return False
    
    # Rule 2: Tag (must appear in full_name for synthetic data)
    full_name = str(profile.get("full_name", ""))
    if tag not in full_name:
        return False
    
    # Rule 3: City/Commune exists
    commune = str(profile.get("city", "")).strip()
    if commune not in GP_ADMIN:
        return False
    
    # Rule 4: State - Guadeloupe has NO State
    # Must be empty or "Guadeloupe" (for compatibility)
    state = str(profile.get("state_or_region", "")).strip()
    if state not in ("", "Guadeloupe"):
        return False
    
    # Rule 5: Postal Code - Must be 5 digits, start with 971, match commune exactly
    postcode = str(profile.get("postal_code", "")).strip()
    if not re.fullmatch(r"\d{5}", postcode):
        return False
    
    # Must start with 971 (Guadeloupe département code)
    if not postcode.startswith("971"):
        return False
    
    # Must match commune postcode exactly
    if int(postcode) != int(GP_ADMIN[commune]["postcode"]):
        return False
    
    # Rule 6: Phone - Must be +590 + mobile (690/691) + 6 digits
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+590"):
        return False
    
    # Extract digits after +590
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    
    # Format: +590 + (690/691) + 6 digits = 9 digits total
    if not re.fullmatch(r"(690|691)\d{6}", phone_digits):
        return False
    
    # Rule 7: Street - Must match exact known street (ignoring leading number)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    street_only = _normalize_street_only(street_address)
    if street_only not in GP_ADMIN[commune]["streets"]:
        return False
    
    # Rule 8: Gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in ("male", "female"):
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", birthday):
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


def generate_gp_profile(*, seed: Optional[int] = None, tag: str) -> Dict[str, Any]:
    """
    Deterministic GP profile generator.
    Produces schema- and format-valid data, but clearly synthetic via `tag`.
    """
    if not _NAME_RE.fullmatch(tag):
        raise ValueError("tag must be 3-32 chars, A-Z 0-9 _ - only (no spaces/accents).")

    rng = random.Random(seed)

    commune = rng.choice(list(GP_ADMIN.keys()))
    commune_data = GP_ADMIN[commune]

    street_name = rng.choice(commune_data["streets"])
    street_number = rng.randint(1, 220)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "GP",
        "country_name": get_country_name("GP"),
        "full_name": _generate_gp_name(rng, tag),
        "city": commune,
        "state_or_region": "",  # GP has no states
        "gender": rng.choice(["male", "female"]),
        "birthday": _generate_dob(rng, 25, 65),
        "phone": _generate_gp_phone(rng),
        "street_address": street_address,
        "postal_code": f"{int(commune_data['postcode']):05d}",
    }

    if not validate_gp_profile(profile, tag=tag):
        # Should never happen; fail loud so your tests catch it
        raise RuntimeError("Generated profile failed validation (bug).")

    return profile


# Export postcode ranges for compatibility (exact commune postcodes)
GP_POSTCODE_RANGES = {
    commune: [(data["postcode"], data["postcode"])]
    for commune, data in GP_ADMIN.items()
}
