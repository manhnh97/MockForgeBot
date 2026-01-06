"""
Germany (DE) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing Bundesländer/cities/streets)
- City/Street -> exact PLZ (no +/- variation)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name, _generate_dob, get_deterministic_today


# Germany administrative hierarchy (Bundesland -> City -> Streets with specific postcodes)
# Each street has a specific postcode for accuracy
# Germany postcodes (PLZ): 5 digits
DE_ADMIN: Dict[str, Dict[str, Any]] = {
    "Berlin": {
        "postcode_ranges": [(10115, 14199)],
        "cities": {
            "Berlin": {
                "Friedrichstraße": 10117,
                "Unter den Linden": 10117,
                "Karl-Marx-Allee": 10178,
                "Potsdamer Straße": 10785,
                "Kurfürstendamm": 10719,
                "Alexanderplatz": 10178,
                "Oranienburger Straße": 10117,
                "Prenzlauer Allee": 10405,
            }
        },
    },
    "Bayern": {
        "postcode_ranges": [(80331, 81929), (90402, 90491), (86150, 86152)],  # include Augsburg subset for range check
        "cities": {
            "München": {
                "Leopoldstraße": 80802,
                "Sonnenstraße": 80331,
                "Ludwigstraße": 80539,
                "Maximilianstraße": 80539,
                "Marienplatz": 80331,
                "Sendlinger Straße": 80331,
                "Theatinerstraße": 80539,
            },
            "Nürnberg": {
                "Königstraße": 90402,
                "Fürther Straße": 90429,
                "Lorenzer Straße": 90402,
                "Hauptmarkt": 90403,
            },
            "Augsburg": {
                "Maximilianstraße": 86150,
                "Annastraße": 86150,
                "Hoher Weg": 86152,
            },
        },
    },
    "Nordrhein-Westfalen": {
        "postcode_ranges": [(50667, 51149), (40210, 40629), (44137, 44139)],  # include Dortmund subset for range check
        "cities": {
            "Köln": {
                "Hohestraße": 50667,
                "Aachener Straße": 50674,
                "Venloer Straße": 50823,
                "Schildergasse": 50667,
                "Neumarkt": 50667,
                "Breite Straße": 50667,
            },
            "Düsseldorf": {
                "Königsallee": 40212,
                "Schadowstraße": 40212,
                "Heinrich-Heine-Allee": 40213,
                "Bolkerstraße": 40213,
            },
            "Dortmund": {
                "Westenhellweg": 44137,
                "Kampstraße": 44137,
                "Hansastraße": 44137,
            },
        },
    },
    "Hamburg": {
        "postcode_ranges": [(20095, 22769)],
        "cities": {
            "Hamburg": {
                "Reeperbahn": 20359,
                "Mönckebergstraße": 20095,
                "Jungfernstieg": 20354,
                "Spitalerstraße": 20095,
                "Neuer Wall": 20354,
                "Große Bleichen": 20354,
            }
        },
    },
    "Baden-Württemberg": {
        "postcode_ranges": [(70173, 70629), (68159, 68309)],
        "cities": {
            "Stuttgart": {
                "Königstraße": 70173,
                "Neckarstraße": 70173,
                "Hauptstätter Straße": 70178,
                "Calwer Straße": 70173,
            },
            "Mannheim": {
                "Planken": 68161,
                "Breite Straße": 68159,
                "Kaiserring": 68159,
            },
        },
    },
    "Niedersachsen": {
        "postcode_ranges": [(30159, 30669), (38100, 38126), (30451, 30451)],  # include Limmer Straße PLZ
        "cities": {
            "Hannover": {
                "Georgstraße": 30159,
                "Kröpcke": 30159,
                "Steintor": 30159,
                "Limmer Straße": 30451,
            },
            "Braunschweig": {
                "Bohlweg": 38100,
                "Schlossstraße": 38100,
                "Breite Straße": 38100,
            },
        },
    },
    "Hessen": {
        "postcode_ranges": [(60311, 60599), (34117, 34134)],
        "cities": {
            "Frankfurt am Main": {
                "Zeil": 60313,
                "Goethestraße": 60313,
                "Kaiserstraße": 60311,
                "Große Eschenheimer Straße": 60313,
            },
            "Kassel": {
                "Königsplatz": 34117,
                "Obere Königsstraße": 34117,
                "Untere Königsstraße": 34117,
            },
        },
    },
}

# German names dataset - Extended for >=9/10 anti-fake naturalness
DE_NAMES = {
    "male": [
        # Popular modern German male names
        "Max", "Paul", "Lukas", "Jonas", "Felix", "Leon", "Tobias",
        "Noah", "Emil", "Anton", "Theo", "Ben", "Finn", "Henry",
        "Elias", "Louis", "Milan", "Matteo", "Liam", "Julian",
        # Traditional German names
        "Hans", "Peter", "Karl", "Klaus", "Werner", "Helmut", "Wolfgang", "Günther",
        "Franz", "Fritz", "Otto", "Heinrich", "Wilhelm", "Friedrich", "Rudolf", "Gerhard",
        # Additional modern names
        "Niklas", "Moritz", "David", "Alexander", "Sebastian", "Maximilian", "Florian", "Daniel"
    ],
    "female": [
        # Popular modern German female names
        "Anna", "Marie", "Laura", "Lena", "Sophie", "Lea", "Julia",
        "Emma", "Mia", "Hannah", "Emilia", "Lina", "Clara", "Mila",
        "Amelie", "Ella", "Frieda", "Ida", "Luisa", "Mathilda",
        # Traditional German names
        "Ursula", "Ingrid", "Helga", "Gerda", "Elisabeth", "Margarete", "Charlotte", "Hildegard",
        "Renate", "Brigitte", "Monika", "Heike", "Petra", "Susanne", "Sabine", "Claudia",
        # Additional modern names
        "Johanna", "Leonie", "Nele", "Alina", "Katharina", "Sarah", "Lisa", "Nina"
    ],
    "last": [
        # Most common German surnames
        "Müller", "Schmidt", "Schneider", "Fischer", "Weber", "Meyer", "Wagner", "Becker",
        "Schulz", "Hoffmann", "Schäfer", "Koch", "Bauer", "Richter", "Klein", "Wolf",
        "Schröder", "Neumann", "Schwarz", "Zimmermann",
        # Additional common surnames
        "Braun", "Krüger", "Hofmann", "Hartmann", "Lange", "Schmitz", "Werner", "Krause",
        "Meier", "Lehmann", "Schmid", "Schulze", "Maier", "Köhler", "Herrmann", "König",
        "Walter", "Mayer", "Huber", "Kaiser", "Fuchs", "Peters", "Lang", "Scholz"
    ],
}

# Germany mobile phone prefixes (after +49): 15x/16x/17x
DE_MOBILE_PREFIX = [
    "151", "152", "155", "157", "159", "160", "162", "163",
    "170", "171", "172", "173", "174", "175", "176", "177", "178", "179",
]

# Pick any stable anchor you like for seeded determinism.
# You can also remove this constant and require the caller to pass `today`.
DE_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)


def _generate_de_phone(rng: random.Random) -> str:
    # Use fixed length to avoid edge-case validators; 11 digits after +49 is common and safe.
    prefix = rng.choice(DE_MOBILE_PREFIX)  # 3 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))  # total after +49 = 11 digits
    return f"+49{prefix}{rest}"


def _generate_de_name(rng: random.Random, gender: str) -> str:
    first = rng.choice(DE_NAMES["male"] if gender == "male" else DE_NAMES["female"])
    last = rng.choice(DE_NAMES["last"])
    return f"{first} {last}"





def _validate_de_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for DE profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Germany standards:
    - Full Name: Latin + German diacritics (ä, ö, ü, ß) + spaces, 2-50 chars
    - Bundesland: Must be in DE_ADMIN (Germany uses "Bundesland" / "State")
    - City: Must belong to Bundesland
    - Postal Code (PLZ): 5 digits, must match exact street and be within Bundesland range
    - Phone: +49 + mobile (15x/16x/17x) + 8 digits = 11 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Street name + house number format, supports German diacritics (ä, ö, ü, ß)
    """
    import re
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin + German diacritics + spaces, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Latin alphabet + German diacritics + spaces
    # German special chars: ä, ö, ü, ß/ẞ (both uppercase and lowercase)
    if not re.match(r'^[A-Za-zÄÖÜäöüßẞ\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 2:
        return False
    
    first = name_parts[0]
    if gender == "male" and first not in DE_NAMES["male"]:
        return False
    if gender == "female" and first not in DE_NAMES["female"]:
        return False
    
    # Rule 3: Bundesland exists - Germany uses "Bundesland" / "State"
    # Valid values: Berlin, Bayern, Nordrhein-Westfalen, Hamburg, etc.
    bundesland = str(profile.get("state_or_region", "")).strip()
    if bundesland not in DE_ADMIN:
        return False
    
    bundesland_data = DE_ADMIN[bundesland]
    
    # Rule 4: City exists in Bundesland
    city = str(profile.get("city", "")).strip()
    if city not in bundesland_data["cities"]:
        return False
    
    # Rule 5: Street exact match (generator is "{street} {number}")
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    parts = street_address.split()
    if len(parts) < 2:
        return False
    
    # Validate house number: digits-only, 1-220 (matches generator)
    house = parts[-1]
    if not house.isdigit():
        return False
    house_int = int(house)
    if not (1 <= house_int <= 220):
        return False
    
    street_name = " ".join(parts[:-1])  # all but house number
    
    city_data = bundesland_data["cities"][city]
    if street_name not in city_data:
        return False
    
    # Rule 6: Postal Code (PLZ) - Must be 5 digits
    plz = str(profile.get("postal_code", "")).strip()
    if len(plz) != 5 or not plz.isdigit():
        return False
    plz_int = int(plz)
    
    # Rule 7: Exact PLZ mapping - postal code must match exact street
    expected_plz = int(city_data[street_name])
    if plz_int != expected_plz:
        return False
    
    # Rule 8: PLZ must be within Bundesland range(s)
    if not any(lo <= plz_int <= hi for lo, hi in bundesland_data["postcode_ranges"]):
        return False
    
    # Rule 9: Phone - Must be +49 + mobile (15x/16x/17x) + 8 digits
    # Germany mobile: domestic 015x/016x/017x, international +4915x/+4916x/+4917x
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+49"):
        return False
    
    # Extract digits after +49
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # Must be 11 digits total (mobile 15x/16x/17x + 8 more digits)
    if len(phone_digits) != 11 or not phone_digits.isdigit():
        return False
    
    # First 3 digits must be in DE_MOBILE_PREFIX (15x/16x/17x)
    if phone_digits[:3] not in DE_MOBILE_PREFIX:
        return False
    
    # Rule 10: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
    birthday = str(profile.get("birthday", ""))
    try:
        # Check format: YYYY-MM-DD
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', birthday):
            return False
        
        birth_date = datetime.strptime(birthday, "%Y-%m-%d").date()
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


def generate_de_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    # Deterministic today anchor for seeded runs (so age validation won\'t drift)
    today = get_deterministic_today(seed)

    # Freeze 'today' for seeded determinism; keep real today for non-seeded randomness.

    bundesland = rng.choice(list(DE_ADMIN.keys()))
    bundesland_data = DE_ADMIN[bundesland]

    city = rng.choice(list(bundesland_data["cities"].keys()))
    city_data = bundesland_data["cities"][city]

    street_name = rng.choice(list(city_data.keys()))
    plz = f"{int(city_data[street_name]):05d}"

    gender = rng.choice(["male", "female"])
    full_name = _generate_de_name(rng, gender)

    phone = _generate_de_phone(rng)
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)

    street_number = rng.randint(1, 220)
    street_address = f"{street_name} {street_number}"

    profile = {
        "country_iso_code": "DE",
        "country_name": get_country_name("DE"),
        "full_name": full_name,
        "city": city,
        "state_or_region": bundesland,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": plz,
    }

    if not _validate_de_profile(profile, today=today):
        raise RuntimeError("DE profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility
DE_POSTCODE_RANGES = {bundesland: data["postcode_ranges"] for bundesland, data in DE_ADMIN.items()}
