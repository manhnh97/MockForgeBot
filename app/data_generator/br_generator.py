"""
Brazil (BR) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing states/cities/streets)
- City/Street -> exact CEP (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name, _generate_dob, get_deterministic_today


# Brazil administrative hierarchy (Estado -> Cidade -> Streets with specific CEP)
# Brazil CEP: 5 digits + hyphen + 3 digits (12345-678)
BR_ADMIN: Dict[str, Dict[str, Any]] = {
    "São Paulo": {
        "cep_ranges": [(1000, 5999)],
        "cities": {
            "São Paulo": {
                "Avenida Paulista": "01310-000",
                "Rua Augusta": "01301-000",
                "Avenida Brigadeiro Faria Lima": "01410-000",
                "Rua Oscar Freire": "01426-000",
                "Avenida Rebouças": "01410-001",
            },
            "Campinas": {
                "Avenida Norte-Sul": "01308-000",
                "Rua Barão de Jaguara": "01301-001",
                "Avenida Francisco Glicério": "01301-002",
            },
        },
    },
    "Rio de Janeiro": {
        "cep_ranges": [(20000, 28999)],
        "cities": {
            "Rio de Janeiro": {
                "Avenida Atlântica": "22010-000",
                "Rua do Ouvidor": "20040-000",
                "Avenida Copacabana": "22020-000",
                "Rua das Laranjeiras": "22240-000",
            },
            "Niterói": {
                "Avenida Ernani do Amaral Peixoto": "24020-000",
                "Rua da Conceição": "24020-001",
            },
        },
    },
    "Minas Gerais": {
        "cep_ranges": [(30000, 31999)],
        "cities": {
            "Belo Horizonte": {
                "Avenida Afonso Pena": "30130-000",
                "Rua da Bahia": "30160-000",
                "Avenida do Contorno": "30110-000",
            },
        },
    },
    "Rio Grande do Sul": {
        "cep_ranges": [(90000, 91999)],
        "cities": {
            "Porto Alegre": {
                "Avenida Borges de Medeiros": "90020-000",
                "Rua dos Andradas": "90020-001",
                "Avenida Ipiranga": "90000-000",
            },
        },
    },
}

# Brazilian names dataset - Extended for >=9/10 anti-fake naturalness
BR_NAMES = {
    "male": [
        # Popular modern Brazilian male names
        "João", "Pedro", "Lucas", "Gabriel", "Rafael", "Felipe", "Bruno",
        "Carlos", "André", "Thiago", "Marcos", "Rodrigo", "Daniel", "Ricardo",
        "Paulo", "Fernando", "Eduardo", "Gustavo", "Diego", "Leonardo",
        # Traditional Brazilian names
        "Antônio", "José", "Francisco", "Luiz", "Marcelo", "Roberto", "Sérgio", "Cláudio",
        "Renato", "Fábio", "Rogério", "Leandro", "Márcio", "Alexandre", "Henrique", "Vinícius",
        # Additional names
        "Caio", "Mateus", "Arthur", "Enzo", "Davi", "Bernardo", "Heitor", "Theo"
    ],
    "female": [
        # Popular modern Brazilian female names
        "Maria", "Ana", "Juliana", "Fernanda", "Patrícia", "Mariana", "Beatriz",
        "Camila", "Carolina", "Amanda", "Larissa", "Bruna", "Isabela", "Gabriela",
        "Laura", "Clara", "Sofia", "Valentina", "Isabella", "Manuela",
        # Traditional Brazilian names
        "Adriana", "Sandra", "Mônica", "Cláudia", "Cristiane", "Luciana", "Simone", "Andréia",
        "Rosana", "Carla", "Daniela", "Aline", "Renata", "Tatiana", "Letícia", "Priscila",
        # Additional names
        "Helena", "Alice", "Lívia", "Luana", "Vitória", "Giovanna", "Isadora", "Marina"
    ],
    "last": [
        # Most common Brazilian surnames
        "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves",
        "Pereira", "Lima", "Gomes", "Ribeiro", "Carvalho", "Almeida", "Martins",
        "Araújo", "Monteiro", "Mendes", "Barros", "Freitas", "Dias",
        # Additional common surnames
        "Correia", "Vieira", "Nascimento", "Moura", "Moreira", "Nunes", "Barbosa", "Costa",
        "Andrade", "Melo", "Teixeira", "Cardoso", "Pinto", "Azevedo", "Cavalcanti", "Machado",
        "Soares", "Campos", "Miranda", "Rocha", "Lopes", "Ramos", "Batista", "Fernandes"
    ],
}

# Brazil mobile phone prefixes (after +55): typically 9 digits starting with 9
BR_MOBILE_PREFIX = "9"


# Removed _generate_br_cep - CEPs are now exact per street


def _generate_br_phone(rng: random.Random) -> str:
    """Generate Brazil phone number: +55 + area code (2 digits) + 9 digits (mobile starts with 9)"""
    area_code = rng.choice(["11", "21", "31", "41", "47", "48", "51", "61", "71", "81", "85"])
    mobile_digit = BR_MOBILE_PREFIX
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return f"+55{area_code}{mobile_digit}{rest}"


def _generate_br_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(BR_NAMES["male"] if gender == "male" else BR_NAMES["female"])
    last1 = rng.choice(BR_NAMES["last"])
    last2 = rng.choice(BR_NAMES["last"])
    return f"{first} {last1} {last2}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28





def _validate_br_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for BR profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Brazil standards:
    - Full Name: Latin + Portuguese diacritics (á, ã, ç, ê, etc.) + spaces, 2-70 chars
      (Brazil names typically have first name + 2 surnames, but also accept 2+ parts)
    - State: Must be in BR_ADMIN (Brazil uses "State" / "Estado")
    - City: Must belong to state
    - Postal Code (CEP): Format NNNNN-NNN (5 digits + hyphen + 3 digits)
    - Phone: +55 + DDD (2 digits) + 9xxxxxxxx (9 digits, mobile must start with 9)
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Format "Rua/Avenida + name, number", supports Portuguese diacritics
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Latin + Portuguese diacritics + spaces, 2-70 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 70:
        return False
    
    # Regex: Latin alphabet + Portuguese diacritics + spaces
    # Portuguese special chars: À-ÖØ-öø-ÿ (includes á, ã, ç, ê, é, í, ó, ú, etc.)
    if not re.match(r'^[A-Za-zÀ-ÖØ-öø-ÿ\s]{2,70}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    # Brazil names typically have first name + 2 surnames (paternal + maternal)
    # But also accept 2 parts (first + last) for flexibility
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in BR_NAMES["male"]:
        return False
    if gender == "female" and first not in BR_NAMES["female"]:
        return False
    
    # Rule 3: State exists - Brazil uses "State" / "Estado"
    # Valid values: São Paulo, Rio de Janeiro, Minas Gerais, Rio Grande do Sul, etc.
    state = str(profile.get("state_or_region", "")).strip()
    if state not in BR_ADMIN:
        return False
    
    # Rule 4: City exists in state
    city = str(profile.get("city", "")).strip()
    if city not in BR_ADMIN[state]["cities"]:
        return False
    
    # Rule 5: Street exact match
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Extract street name: handle format "{street_name}, {number}" or "{street_name} {number}"
    if "," in street_address:
        # Format: "Rua da Bahia, 5762" -> "Rua da Bahia"
        street_name = street_address.split(",")[0].strip()
    else:
        # Format: "Avenida Paulista 1234" -> "Avenida Paulista"
        parts = street_address.split()
        if len(parts) < 2:
            return False
        if parts[-1].isdigit():
            street_name = " ".join(parts[:-1]).strip()
        else:
            street_name = " ".join(parts).strip()
    
    city_data = BR_ADMIN[state]["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code (CEP) - Format NNNNN-NNN (5 digits + hyphen + 3 digits)
    cep = str(profile.get("postal_code", "")).strip()
    
    # Normalize: accept NNNNNNNN too (without hyphen)
    if "-" not in cep:
        if len(cep) == 8 and cep.isdigit():
            cep = f"{cep[:5]}-{cep[5:]}"
        else:
            return False
    
    # Validate format: must be NNNNN-NNN
    if not re.match(r"^\d{5}-\d{3}$", cep):
        return False
    
    # Rule 7: CEP must match street exactly
    expected_cep = city_data[street_name]
    if cep != expected_cep:
        return False
    
    # Optional: range-check base (first 5 digits)
    cep_base = int(cep[:5])
    state_data = BR_ADMIN[state]
    cep_ranges = state_data["cep_ranges"]
    if not any(lo <= cep_base <= hi for lo, hi in cep_ranges):
        return False
    
    # Rule 8: Phone - Must be +55 + DDD (2 digits) + 9xxxxxxxx (9 digits)
    # Brazil mobile: +55 + area code (DDD, 2 digits) + 9xxxxxxxx (9 digits, starts with 9)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+55"):
        return False
    
    # Extract digits after +55
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 11 digits total (DDD 2 digits + 9 digits mobile)
    if len(phone_digits) != 11 or not phone_digits.isdigit():
        return False
    
    # DDD (first 2 digits) - area code
    ddd = phone_digits[:2]
    
    # Mobile number (last 9 digits) must start with 9
    mobile = phone_digits[2:]
    if mobile[0] != BR_MOBILE_PREFIX:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
        _today = today or date.today()
        age = _today.year - birth_date.year - ((_today.month, _today.day) < (birth_date.month, birth_date.day))
        
        # Age must be between 18 and 100
        if age < 18 or age > 100:
            return False
        
        # Check for invalid dates (e.g., Feb 29 in non-leap years)
        if birth_date.month == 2 and birth_date.day == 29:
            # Check if it's a leap year
            if not (birth_date.year % 4 == 0 and (birth_date.year % 100 != 0 or birth_date.year % 400 == 0)):
                return False
        
        # Date must not be in the future
        if birth_date > _today:
            return False
    except (ValueError, TypeError):
        return False
    
    return True


def generate_br_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won't drift)
    today = get_deterministic_today(seed)

    state = rng.choice(list(BR_ADMIN.keys()))
    state_data = BR_ADMIN[state]

    city = rng.choice(list(state_data["cities"].keys()))
    city_data = state_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    cep = city_data[street_name]  # exact, no variation

    gender = rng.choice(["male", "female"])
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)
    full_name = _generate_br_name(rng, gender)

    phone = _generate_br_phone(rng)

    street_number = rng.randint(1, 9999)
    street_address = f"{street_name}, {street_number}"

    profile = {
        "country_iso_code": "BR",
        "country_name": get_country_name("BR"),
        "full_name": full_name,
        "city": city,
        "state_or_region": state,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": cep,
    }

    if not _validate_br_profile(profile, today=today):
        raise RuntimeError("BR profile generation failed validation unexpectedly.")

    return profile


# Export CEP ranges for compatibility
BR_CEP_RANGES = {
    state: data["cep_ranges"]
    for state, data in BR_ADMIN.items()
}

