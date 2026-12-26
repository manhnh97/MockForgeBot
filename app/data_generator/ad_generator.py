# ad_generator.py
"""
Andorra (AD) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing parishes/towns/streets)
- Parish -> Town -> postal code (ADNNN format, mandatory and reliable)
- EU-style standardized address validation
- Deterministic via seed (same seed => same output)
"""
import os
import random
import warnings
from datetime import date
from typing import Dict, Any, Optional, Tuple

from .base import get_country_name, _generate_dob, get_deterministic_today

# -------------------------
# Andorra admin hierarchy
# -------------------------

AD_ADMIN: Dict[str, Dict[str, Any]] = {
    "Andorra la Vella": {
        "postcode_ranges": [("AD500", "AD599")],
        "towns": {"Andorra la Vella": {"postcodes": ["AD500", "AD501", "AD502", "AD503"]}},
        "streets": [
            "Av. Meritxell", "Carrer de la Vall", "Carrer del Consell",
            "Carrer de la Font", "Carrer de la Plaça",
        ],
    },
    "Escaldes-Engordany": {
        "postcode_ranges": [("AD700", "AD799")],
        "towns": {"Escaldes-Engordany": {"postcodes": ["AD700", "AD701", "AD702"]}},
        "streets": [
            "Av. Carlemany", "Carrer de la Unió", "Carrer del Prat Gran",
            "Carrer de la Farga", "Av. de les Escoles",
        ],
    },
    "Encamp": {
        "postcode_ranges": [("AD200", "AD299")],
        "towns": {"Encamp": {"postcodes": ["AD200", "AD201"]}},
        "streets": [
            "Av. François Mitterrand", "Carrer Major", "Carrer de les Escoles",
            "Carrer del Prat", "Carrer de la Mosquera",
        ],
    },
    "La Massana": {
        "postcode_ranges": [("AD400", "AD499")],
        "towns": {"La Massana": {"postcodes": ["AD400", "AD401"]}},
        "streets": [
            "Av. Sant Antoni", "Carrer de les Boïgues", "Carrer del Prat",
            "Carrer de la Plana", "Carrer del Pont",
        ],
    },
    "Ordino": {
        "postcode_ranges": [("AD300", "AD399")],
        "towns": {"Ordino": {"postcodes": ["AD300", "AD301"]}},
        "streets": [
            "Carrer Major", "Carrer de la Unió", "Carrer de la Font",
            "Carrer del Prat", "Carrer del Riu",
        ],
    },
    "Canillo": {
        "postcode_ranges": [("AD100", "AD199")],
        "towns": {"Canillo": {"postcodes": ["AD100", "AD101"]}},
        "streets": [
            "Carretera General", "Carrer Major", "Carrer de l'Església",
            "Carrer del Prat", "Carrer de la Vall",
        ],
    },
    "Sant Julià de Lòria": {
        "postcode_ranges": [("AD600", "AD699")],
        "towns": {"Sant Julià de Lòria": {"postcodes": ["AD600", "AD601"]}},
        "streets": [
            "Av. Rocafort", "Carrer Major", "Carrer de la Unió",
            "Carrer de la Font", "Carrer del Prat",
        ],
    },
}

# -------------------------
# Name datasets
# -------------------------

AD_NAMES = {
    "male": [
        "Joan","Jordi","Marc","Pau","Oriol","Arnau","Pol","Jan",
        "Albert","Roger","Carles","Lluís","Miquel","Antoni","Francesc",
        "Ramon","Josep","Pere","Jaume","Xavier","Àlex","Èric","Òscar",
        "José","Carlos","Luis","Juan","Miguel","Francisco","Antonio","Manuel",
        "Pedro","Roberto","Fernando","Ricardo","Daniel","Alejandro","Eduardo",
        "Jean","Pierre","Michel","Philippe","François","Alain","Bernard","Claude",
        "André","Laurent","Nicolas","Sébastien","Olivier","David","Thomas",
    ],
    "female": [
        "Maria","Anna","Laura","Cristina","Sandra","Marta","Núria","Aina",
        "Clàudia","Júlia","Laia","Paula","Carla","Sofia","Elena","Irene",
        "Àngels","Montserrat","Carme","Dolors","Teresa","Rosa","Mercè",
        "María","Ana","Carmen","Laura","Patricia","Sandra","Andrea","Mónica",
        "Gabriela","Diana","Paula","Claudia","Elena","Isabel","Lucía","Rosa",
        "Marie","Sophie","Isabelle","Catherine","Françoise","Monique","Martine",
        "Nathalie","Sylvie","Valérie","Sandrine","Céline","Julie","Camille",
    ],
    "last": [
        "Garcia","Martínez","López","González","Rodríguez","Fernández","Pérez",
        "Sánchez","Ramírez","Torres","Flores","Gómez","Díaz","Cruz","Morales",
        "Ortiz","Gutiérrez","Ramos","Moreno","Muñoz","Álvarez","Romero",
        "Hernández","Vargas","Mendoza","Castro","Delgado","Vásquez","Guerrero",
        "Reyes","Herrera","Méndez","Soto","Vega","Castillo","Navarro",
        "Martin","Bernard","Dubois","Thomas","Robert","Richard","Petit",
        "Durand","Leroy","Moreau","Simon","Laurent","Lefebvre","Michel",
    ],
}

# -------------------------
# Dataset validation
# -------------------------

def _validate_ad_admin_consistency() -> Tuple[bool, list[str]]:
    errors: list[str] = []
    all_postcodes: Dict[str, Tuple[str, str]] = {}
    all_ranges: list[Tuple[str, int, int]] = []

    for parish_name, parish_data in AD_ADMIN.items():
        towns = parish_data.get("towns", {})
        if not towns:
            errors.append(f"Parish '{parish_name}' has no towns defined")
            continue

        ranges = parish_data.get("postcode_ranges", [])
        if not ranges:
            errors.append(f"Parish '{parish_name}' has no postcode_ranges defined")
            continue

        for range_start, range_end in ranges:
            if not (isinstance(range_start, str) and isinstance(range_end, str)):
                errors.append(f"Invalid range type in parish '{parish_name}': {range_start}-{range_end}")
                continue
            if not (range_start.startswith("AD") and len(range_start) == 5):
                errors.append(f"Invalid range_start '{range_start}' in parish '{parish_name}'")
                continue
            if not (range_end.startswith("AD") and len(range_end) == 5):
                errors.append(f"Invalid range_end '{range_end}' in parish '{parish_name}'")
                continue

            try:
                start_num = int(range_start[2:])
                end_num = int(range_end[2:])
            except ValueError:
                errors.append(f"Non-numeric range in parish '{parish_name}': {range_start}-{range_end}")
                continue

            if start_num > end_num:
                errors.append(f"Range start > end in parish '{parish_name}': {range_start}-{range_end}")
                continue
            all_ranges.append((parish_name, start_num, end_num))

        for town_name, town_data in towns.items():
            pcs = town_data.get("postcodes", [])
            if not pcs:
                errors.append(f"Town '{town_name}' in parish '{parish_name}' has no postcodes")
                continue

            for postcode in pcs:
                if not (isinstance(postcode, str) and postcode.startswith("AD") and len(postcode) == 5):
                    errors.append(f"Invalid postcode '{postcode}' in town '{town_name}' (parish '{parish_name}')")
                    continue
                try:
                    pc_num = int(postcode[2:])
                except ValueError:
                    errors.append(f"Non-numeric postcode '{postcode}' in town '{town_name}'")
                    continue

                in_range = False
                for rs, re_ in ranges:
                    try:
                        s = int(rs[2:])
                        e = int(re_[2:])
                        if s <= pc_num <= e:
                            in_range = True
                            break
                    except Exception:
                        continue
                if not in_range:
                    errors.append(
                        f"Postcode '{postcode}' in town '{town_name}' (parish '{parish_name}') "
                        f"not in parish ranges {ranges}"
                    )

                if postcode in all_postcodes:
                    p2, t2 = all_postcodes[postcode]
                    errors.append(
                        f"Duplicate postcode '{postcode}' used in '{t2}' (parish '{p2}') and '{town_name}' (parish '{parish_name}')"
                    )
                else:
                    all_postcodes[postcode] = (parish_name, town_name)

        streets = parish_data.get("streets", [])
        if not streets:
            errors.append(f"Parish '{parish_name}' has no streets list (required for country-isolated streets)")
        else:
            if not all(isinstance(s, str) and s.strip() for s in streets):
                errors.append(f"Parish '{parish_name}' has invalid street entries")

    # Overlap check for ranges
    for i, (p1, s1, e1) in enumerate(all_ranges):
        for j, (p2, s2, e2) in enumerate(all_ranges):
            if i >= j:
                continue
            if max(s1, s2) <= min(e1, e2):
                errors.append(f"Overlapping ranges: '{p1}'[{s1}-{e1}] overlaps '{p2}'[{s2}-{e2}]")

    return (len(errors) == 0), errors

_VALIDATE_ON_IMPORT = (__debug__ and os.getenv("VALIDATE_DATASETS_ON_IMPORT", "1") == "1")
if _VALIDATE_ON_IMPORT:
    warnings.filterwarnings("once", category=RuntimeWarning, module=__name__)
    ok, errs = _validate_ad_admin_consistency()
    if not ok:
        display = errs[:10] + ([f"... and {len(errs)-10} more error(s)"] if len(errs) > 10 else [])
        warnings.warn("AD_ADMIN data inconsistency detected:\n" + "\n".join(display), RuntimeWarning, stacklevel=2)

# -------------------------
# Generators
# -------------------------

def _generate_ad_phone(rng: random.Random) -> str:
    """Andorra phone: +376 + 6 digits, first digit after +376 must be 1-9."""
    first = str(rng.randint(1, 9))
    rest5 = "".join(str(rng.randint(0, 9)) for _ in range(5))
    return f"+376{first}{rest5}"

def _ad_word(rng: random.Random, pool) -> str:
    """One name token. Compound entries such as 'Jean Pierre' count as one token."""
    for _ in range(12):
        word = rng.choice(pool).strip()
        if word and " " not in word:
            return word
    return rng.choice(pool).split()[0]


def _generate_ad_name(rng: random.Random, gender: str) -> str:
    """Andorra name: 2 words, diacritics allowed. Validator allows at most 3."""
    pool = AD_NAMES["male"] if gender == "male" else AD_NAMES["female"]
    first = _ad_word(rng, pool)
    last = _ad_word(rng, AD_NAMES["last"])
    return f"{first} {last}"

def _generate_ad_street_address(rng: random.Random, parish: str) -> str:
    """
    EU-style standardized address:
    Street + house number, optional apartment (use 'pis' only; avoid US 'apt').
    Country-isolated: streets are parish-specific.
    """
    streets = AD_ADMIN[parish]["streets"]
    street = rng.choice(streets)
    house_number = rng.randint(1, 200)

    if rng.random() < 0.30:
        # Apartment: prefer Catalan 'pis'
        apt_number = rng.randint(1, 50)
        return f"{street} {house_number}, pis {apt_number}"

    return f"{street} {house_number}"

# -------------------------
# Validation
# -------------------------

def _validate_ad_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    import re
    from datetime import datetime as _dt, date as _date

    # Full name
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ\s'-]{2,80}$", full_name):
        return False
    words = full_name.split()
    # Require 2–3 words for AD full name (first + last, optional middle)
    if len(words) < 2 or len(words) > 3:
        return False

    # Parish + town
    parish = str(profile.get("state_or_region", "")).strip()
    if parish not in AD_ADMIN:
        return False
    city = str(profile.get("city", "")).strip()
    parish_data = AD_ADMIN[parish]
    if city not in parish_data["towns"]:
        return False

    # Postal code
    postal_code = str(profile.get("postal_code", "")).strip()
    if not postal_code or not re.match(r"^AD\d{3}$", postal_code):
        return False
    if postal_code not in parish_data["towns"][city]["postcodes"]:
        return False

    # Postal in parish range
    try:
        pc_num = int(postal_code[2:])
        pc_ok = False
        for rs, re_ in parish_data["postcode_ranges"]:
            if int(rs[2:]) <= pc_num <= int(re_[2:]):
                pc_ok = True
                break
        if not pc_ok:
            return False
    except Exception:
        return False

    # Street (must include digit)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False
    if not re.match(r"^[A-Za-zÀ-ÖØ-öø-ÿ0-9\s/.,-]{5,200}$", street_address):
        return False
    if not re.search(r"\d", street_address):
        return False

    # Phone
    phone = str(profile.get("phone", "")).strip()
    if phone.startswith("00376"):
        phone = "+376" + phone[5:]
    if not phone.startswith("+376"):
        return False
    phone_digits = phone[4:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 6 or not phone_digits.isdigit():
        return False
    if phone_digits[0] == "0":
        return False

    # Birthday
    birthday = str(profile.get("birthday", "")).strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", birthday):
        return False
    try:
        birth_date = _dt.strptime(birthday, "%Y-%m-%d").date()
        _today = today or _date.today()
        age = _today.year - birth_date.year - ((_today.month, _today.day) < (birth_date.month, birth_date.day))
        if age < 18 or age > 100:
            return False
        if birth_date > _today:
            return False
        if birth_date.month == 2 and birth_date.day == 29:
            y = birth_date.year
            if not (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)):
                return False
    except Exception:
        return False

    # National ID optional
    nid = profile.get("national_id", "")
    nid = nid.strip() if isinstance(nid, str) else ""
    if nid and (len(nid) < 5 or len(nid) > 20):
        return False

    return True

# -------------------------
# Public API
# -------------------------

def generate_ad_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won't drift)
    today = get_deterministic_today(seed)

    parish = rng.choice(list(AD_ADMIN.keys()))
    parish_data = AD_ADMIN[parish]

    town = rng.choice(list(parish_data["towns"].keys()))
    postal_code = rng.choice(parish_data["towns"][town]["postcodes"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_dob(rng, min_age=18, max_age=65, reference_date=today)
    full_name = _generate_ad_name(rng, gender)
    phone = _generate_ad_phone(rng)
    street_address = _generate_ad_street_address(rng, parish)

    profile: Dict[str, Any] = {
        "country_iso_code": "AD",
        "country_name": get_country_name("AD"),
        "full_name": full_name,
        "city": town,
        "state_or_region": parish,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID optional (30%)
    if rng.random() < 0.3:
        length = rng.randint(8, 12)
        profile["national_id"] = "".join(str(rng.randint(0, 9)) for _ in range(length))

    if not _validate_ad_profile(profile, today=today):
        raise RuntimeError("AD profile generation failed validation unexpectedly.")

    return profile

AD_POSTCODE_RANGES: Dict[str, Any] = {parish: data["postcode_ranges"] for parish, data in AD_ADMIN.items()}

__all__ = ["generate_ad_profile", "AD_POSTCODE_RANGES", "_validate_ad_profile"]
