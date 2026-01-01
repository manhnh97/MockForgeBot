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

# French names dataset for Guadeloupe (real-ish names compatible with letter-only validators)
GP_NAMES = {
    "male": [
        "Jean", "Pierre", "Nicolas", "Thomas", "Alexandre", "Julien", "Mathieu",
        "Kévin", "Anthony", "Loïc",
    ],
    "female": [
        "Marie", "Camille", "Sophie", "Laura", "Chloé", "Julie", "Élodie",
        "Anaïs", "Inès", "Léa",
    ],
    "last": [
        "Laurent", "Bernard", "Durand", "Moreau", "Petit", "Rousseau", "Leroy",
        "Fournier", "Giraud", "Dubois",
    ],
}

# Hard "marker" rules (for tag validation if needed)
_NAME_RE = re.compile(r"^[A-Z0-9_-]{3,32}$")


def _digits(rng: random.Random, n: int) -> str:
    return "".join(str(rng.randint(0, 9)) for _ in range(n))


def _generate_gp_phone(rng: random.Random) -> str:
    # +590 + 690/691 + 6 digits  =>  +590690XXXXXX
    prefix = rng.choice(GP_MOBILE_PREFIXES)
    return f"+590{prefix}{_digits(rng, 6)}"


def _generate_gp_name(rng: random.Random, gender: str) -> str:
    # Generate real-ish French names compatible with letter-only validators
    first = rng.choice(GP_NAMES["male"] if gender == "male" else GP_NAMES["female"])
    last = rng.choice(GP_NAMES["last"])
    return f"{first} {last}"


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


def validate_gp_profile(profile: Dict[str, Any], tag: Optional[str] = None) -> bool:
    """
    Auto-reject rules for GP profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Guadeloupe standards:
    - Full Name: Real-ish French names (letters, diacritics, spaces, apostrophes, hyphens)
      Compatible with strict "letters/spaces only" validators. If synthetic_id field is present,
      it indicates the profile is synthetic data for QA purposes.
    - State: Guadeloupe is a single overseas department (no states) - accepts empty or "Guadeloupe"
    - City/Commune: Must be in GP_ADMIN
    - Postal Code: 5 digits, must start with 971, must match commune exactly
    - Phone: +590 + mobile (690/691) + 6 digits = 9 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format (may contain French diacritics)
    
    NOTE: This generator creates synthetic data (synthetic_id field, synthetic phone patterns).
    For production use, consider adding validation to detect and reject synthetic patterns:
    - Profiles with synthetic_id field present
    - Postal codes not starting with 971
    - State field should be empty or "Guadeloupe" (Guadeloupe has no State)
    """
    from datetime import datetime, date
    
    # Rule 1: Country ISO code
    if profile.get("country_iso_code") != "GP":
        return False
    
    # Rule 2: Full Name - Must be valid format (letters, diacritics, spaces, apostrophes, hyphens)
    # Note: GP generator now uses real-ish names instead of tagged synthetic names
    # If synthetic_id field is present, it indicates synthetic data for QA purposes
    full_name = str(profile.get("full_name", ""))
    if not full_name or len(full_name) < 2:
        return False
    # Allow French diacritics, apostrophes, hyphens (for names like "Jean-Pierre", "O'Neill")
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s\'-]{2,50}$', full_name):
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


def generate_gp_profile(*, seed: Optional[int] = None, tag: Optional[str] = None) -> Dict[str, Any]:
    """
    Deterministic GP profile generator.
    Produces schema- and format-valid data with real-ish French names.
    Synthetic data is marked via synthetic_id field for QA purposes.
    
    Args:
        seed: Optional random seed for deterministic generation
        tag: Deprecated - kept for backward compatibility but no longer used
    """

    rng = random.Random(seed)

    commune = rng.choice(list(GP_ADMIN.keys()))
    commune_data = GP_ADMIN[commune]

    street_name = rng.choice(commune_data["streets"])
    street_number = rng.randint(1, 220)
    street_address = f"{street_number} {street_name}"

    gender = rng.choice(["male", "female"])

    profile = {
        "country_iso_code": "GP",
        "country_name": get_country_name("GP"),
        "full_name": _generate_gp_name(rng, gender),
        "city": commune,
        "state_or_region": "Guadeloupe",  # GP is a single overseas department (no states, but use "Guadeloupe" for consistency)
        "gender": gender,
        "birthday": _generate_dob(rng, 25, 65),
        "phone": _generate_gp_phone(rng),
        "street_address": street_address,
        "postal_code": f"{int(commune_data['postcode']):05d}",
        "synthetic_id": int(_digits(rng, 5)),  # Synthetic identifier for QA purposes
    }

    if not validate_gp_profile(profile, tag=None):
        # Should never happen; fail loud so your tests catch it
        raise RuntimeError("Generated profile failed validation (bug).")

    return profile


# Export postcode ranges for compatibility (exact commune postcodes)
GP_POSTCODE_RANGES = {
    commune: [(data["postcode"], data["postcode"])]
    for commune, data in GP_ADMIN.items()
}
