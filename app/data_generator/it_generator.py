"""
Italy (IT) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/streets)
- City/Street -> exact CAP (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name, _generate_dob, get_deterministic_today


# Italy administrative hierarchy (Regione -> Città -> Streets with specific CAP)
# Italy CAP: 5 digits
IT_ADMIN: Dict[str, Dict[str, Any]] = {
    "Lombardia": {
        "cap_ranges": [(20000, 26999)],
        "cities": {
            "Milano": {
                "Via Dante": 20121,
                "Corso Vittorio Emanuele": 20122,
                "Via Brera": 20121,
                "Corso di Porta Romana": 20122,
                "Via Montenapoleone": 20121,
            },
            "Bergamo": {
                "Via XX Settembre": 24121,
                "Via Tasso": 24121,
            },
        },
    },
    "Lazio": {
        "cap_ranges": [(0, 1999)],  # Covers 00xxx, 0xxxx forms when int-parsed (e.g., 00186 -> 186)
        "cities": {
            "Roma": {
                "Via del Corso": 186,
                "Via dei Fori Imperiali": 184,
                "Via Veneto": 187,
                "Via Nazionale": 184,
                "Piazza Navona": 186,
            },
        },
    },
    "Toscana": {
        "cap_ranges": [(50000, 59999)],
        "cities": {
            "Firenze": {
                "Via de' Tornabuoni": 50123,
                "Piazza della Signoria": 50122,
                "Via del Corso": 50122,
            },
        },
    },
    "Veneto": {
        "cap_ranges": [(30000, 36999)],
        "cities": {
            "Venezia": {
                "Calle Larga XXII Marzo": 30124,
                "Rialto": 30125,
            },
        },
    },
}

# Italian names dataset - Extended for >=9/10 anti-fake naturalness
IT_NAMES = {
    "male": [
        # Popular modern Italian male names
        "Francesco", "Alessandro", "Lorenzo", "Leonardo", "Mattia", "Andrea",
        "Gabriele", "Tommaso", "Riccardo", "Edoardo", "Giuseppe", "Antonio",
        "Marco", "Giovanni", "Luca", "Matteo", "Davide", "Simone", "Federico", "Diego",
        # Traditional Italian names
        "Mario", "Paolo", "Roberto", "Pietro", "Stefano", "Carlo", "Alberto", "Massimo",
        "Gianluca", "Filippo", "Nicola", "Claudio", "Emanuele", "Fabio", "Giorgio", "Enrico",
        # Additional names
        "Michele", "Vincenzo", "Salvatore", "Domenico", "Bruno", "Luigi", "Franco", "Sergio"
    ],
    "female": [
        # Popular modern Italian female names
        "Sofia", "Giulia", "Aurora", "Alice", "Ginevra", "Emma", "Giorgia",
        "Greta", "Beatrice", "Anna", "Francesca", "Chiara", "Sara", "Martina",
        "Elena", "Valentina", "Noemi", "Alessia", "Elisa", "Vittoria",
        # Traditional Italian names
        "Maria", "Paola", "Roberta", "Giovanna", "Lucia", "Rosa", "Angela", "Teresa",
        "Patrizia", "Monica", "Simona", "Federica", "Silvia", "Barbara", "Cristina", "Laura",
        # Additional names
        "Claudia", "Daniela", "Elisabetta", "Arianna", "Camilla", "Nicole", "Serena", "Veronica"
    ],
    "last": [
        # Most common Italian surnames
        "Rossi", "Russo", "Ferrari", "Esposito", "Bianchi", "Romano", "Colombo",
        "Ricci", "Marino", "Greco", "Bruno", "Gallo", "Conti", "De Luca",
        "Costa", "Fontana", "Caruso", "Mancini", "Rizzo", "Lombardi",
        # Additional common surnames
        "Moretti", "Barbieri", "Marchetti", "Leone", "Valentini", "Fabbri", "Rinaldi", "Santoro",
        "Serra", "Pellegrini", "Villa", "Rizzi", "Martini", "Benedetti", "Giordano", "De Santis",
        "Testa", "Riva", "Palumbo", "Parisi", "Gatti", "Orlando", "Vitale", "Ferraro"
    ],
}

# Italy mobile phone prefixes (after +39): typically 10 digits starting with 3
IT_MOBILE_PREFIX = "3"


def _generate_it_phone(rng: random.Random) -> str:
    """Generate Italy phone number: +39 + 10 digits (mobile starts with 3)"""
    mobile_digit = IT_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(9))
    return f"+39{mobile_digit}{rest}"


def _generate_it_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(IT_NAMES["male"] if gender == "male" else IT_NAMES["female"])
    last = rng.choice(IT_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28





def _validate_it_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for IT profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Italy standards:
    - Full Name: Latin + Italian diacritics (à, è, ì, ò, ù), 2-50 characters
    - Region: Must be in IT_ADMIN (Italy uses "Region" not "State")
    - City: Must belong to region
    - Postal Code (CAP): 5 digits, must match street and region
    - Phone: +39 + 10 digits, mobile starts with 3
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Via/Street name + civic number format
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Italian diacritics, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + Italian diacritics + spaces
    # Italian special chars: à, è, ì, ò, ù (both uppercase and lowercase)
    # Using Unicode range À-ÖØ-öø-ÿ which includes Italian diacritics
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in IT_NAMES["male"]:
        return False
    if gender == "female" and first not in IT_NAMES["female"]:
        return False
    
    # Rule 3: Region exists - Italy uses "Region" not "State"
    region = str(profile.get("state_or_region", "")).strip()
    if region not in IT_ADMIN:
        return False
    
    # Rule 4: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in IT_ADMIN[region]["cities"]:
        return False
    
    # Rule 5: Postal Code (CAP) - Must be 5 digits
    cap = str(profile.get("postal_code", "")).strip()
    if len(cap) != 5 or not cap.isdigit():
        return False
    cap_int = int(cap)
    
    # Validate CAP is in region cap_ranges
    region_data = IT_ADMIN[region]
    cap_matches = False
    for lo, hi in region_data["cap_ranges"]:
        if lo <= cap_int <= hi:
            cap_matches = True
            break
    
    if not cap_matches:
        return False
    
    # Rule 6: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Extract street name (everything except last part which should be civic number)
    street_name = " ".join(parts[:-1])
    
    city_data = IT_ADMIN[region]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 7: CAP must match street
    expected_cap = city_data[street_name]
    if cap_int != expected_cap:
        return False
    
    # Rule 8: Phone - Must be +39 + 10 digits (mobile starts with 3)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+39"):
        return False
    
    # Extract digits after +39
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # Mobile must start with 3
    if phone_digits[0] != IT_MOBILE_PREFIX:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        today = today or date.today()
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


def generate_it_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    - Pass today for deterministic date-dependent fields (DOB, age validation)
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won\'t drift)
    today = get_deterministic_today(seed)

    region = rng.choice(list(IT_ADMIN.keys()))
    region_data = IT_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    cap = f"{city_data[street_name]:05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_it_name(rng, gender)

    phone = _generate_it_phone(rng)
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)

    street_number = rng.randint(1, 200)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "IT",
        "country_name": get_country_name("IT"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": cap,
    }

    if not _validate_it_profile(profile, today=today):
        raise RuntimeError("IT profile generation failed validation unexpectedly.")

    return profile


# Export CAP ranges for compatibility
IT_CAP_RANGES = {
    region: data["cap_ranges"]
    for region, data in IT_ADMIN.items()
}

