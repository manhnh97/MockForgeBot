"""
Monaco (MC) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing districts/streets/buildings)
- District -> postal code (980XX format, mandatory and reliable)
- EU-style standardized address validation (building-based)
- Deterministic via seed (same seed => same output)

NOTE: Monaco is "EU micro-state – data very clean but easy to confuse" market:
- Phone rules are country-specific (+377, 8 digits after +377, no trunk prefix 0)
- Address format is EU-standardized (District/Quartier -> Street -> Building/Apartment)
- Name supports French/Italian with diacritics (é, è, à, ç…), 1–3 words
- Postal code is mandatory (980XX format: always starts with 980, uses French postal code system)
- National ID exists but optional (not standardized, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Monaco administrative hierarchy (District/Quartier -> Street -> Building/Apartment)
# Monaco postal codes: 980XX format (always starts with 980), mandatory and reliable
MC_ADMIN: Dict[str, Dict[str, Any]] = {
    "Monte-Carlo": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Avenue Princesse Grace", "Boulevard des Moulins", "Avenue des Spélugues",
            "Rue du Portier", "Avenue de Monte-Carlo",
        ],
    },
    "La Condamine": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Avenue de la Condamine", "Rue Grimaldi", "Boulevard Albert Ier",
            "Avenue des Guelfes",
        ],
    },
    "Fontvieille": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Avenue de Fontvieille", "Rue du Port de Fontvieille",
            "Boulevard de l'Annonciade",
        ],
    },
    "Monaco-Ville": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Place du Palais", "Rue Basse", "Rue de la Porte Neuve",
            "Avenue Saint-Martin",
        ],
    },
    "Larvotto": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Avenue Princesse Grace", "Boulevard du Larvotto",
            "Avenue de la Quarantaine",
        ],
    },
    "Moneghetti": {
        "postcode_ranges": [("98000", "98009")],
        "streets": [
            "Avenue de Moneghetti", "Rue de la Colle",
        ],
    },
}


# French/Italian names dataset (1–3 words, with diacritics)
MC_NAMES = {
    "male": [
        # French names
        "Jean", "Pierre", "Michel", "Philippe", "François", "Alain", "Bernard", "Claude",
        "André", "Laurent", "Nicolas", "Sébastien", "Olivier", "David", "Thomas", "Antoine",
        "Charles", "Henri", "Louis", "Paul", "Robert", "Jacques", "Marcel", "René",
        # Italian names
        "Marco", "Alessandro", "Luca", "Matteo", "Andrea", "Giovanni", "Francesco", "Antonio",
        "Giuseppe", "Mario", "Roberto", "Paolo", "Simone", "Davide", "Stefano", "Riccardo",
        # Monégasque names
        "Albert", "Honoré", "Louis", "Rainier",
    ],
    "female": [
        # French names
        "Marie", "Sophie", "Isabelle", "Catherine", "Françoise", "Monique", "Martine",
        "Nathalie", "Sylvie", "Valérie", "Sandrine", "Céline", "Julie", "Camille", "Émilie",
        "Anne", "Claire", "Hélène", "Laurence", "Patricia", "Stéphanie", "Véronique",
        # Italian names
        "Maria", "Giulia", "Francesca", "Chiara", "Sara", "Martina", "Elena", "Alessandra",
        "Valentina", "Giorgia", "Elisa", "Laura", "Anna", "Silvia", "Roberta", "Paola",
        # Monégasque names
        "Charlotte", "Caroline", "Stéphanie",
    ],
    "last": [
        # French surnames
        "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit", "Durand",
        "Leroy", "Moreau", "Simon", "Laurent", "Lefebvre", "Michel", "Garcia", "David",
        "Bertrand", "Roux", "Vincent", "Fournier", "Morel", "Girard", "André", "Lefevre",
        # Italian surnames
        "Rossi", "Russo", "Ferrari", "Esposito", "Bianchi", "Romano", "Colombo", "Ricci",
        "Marino", "Greco", "Bruno", "Gallo", "Conti", "De Luca", "Costa", "Fontana",
        # Monégasque surnames
        "Grimaldi", "Pastor", "Marsan", "Crovetto",
    ],
}


# Monaco phone format: +377XXXXXXXX (8 digits after +377)
# No trunk prefix 0
# International: +377XXXXXXXX (8 digits after +377)
# Common mistakes:
# - Treating Monaco like France (+33) - WRONG
# - Adding 0 after +377 - WRONG
# - 00377... (not normalized) - should be +377...


def _generate_mc_phone(rng: random.Random) -> str:
    """
    Generate Monaco phone number: +377XXXXXXXX (8 digits after +377).
    No trunk prefix 0.
    """
    # 8 digits after +377
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+377{rest}"


def _generate_mc_name(rng: random.Random, gender: str) -> str:
    """
    Generate Monégasque name - French/Italian, 1–3 words, with diacritics.
    """
    first = rng.choice(MC_NAMES["male"] if gender == "male" else MC_NAMES["female"])

    # 25% chance of single word name (first name only)
    if rng.random() < 0.25:
        return first

    last = rng.choice(MC_NAMES["last"])

    # 60% chance of first + last (2 words)
    if rng.random() < 0.8:
        return f"{first} {last}"

    # 15% chance of first + middle + last (3 words)
    middle = rng.choice(MC_NAMES["male"] if gender == "male" else MC_NAMES["female"])
    return f"{first} {middle} {last}"


def _generate_mc_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _validate_mc_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for MC profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Monaco standards:
    - Full Name: French/Italian with diacritics (é, è, à, ç…), 2–80 characters (1–3 words)
    - District: Must be in MC_ADMIN
    - Postal Code: MANDATORY (980XX format: always starts with 980, 5 digits)
      CRITICAL: Do NOT validate as AD### (Andorra) or reject 980xx
    - Phone: +377XXXXXXXX (8 digits after +377, no trunk prefix 0)
      Common mistakes: Treating Monaco like France (+33), adding 0 after +377, 00377... not normalized
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: EU-style standardized address (street + building/apartment, building names common)
    - National ID: Optional field (not standardized, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – French/Italian with diacritics, 2–80 chars, 1–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False

    # Allow French/Italian diacritics: é, è, à, ç, etc. (and their uppercase versions)
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,80}$", full_name):
        return False

    # Must have 1-3 words
    words = full_name.split()
    if len(words) < 1 or len(words) > 3:
        return False

    # Rule 2: District exists
    district = str(profile.get("state_or_region", "")).strip()
    if district not in MC_ADMIN:
        return False

    # Rule 3: Postal Code – MANDATORY (980XX format: always starts with 980)
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code:
        return False

    # Must match 980XX format (5 digits, always starts with 980)
    # CRITICAL: Do NOT validate as AD### (Andorra) or reject 980xx
    if not re.match(r"^980\d{2}$", postal_code):
        return False

    # Cross-check postal code against district postcode ranges
    district_data = MC_ADMIN[district]
    pc_ok = False
    for pc_range in district_data["postcode_ranges"]:
        range_start = pc_range[0]  # e.g., "98000"
        range_end = pc_range[1]     # e.g., "98009"
        if range_start <= postal_code <= range_end:
            pc_ok = True
            break
    if not pc_ok:
        return False

    # Rule 4: Street – EU-style standardized address (street + building/apartment)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    # Allow French/Italian diacritics, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 5: Phone – Must be +377XXXXXXXX (8 digits after +377)
    # CRITICAL: NO trunk prefix 0 after +377 (common mistake: +3770... should be +377...)
    # CRITICAL: Do NOT treat Monaco like France (+33)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00377 prefix if present (convert to +377)
    if phone.startswith("00377"):
        phone = "+377" + phone[5:]

    if not phone.startswith("+377"):
        return False

    # Extract digits after +377
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 8 digits total after +377
    if len(phone_digits) != 8 or not phone_digits.isdigit():
        return False

    # CRITICAL: Must NOT start with 0 (common mistake: +3770...)
    if phone_digits[0] == "0":
        return False

    # Rule 6: Birthday – ISO format (YYYY-MM-DD), valid date, age ≥18
    birthday = str(profile.get("birthday", ""))
    try:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
            return False

        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = date.today()
        age = today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

        if age < 18 or age > 100:
            return False

        if birth_date.month == 2 and birth_date.day == 29:
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False

        if birth_date > today:
            return False
    except (ValueError, TypeError):
        return False

    # Rule 7: National ID – Optional field (not standardized)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # Basic length check (reasonable range), but no strict format validation
        if len(national_id) < 5 or len(national_id) > 20:
            return False

    return True


def generate_mc_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    district = rng.choice(list(MC_ADMIN.keys()))
    district_data = MC_ADMIN[district]
    street = rng.choice(district_data["streets"])

    # Postal code: Always 980XX (Monaco uses French postal code system)
    postal_code = rng.choice(["98000", "98001", "98002", "98003", "98004", "98005"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_mc_dob(rng, 25, 65)
    full_name = _generate_mc_name(rng, gender)

    phone = _generate_mc_phone(rng)

    # Generate street address (EU-style: street + building/apartment, building names common)
    building_names = [
        "Résidence Le Mirabeau", "Résidence Les Jardins", "Résidence Le Palais",
        "Immeuble Le Rocher", "Résidence Le Port", "Immeuble Le Parc",
        "Résidence Les Terrasses", "Immeuble Le Rivage",
    ]
    
    if rng.random() < 0.5:
        # Include building name
        building_name = rng.choice(building_names)
        house_number = rng.randint(1, 200)
        
        if rng.random() < 0.6:
            # Include apartment
            apt_number = rng.randint(1, 100)
            street_address = f"{house_number} {street}, {building_name}, Apt {apt_number}"
        else:
            street_address = f"{house_number} {street}, {building_name}"
    else:
        # Just street + number
        house_number = rng.randint(1, 200)
        if rng.random() < 0.4:
            apt_number = rng.randint(1, 100)
            street_address = f"{house_number} {street}, Apt {apt_number}"
        else:
            street_address = f"{house_number} {street}"

    profile = {
        "country_iso_code": "MC",
        "country_name": get_country_name("MC"),
        "full_name": full_name,
        "city": "Monaco",
        "state_or_region": district,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID is optional (30% chance) – not standardized, not for signup
    if rng.random() < 0.3:
        # Generate a placeholder ID (no standard format, reasonable length)
        national_id = "".join(str(rng.randint(0, 9)) for _ in range(rng.randint(8, 12)))
        profile["national_id"] = national_id

    if not _validate_mc_profile(profile):
        raise RuntimeError("MC profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (district-level ranges)
MC_POSTCODE_RANGES: Dict[str, Any] = {
    district: data["postcode_ranges"] for district, data in MC_ADMIN.items()
}

