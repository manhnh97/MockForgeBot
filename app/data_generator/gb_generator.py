"""
United Kingdom (GB) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing counties/cities/streets)
- City -> postcode AREA is deterministic & validated
- Uses strict UK postcode regex (valid structure)
- Exact street match (no substring)
- Deterministic via seed (same seed => same output)
"""
import random
import re
from typing import Dict, Any, Optional
from datetime import date

from .base import get_country_name, _generate_dob, get_deterministic_today


GB_ADMIN: Dict[str, Any] = {
    "England": {
        "postcode_areas": ["SW", "NW", "SE", "NE", "W", "E", "N", "S", "EC", "WC", "M", "B", "L", "LS", "S"],
        "counties": {
            "Greater London": {
                "cities": {
                    "London": ["Oxford Street", "Regent Street", "Bond Street", "Piccadilly", "Baker Street", "Fleet Street", "Downing Street"],
                    "Westminster": ["Victoria Street", "Millbank", "Whitehall", "Parliament Square"],
                    "Camden": ["Camden High Street", "Kentish Town Road", "Hampstead Road"],
                }
            },
            "Greater Manchester": {
                "cities": {
                    "Manchester": ["Deansgate", "Market Street", "Oxford Road", "Princess Street", "King Street"],
                    "Salford": ["The Crescent", "Chapel Street", "Broadway"],
                    "Bolton": ["Deansgate", "Bradshawgate", "Churchgate"],
                }
            },
            "West Midlands": {
                "cities": {
                    "Birmingham": ["New Street", "High Street", "Corporation Street", "Bull Street", "Colmore Row"],
                    "Coventry": ["Broadgate", "High Street", "Smithford Way"],
                    "Wolverhampton": ["Queen Square", "Dudley Street", "Lichfield Street"],
                }
            },
            "West Yorkshire": {
                "cities": {
                    "Leeds": ["Briggate", "Bond Street", "Commercial Street", "Headrow"],
                    "Bradford": ["Market Street", "Sunbridge Road", "Manningham Lane"],
                    "Wakefield": ["Kirkgate", "Westgate", "Northgate"],
                }
            },
            "Merseyside": {
                "cities": {
                    "Liverpool": ["Church Street", "Bold Street", "Lord Street", "Whitechapel"],
                    "Wirral": ["Grange Road", "Market Street"],
                    "Sefton": ["Lord Street", "Cambridge Road"],
                }
            },
            "Essex": {
                "cities": {
                    "Chelmsford": ["High Street", "Moulsham Street", "New London Road"],
                    "Colchester": ["High Street", "Crouch Street", "North Hill"],
                    "Southend-on-Sea": ["High Street", "London Road", "Victoria Avenue"],
                }
            },
        },
    },
    "Scotland": {
        "postcode_areas": ["EH", "G", "AB", "DD", "KY", "ML", "PA", "PH", "TD", "IV", "HS", "KW", "ZE", "FK"],
        "counties": {
            "City of Edinburgh": {
                "cities": {
                    "Edinburgh": ["Princes Street", "George Street", "Royal Mile", "Rose Street", "Queen Street"],
                    "Leith": ["Leith Walk", "Commercial Street", "Great Junction Street"],
                }
            },
            "Glasgow City": {
                "cities": {
                    "Glasgow": ["Sauchiehall Street", "Buchanan Street", "Argyle Street", "Byres Road"],
                    "East End": ["Gallowgate", "High Street", "London Road"],
                }
            },
            "Aberdeen City": {
                "cities": {"Aberdeen": ["Union Street", "King Street", "George Street", "Market Street"]}
            },
        },
    },
    "Wales": {
        "postcode_areas": ["CF", "SA", "LL", "NP", "SY"],
        "counties": {
            "Cardiff": {
                "cities": {
                    "Cardiff": ["Queen Street", "St Mary Street", "High Street", "Castle Street"],
                    "Cathays": ["Cathays Terrace", "Albany Road"],
                }
            },
            "Swansea": {"cities": {"Swansea": ["Oxford Street", "High Street", "Wind Street", "Castle Street"]}},
            "Newport": {"cities": {"Newport": ["High Street", "Commercial Street", "Bridge Street"]}},
        },
    },
    "Northern Ireland": {
        "postcode_areas": ["BT"],
        "counties": {
            "Belfast": {
                "cities": {
                    "Belfast": ["Royal Avenue", "Donegall Place", "High Street", "Castle Street"],
                    "Lisburn": ["Bow Street", "Market Square"],
                }
            }
        },
    },
}

GB_NAMES = {
    "male": [
        # Common English names
        "James", "David", "Michael", "Andrew", "Daniel", "Christopher", "Matthew", "Mark",
        "Thomas", "Robert", "John", "William", "Richard", "Joseph", "Charles", "Edward",
        "George", "Peter", "Paul", "Steven", "Stephen", "Anthony", "Kevin", "Brian",
        # Scottish names
        "Fraser", "Alistair", "Callum", "Liam", "Connor", "Ryan", "Sean", "Ewan",
        "Angus", "Finlay", "Hamish", "Iain", "Jamie", "Malcolm", "Ross", "Stuart",
        # Welsh names
        "Dylan", "Rhys", "Owen", "Gareth", "Ieuan", "Evan", "Morgan", "Gethin",
        # Irish names (Northern Ireland)
        "Patrick", "Cian", "Oisin", "Declan", "Niall", "Brendan", "Seamus", "Padraig",
        # Modern popular names
        "Oliver", "Harry", "Jack", "Charlie", "Oscar", "Leo", "Archie", "Henry"
    ],
    "female": [
        # Common English names
        "Sarah", "Emma", "Emily", "Olivia", "Sophia", "Jessica", "Charlotte", "Amelia",
        "Lucy", "Grace", "Hannah", "Mia", "Isabella", "Ella", "Lily", "Ava",
        "Chloe", "Megan", "Rachel", "Rebecca", "Laura", "Victoria", "Jennifer", "Nicole",
        # Scottish/Irish names
        "Caoimhe", "Siobhan", "Niamh", "Aoife", "Fiona", "Kirsty", "Ailsa", "Morag",
        "Iona", "Eilidh", "Isla", "Skye", "Mairi", "Saoirse", "Ciara", "Orla",
        # Welsh names
        "Rhiannon", "Cerys", "Seren", "Carys", "Bethan", "Elin", "Ffion", "Lowri",
        # Modern popular names
        "Poppy", "Daisy", "Ruby", "Evie", "Alice", "Freya", "Florence", "Rosie",
        "Millie", "Sophie", "Scarlett", "Ivy", "Ellie", "Matilda", "Maisie", "Elsie"
    ],
    "last": [
        # Common English surnames
        "Smith", "Jones", "Williams", "Brown", "Taylor", "Davies", "Wilson", "Evans",
        "Thomas", "Roberts", "Johnson", "Lewis", "Walker", "Robinson", "Wood", "Thompson",
        "White", "Watson", "Jackson", "Wright", "Green", "Harris", "Cooper", "King",
        # Scottish surnames
        "McLeod", "MacDonald", "MacLeod", "Campbell", "Stewart", "Murray", "Ross", "Fraser",
        "Graham", "Hamilton", "Ferguson", "Cameron", "Duncan", "Robertson", "Gordon", "Bruce",
        # Irish surnames
        "O'Neill", "O'Connor", "O'Brien", "Murphy", "Kelly", "Ryan", "Walsh", "McCarthy",
        "Byrne", "Gallagher", "Doherty", "Quinn", "Brennan", "Fitzpatrick", "Donnelly", "Kavanagh",
        # Welsh surnames
        "Griffiths", "Hughes", "Morgan", "Rees", "Price", "Lloyd", "Owens", "Parry",
        # Double surnames (British tradition)
        "Smith-Brown", "Taylor-Jones", "Williams-Evans", "Brown-Wilson", "Harris-Clark",
        "Johnson-White", "Davies-Thomas", "Lewis-Edwards", "Walker-Green", "Robinson-Hill"
    ],
}

# Keep your list, but ensure validator slices correctly (prefix after "+44" must be 7XX)
GB_MOBILE_PREFIX = [
    "740", "750", "770", "780", "790",
    "711", "712", "713", "714", "715", "716", "717", "718", "719",
    "720", "721", "722", "723", "724", "725", "726", "727", "728", "729",
    "730", "731", "732", "733", "734", "735", "736", "737", "738", "739",
    "741", "742", "743", "744", "745", "746", "747", "748", "749",
    "751", "752", "753", "754", "755", "756", "757", "758", "759",
    "760", "761", "762", "763", "764", "765", "766", "767", "768", "769",
    "771", "772", "773", "774", "775", "776", "777", "778", "779",
    "781", "782", "783", "784", "785", "786", "787", "788",
    "791", "792", "793", "794", "795", "796", "797", "798", "799",
]

# Pick any stable anchor you like for seeded determinism.
# You can also remove this constant and require the caller to pass `today`.
GB_DETERMINISM_ANCHOR_TODAY = date(2026, 1, 1)

CITY_POSTCODE_AREAS: Dict[str, list] = {
    # Wales
    "Newport": ["NP"],
    "Cardiff": ["CF"],
    "Swansea": ["SA"],
    "Aberystwyth": ["SY"],
    "Cathays": ["CF"],
    # England - London
    "London": ["E", "W", "N", "NW", "SE", "SW", "EC", "WC"],
    "Westminster": ["SW", "W", "WC"],
    "Camden": ["NW", "WC"],
    # England - Major cities in this dataset
    "Manchester": ["M"],
    "Salford": ["M"],
    "Bolton": ["BL"],  # present in dataset
    "Birmingham": ["B"],
    "Coventry": ["CV"],
    "Wolverhampton": ["WV"],
    "Leeds": ["LS"],
    "Bradford": ["BD"],
    "Wakefield": ["WF"],
    "Liverpool": ["L"],
    "Wirral": ["CH"],
    "Sefton": ["L", "PR"],
    "Chelmsford": ["CM"],
    "Colchester": ["CO"],
    "Southend-on-Sea": ["SS"],
    # Scotland
    "Edinburgh": ["EH"],
    "Leith": ["EH"],  # Leith uses EH6 postcodes
    "Glasgow": ["G"],  # Note: G73 is valid but not typical for Glasgow city center
    "East End": ["G"],
    "Aberdeen": ["AB"],
    # Northern Ireland
    "Belfast": ["BT"],
    "Lisburn": ["BT"],
    # Channel Islands (UK-like but different)
    "St Helier": ["JE"],
    "St Peter Port": ["GY"],
}

# Valid postcode districts for each area (to prevent invalid combinations like EH56)
# Format: {area: [list of valid district numbers]}
VALID_POSTCODE_DISTRICTS: Dict[str, list] = {
    "EH": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17],  # Edinburgh valid districts
    "G": list(range(1, 85)),  # Glasgow: G1-G84 (G73 is valid)
    "M": list(range(1, 25)),  # Manchester: M1-M24
    "B": list(range(1, 50)),  # Birmingham: B1-B49
    "SW": list(range(1, 21)),  # South West London: SW1-SW20
    "NW": list(range(1, 12)),  # North West London: NW1-NW11
    "SE": list(range(1, 29)),  # South East London: SE1-SE28
    "N": list(range(1, 23)),   # North London: N1-N22
    "E": list(range(1, 19)),   # East London: E1-E18
    "W": list(range(1, 15)),   # West London: W1-W14
    "EC": list(range(1, 5)),   # East Central London: EC1-EC4
    "WC": list(range(1, 3)),   # West Central London: WC1-WC2
    "BT": list(range(1, 95)),  # Belfast: BT1-BT94
    "AB": list(range(10, 57)), # Aberdeen: AB10-AB56
    "CF": list(range(1, 49)),  # Cardiff: CF1-CF48
    "LS": list(range(1, 30)),  # Leeds: LS1-LS29
    "BD": list(range(1, 25)),  # Bradford: BD1-BD24
    "L": list(range(1, 40)),   # Liverpool: L1-L39
    # Default: if area not in list, use range 1-99
}

# Strict UK postcode format (common general regex)
# Supports uppercase/lowercase and space
# Format: AA9A 9AA or A9 9AA (outward + space + inward)
UK_POSTCODE_RE = re.compile(r"^[A-Za-z]{1,2}[0-9][0-9A-Za-z]? [0-9][A-Za-z]{2}$", re.IGNORECASE)

# BFPO postcode format: BF1 0AA (British Forces Post Office)
BFPO_POSTCODE_RE = re.compile(r"^BF[0-9] 0[A-Z]{2}$", re.IGNORECASE)


def _generate_gb_postcode(rng: random.Random, city: str, allow_mismatch: bool = False, force_lowercase: bool = False) -> str:
    """
    Generate UK postcode.
    
    Args:
        rng: Random number generator
        city: City name
        allow_mismatch: If True, may generate postcode that doesn't match city (for edge cases)
        force_lowercase: If True, generate lowercase postcode (for edge cases)
    """
    # Area must match city mapping (unless allow_mismatch)
    areas = CITY_POSTCODE_AREAS.get(city)
    if not areas:
        # fallback: derive from admin region areas if possible
        for region_data in GB_ADMIN.values():
            for county_data in region_data.get("counties", {}).values():
                if city in county_data.get("cities", {}):
                    areas = region_data.get("postcode_areas") or None
                    break
            if areas:
                break
    if not areas:
        areas = ["SW"]
    
    area = rng.choice(areas)

    # District: Use valid districts for the area (prevents invalid combinations like EH56)
    # Special case: Leith should use EH6 (not EH56)
    if city == "Leith" and area == "EH":
        # Leith specifically uses EH6 postcodes
        valid_districts = [6]
    elif allow_mismatch and city == "Glasgow" and area == "G":
        # Edge case: Glasgow with G73 district (still area "G", but district 73 is atypical)
        valid_districts = [73]
    else:
        # Get valid districts for this area
        valid_districts = VALID_POSTCODE_DISTRICTS.get(area, list(range(1, 100)))
    
    district_num = rng.choice(valid_districts)
    district = f"{district_num}"
    
    # Optional letter suffix (e.g., SW1A, not SW1)
    if rng.random() < 0.25:
        district += rng.choice("ABCDEFGHJKLMNOPQRSTUVWXYZ")

    outward = f"{area}{district}"

    # Inward: 1 digit + 2 letters (no I, J, Z in some real rules; keep safe set)
    sector = rng.randint(0, 9)
    unit1 = rng.choice("ABCDEFGHJKLMNOPQRSTUVWXYZ")
    unit2 = rng.choice("ABCDEFGHJKLMNOPQRSTUVWXYZ")
    inward = f"{sector}{unit1}{unit2}"

    postcode = f"{outward} {inward}"
    
    # Apply case (default uppercase, but can force lowercase for edge cases)
    if force_lowercase:
        postcode = postcode.lower()
    else:
        postcode = postcode.upper()

    # Ensure it matches regex; if not, retry a couple of times (should be fine)
    if not UK_POSTCODE_RE.match(postcode):
        # force a guaranteed pattern: AA9A 9AA or A9 9AA-ish
        area2 = area
        if len(area2) == 1:
            outward = f"{area2}{rng.randint(1,9)}{rng.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}"
        else:
            outward = f"{area2}{rng.randint(1,9)}"
        inward = f"{rng.randint(0,9)}{rng.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}{rng.choice('ABCDEFGHJKLMNOPQRSTUVWXYZ')}"
        postcode = f"{outward} {inward}"
        if force_lowercase:
            postcode = postcode.lower()
        else:
            postcode = postcode.upper()

    return postcode


def _generate_gb_phone(rng: random.Random, force_mobile: bool = True) -> str:
    """
    Generate UK phone number.
    
    Args:
        rng: Random number generator
        force_mobile: If True, always generate mobile (+447...), else may generate landline (+441..., +442...)
    """
    if force_mobile or rng.random() < 0.8:  # 80% mobile, 20% landline
        # UK mobile: +44 7XXX XXXXXX => 10 digits after +44 (7 + 3-digit prefix + 6-digit subscriber)
        # GB_MOBILE_PREFIX contains 3-digit prefixes like "740", "750" (after the leading 7)
        prefix_3 = rng.choice(GB_MOBILE_PREFIX)  # e.g., "740"
        subscriber = "".join(str(rng.randint(0, 9)) for _ in range(6))  # 6 digits => total 10 after +44 (7 + 3 + 6)
        return f"+447{prefix_3}{subscriber}"
    else:
        # UK landline: +44 1XXX or +44 2XXX (London/other areas)
        # Format: +44 1XXX XXXXXX or +44 2XXX XXXXXX (10 digits after +44)
        area_code = rng.choice(["1", "2"])  # 1XXX or 2XXX
        area_digits = "".join(str(rng.randint(0, 9)) for _ in range(3))  # 3 digits
        subscriber = "".join(str(rng.randint(0, 9)) for _ in range(6))  # 6 digits
        return f"+44{area_code}{area_digits}{subscriber}"


def _generate_gb_name(rng: random.Random, gender: str, allow_apostrophe: bool = True, allow_double_surname: bool = True) -> str:
    """
    Generate UK name.
    
    Args:
        rng: Random number generator
        gender: Gender ("male" or "female")
        allow_apostrophe: If True, may generate names with apostrophe (O'Neill, etc.)
        allow_double_surname: If True, may generate double surnames (Smith-Brown, etc.)
    """
    first = rng.choice(GB_NAMES["male"] if gender == "male" else GB_NAMES["female"])
    
    # 70% single surname, 20% double surname, 10% apostrophe surname
    if allow_apostrophe and rng.random() < 0.1:
        # Use apostrophe surname
        last = rng.choice([name for name in GB_NAMES["last"] if "'" in name])
        return f"{first} {last}"
    elif allow_double_surname and rng.random() < 0.2:
        # Use double surname
        last = rng.choice([name for name in GB_NAMES["last"] if "-" in name])
        return f"{first} {last}"
    else:
        # Single surname
        last = rng.choice([name for name in GB_NAMES["last"] if "'" not in name and "-" not in name])
        return f"{first} {last}"





def _validate_gb_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for GB profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on United Kingdom standards:
    - Full Name: Latin letters + spaces, 2-50 characters (may contain apostrophe)
    - Region/Country: Must be in GB_ADMIN (UK uses "Country" / "Region" not "State")
    - City: Must belong to region, may be city or district/suburb
    - Postcode: Format AA9A 9AA (outward + inward), area must match city
    - Phone: +44 + mobile (07...) + 9 digits = 10 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: House number + street name format
    """
    from datetime import datetime, date as _date
    
    today = today or _date.today()
    
    # Rule 1: Full Name - Latin letters + spaces + apostrophe + hyphen, 2-80 characters
    # Don't assume first/last = 2 tokens (can have middle names, double surnames, etc.)
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 80:
        return False
    
    # Regex: Latin letters, spaces, apostrophe (O'Neill), hyphen (double surnames)
    if not re.match(r'^[A-Za-z\s\'-]{2,80}$', full_name):
        return False
    
    # Rule 2: Name must match gender (check first name, but allow multiple tokens)
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    name_parts = full_name.split()
    if len(name_parts) < 1:  # Allow single name (though rare)
        return False
    
    first = name_parts[0]
    # Soft validation: first name should match gender if in our dataset
    if first in GB_NAMES["male"] and gender != "male":
        return False
    if first in GB_NAMES["female"] and gender != "female":
        return False
    
    # Rule 3: Region/Country exists - UK uses "Country" / "Region" not "State"
    # Valid values: England, Wales, Scotland, Northern Ireland
    region = str(profile.get("state_or_region", "")).strip()
    if region not in GB_ADMIN:
        return False
    
    # Rule 4: City must exist in that region (or special cases like Channel Islands)
    city = str(profile.get("city", "")).strip()
    found_city = False
    streets = None
    for county_data in GB_ADMIN[region]["counties"].values():
        if city in county_data["cities"]:
            found_city = True
            streets = county_data["cities"][city]
            break
    
    # Special case: Channel Islands cities (St Helier, St Peter Port) are not in GB_ADMIN
    # but are valid UK-like addresses. Scoped to only these two cities to avoid loopholes.
    if not found_city and city in ["St Helier", "St Peter Port"]:
        found_city = True
        streets = ["King Street", "High Street", "Victoria Street"]  # Generic streets for validation
        # Note: Postcode area validation (Rule 7) will skip JE/GY areas for these cities
    
    if not found_city or not streets:
        return False
    
    # Rule 5: Street exact match ("{number} {street}") or special formats (BFPO)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address:
        return False
    
    # Special case: BFPO addresses don't follow standard street format
    # Narrow check: only allow "BFPO " followed by digits (e.g., "BFPO 123")
    # This prevents accidental exemption of random strings
    street_upper = street_address.upper()
    is_bfpo_address = (
        street_upper.startswith("BFPO ") and
        len(street_upper) > 5 and
        street_upper[5:].strip().replace(" ", "").isdigit()  # "BFPO 123" or "BFPO  123"
    )
    
    if is_bfpo_address:
        # Skip street validation for BFPO, but still require BFPO postcode (checked in Rule 6)
        pass
    else:
        parts = street_address.split()
        if len(parts) < 2 or not parts[0].isdigit():
            return False
        
        street_name = " ".join(parts[1:])
        if street_name not in streets:
            return False
    
    # Rule 6: Postcode - Format AA9A 9AA (outward + inward) or BFPO (BF1 0AA)
    # Accept both uppercase and lowercase (normalize for validation)
    postcode = str(profile.get("postal_code", "")).strip()
    
    # Check for BFPO postcode
    is_bfpo = BFPO_POSTCODE_RE.match(postcode)
    if not is_bfpo and not UK_POSTCODE_RE.match(postcode):
        return False
    
    # Normalize to uppercase for area extraction
    postcode_upper = postcode.upper()
    
    # Extract postcode area (letters at start of outward code)
    outward = postcode_upper.split()[0]
    area = ""
    for ch in outward:
        if ch.isalpha():
            area += ch
        else:
            break
    
    # Rule 7: Postcode area must match city (soft validation - allow some flexibility for edge cases)
    # Special handling for BFPO and Channel Islands
    if is_bfpo:
        # BFPO addresses must have BFPO postcode (already validated in Rule 6)
        pass
    elif city in ["St Helier", "St Peter Port"]:
        # Channel Islands cities must use JE (Jersey) or GY (Guernsey) postcodes
        if area not in ["JE", "GY"]:
            return False
    elif area in ["BF", "JE", "GY"]:
        # BF/JE/GY postcodes are only valid for BFPO or Channel Islands cities
        return False
    else:
        valid_areas = CITY_POSTCODE_AREAS.get(city)
        if valid_areas and area not in valid_areas:
            # For edge cases, we might allow mismatch (but log it)
            # In strict mode, this would fail
            return False
    
    # Rule 8: Phone - Must be +44 + mobile (07...) or landline (01..., 02...)
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+44"):
        return False
    
    # Extract digits after +44
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    
    # UK phone: +44 + 10 digits (mobile: 7XXX XXXXXX, landline: 1XXX XXXXXX or 2XXX XXXXXX)
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # UK mobile starts with 7, landline starts with 1 or 2
    if phone_digits[0] == "7":
        # Mobile: validate 3-digit prefix after leading 7
        prefix = phone_digits[1:4]  # After the leading "7"
        if prefix not in GB_MOBILE_PREFIX:
            return False
    elif phone_digits[0] in ["1", "2"]:
        # Landline: 1XXX or 2XXX format (basic validation)
        pass  # Accept landline format
    else:
        return False
    
    # Rule 9: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_gb_profile(seed: Optional[int] = None, edge_case: Optional[str] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    
    Args:
        seed: Random seed for deterministic generation
        edge_case: Optional edge case to generate:
            - "postcode_mismatch": Generate postcode that doesn't match city (e.g., Glasgow with G73)
              NOTE: This edge case may fail validation as it intentionally violates area↔city matching.
              Use for negative testing only.
            - "apostrophe_name": Generate name with apostrophe (O'Neill)
            - "lowercase_postcode": Generate lowercase postcode
            - "landline": Generate landline phone instead of mobile
            - "double_surname": Generate double surname
    """
    rng = random.Random(seed)

    # Freeze 'today' for seeded determinism; keep real today for non-seeded randomness.
    if today is None:
        today = GB_DETERMINISM_ANCHOR_TODAY if seed is not None else date.today()

    region = rng.choice(list(GB_ADMIN.keys()))
    region_data = GB_ADMIN[region]

    county = rng.choice(list(region_data["counties"].keys()))
    county_data = region_data["counties"][county]

    city = rng.choice(list(county_data["cities"].keys()))
    street_name = rng.choice(county_data["cities"][city])

    # Handle edge cases
    allow_mismatch = edge_case == "postcode_mismatch"
    force_lowercase = edge_case == "lowercase_postcode"
    postcode = _generate_gb_postcode(rng, city, allow_mismatch=allow_mismatch, force_lowercase=force_lowercase)

    gender = rng.choice(["male", "female"])
    
    # Handle name edge cases
    allow_apostrophe = edge_case == "apostrophe_name" or rng.random() < 0.1
    allow_double_surname = edge_case == "double_surname" or rng.random() < 0.15
    full_name = _generate_gb_name(rng, gender, allow_apostrophe=allow_apostrophe, allow_double_surname=allow_double_surname)

    # Handle phone edge cases
    force_mobile = edge_case != "landline"
    phone = _generate_gb_phone(rng, force_mobile=force_mobile)
    birthday = _generate_dob(rng, min_age=25, max_age=65, reference_date=today)

    street_number = rng.randint(1, 200)
    street_address = f"{street_number} {street_name}"

    profile = {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postcode,
    }

    if not _validate_gb_profile(profile, today=today):
        raise RuntimeError("GB profile generation failed validation unexpectedly.")

    return profile


GB_POSTCODE_AREAS = {region: data["postcode_areas"] for region, data in GB_ADMIN.items()}


# Happy-path dataset generators (for signup, checkout, billing, shipping)
def generate_gb_happy_path_london() -> Dict[str, Any]:
    """Happy-path: London baseline"""
    rng = random.Random(42)  # Fixed seed for deterministic
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Olivia Brown",
        "city": "London",
        "state_or_region": "England",
        "gender": "female",
        "birthday": "1990-05-15",
        "phone": "+447790123456",
        "street_address": "10 Downing Street",
        "postal_code": "SW1A 2AA",
    }


def generate_gb_happy_path_scotland() -> Dict[str, Any]:
    """Happy-path: Scotland"""
    rng = random.Random(43)  # Fixed seed for deterministic
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Fraser McLeod",
        "city": "Edinburgh",
        "state_or_region": "Scotland",
        "gender": "male",
        "birthday": "1985-08-20",
        "phone": "+447733889900",
        "street_address": "25 Princes Street",
        "postal_code": "EH1 1BQ",
    }


def generate_gb_happy_path_northern_england() -> Dict[str, Any]:
    """Happy-path: Northern England"""
    rng = random.Random(44)  # Fixed seed for deterministic
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "James Walker",
        "city": "Manchester",
        "state_or_region": "England",
        "gender": "male",
        "birthday": "1988-03-10",
        "phone": "+447740900123",
        "street_address": "15 Deansgate",
        "postal_code": "M1 1AE",
    }


# Edge-case dataset generators (for testing validation, edge cases)
def generate_gb_edge_postcode_mismatch() -> Dict[str, Any]:
    """Edge-case: Postcode ↔ City mismatch (Glasgow with G73 postcode)"""
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Ella Taylor",
        "city": "Glasgow",
        "state_or_region": "Scotland",
        "gender": "female",
        "birthday": "1992-07-22",
        "phone": "+447755667788",
        "street_address": "42 Byres Road",
        "postal_code": "G73 5GY",  # Mismatch: G73 is not typical for Glasgow city center
    }


def generate_gb_edge_apostrophe_name() -> Dict[str, Any]:
    """Edge-case: Apostrophe name (Caoimhe O'Neill)"""
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Caoimhe O'Neill",
        "city": "Belfast",
        "state_or_region": "Northern Ireland",
        "gender": "female",
        "birthday": "1991-11-05",
        "phone": "+447744556677",
        "street_address": "18 Royal Avenue",
        "postal_code": "BT1 5GS",
    }


def generate_gb_edge_channel_islands() -> Dict[str, Any]:
    """Edge-case: Channel Islands (UK-like but different - often fails tax/shipping)"""
    return {
        "country_iso_code": "GB",  # Still GB for Channel Islands
        "country_name": get_country_name("GB"),
        "full_name": "Thomas Le Maistre",
        "city": "St Helier",
        "state_or_region": "England",  # Note: Channel Islands are Crown dependencies
        "gender": "male",
        "birthday": "1987-09-14",
        "phone": "+447766554433",
        "street_address": "12 King Street",
        "postal_code": "JE2 3AA",  # Jersey postcode
    }


def generate_gb_edge_bfpo() -> Dict[str, Any]:
    """Edge-case: BFPO (British Forces Post Office - military)"""
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Robert Smith",
        "city": "London",  # BFPO addresses don't use city
        "state_or_region": "England",
        "gender": "male",
        "birthday": "1986-04-18",
        "phone": "+447822334455",
        "street_address": "BFPO 123",
        "postal_code": "BF1 0AA",  # BFPO postcode
    }


def generate_gb_edge_lowercase_postcode() -> Dict[str, Any]:
    """Edge-case: Lowercase postcode (should normalize to uppercase)"""
    return {
        "country_iso_code": "GB",
        "country_name": get_country_name("GB"),
        "full_name": "Sarah Johnson",
        "city": "London",
        "state_or_region": "England",
        "gender": "female",
        "birthday": "1993-12-25",
        "phone": "+447811223344",
        "street_address": "5 Oxford Street",
        "postal_code": "sw1a 1aa",  # Lowercase postcode
    }
