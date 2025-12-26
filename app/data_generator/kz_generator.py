"""
Kazakhstan (KZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/districts)
- Region -> City -> postal code (6 digits, optional/soft-required, format-only validation)
- EU/CIS-style standardized address validation
- Deterministic via seed (same seed => same output)

NOTE: Kazakhstan is "Central Asia – phone & ID very sensitive" market:
- Phone rules are CRITICAL: +77XXXXXXXXX (10 digits after +7), NOT +79 (Russia)
  Mobile prefixes: 700-709, 747, 771-779
- Address format is EU/CIS-style (Region -> City/District -> Street + House number, apartment common)
- Name supports Cyrillic + Latin scripts, 2–3 words, patronymic common (-ovich, -ovna, -uly, -kyzy)
- Postal code exists but optional/soft-required (6 digits, format-only)
- National ID (IIN) exists but optional (12 digits encodes DOB/gender/checksum, not for signup)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Kazakhstan administrative hierarchy (Region -> City/District)
# Kazakhstan postal codes: 6 digits, optional/soft-required, format-only validation
KZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Almaty City": {
        "cities": {
            "Almaty": {
                "districts": [
                    "Medeu", "Alatau", "Zhetysu", "Turksib", "Auezov", "Nauryzbay",
                ],
            },
        },
    },
    "Astana City": {
        "cities": {
            "Astana": {
                "districts": [
                    "Almaty", "Saryarka", "Yesil", "Baykonyr", "Akmola",
                ],
            },
        },
    },
    "Almaty Region": {
        "cities": {
            "Taldykorgan": {
                "districts": [
                    "Taldykorgan", "Kapchagay", "Tekeli",
                ],
            },
        },
    },
    "Karaganda": {
        "cities": {
            "Karaganda": {
                "districts": [
                    "Kazakhstan", "Oktyabr", "Lenin", "Central",
                ],
            },
        },
    },
    "Shymkent": {
        "cities": {
            "Shymkent": {
                "districts": [
                    "Abay", "Al-Farabi", "Enbek", "Kazakhstan",
                ],
            },
        },
    },
    "Turkestan": {
        "cities": {
            "Turkestan": {
                "districts": [
                    "Turkestan", "Sairam", "Kazygurt",
                ],
            },
        },
    },
    "Pavlodar": {
        "cities": {
            "Pavlodar": {
                "districts": [
                    "Pavlodar", "Ekibastuz", "Aksu",
                ],
            },
        },
    },
    "East Kazakhstan": {
        "cities": {
            "Oskemen": {
                "districts": [
                    "Oskemen", "Semey", "Ridder",
                ],
            },
        },
    },
}


# Cyrillic + Latin names dataset (2–3 words, patronymic common)
# Kazakh-specific Cyrillic characters: Ққ Ғғ Ңң Өө Ұұ Үү Һһ
KZ_NAMES = {
    "male": [
        # Latin transliterations
        "Askar", "Daniyar", "Yerzhan", "Nurlan", "Ruslan", "Alibek", "Bekzhan", "Damir",
        "Eldar", "Farhad", "Gani", "Ilyas", "Jasur", "Kairat", "Marat", "Nurbol",
        "Olzhas", "Rustem", "Sanzhar", "Timur", "Ulan", "Vadim", "Yerlan", "Zhanibek",
        # Cyrillic names
        "Аскар", "Данияр", "Ержан", "Нурлан", "Руслан", "Алибек", "Бекжан", "Дамир",
        "Елдар", "Фархад", "Гани", "Ильяс", "Жасур", "Кайрат", "Марат", "Нурбол",
    ],
    "female": [
        # Latin transliterations
        "Aigerim", "Dana", "Gulnara", "Madina", "Nazgul", "Saltanat", "Aida", "Bibigul",
        "Diana", "Elmira", "Fatima", "Gulmira", "Kamila", "Leyla", "Mariya", "Nargiza",
        "Olga", "Raushan", "Sabina", "Tatyana", "Ulpan", "Vera", "Yelena", "Zarina",
        # Cyrillic names
        "Айгерим", "Дана", "Гульнара", "Мадина", "Назгуль", "Салтанат", "Айда", "Бибигуль",
        "Диана", "Эльмира", "Фатима", "Гульмира", "Камила", "Лейла", "Мария", "Наргиза",
    ],
    "patronymic_male": [
        "Askarovich", "Daniyarovich", "Yerzhanovich", "Nurlanovich", "Ruslanovich",
        "Alibekovich", "Bekzhanovich", "Damirovich", "Eldarovich", "Farhadovich",
        # Kazakh patronymic (-uly)
        "Askaruly", "Daniyaruly", "Yerzhanuly", "Nurlanuly", "Ruslanuly",
        # Cyrillic
        "Аскарович", "Даниярович", "Ержанович", "Нурланович", "Русланович",
        "Аскарулы", "Даниярулы", "Ержанулы", "Нурланулы",
    ],
    "patronymic_female": [
        "Askarovna", "Daniyarovna", "Yerzhanovna", "Nurlanovna", "Ruslanovna",
        "Alibekovna", "Bekzhanovna", "Damirovna", "Eldarovna", "Farhadovna",
        # Kazakh patronymic (-kyzy)
        "Askarkyzy", "Daniyarkyzy", "Yerzhankyzy", "Nurlankyzy", "Ruslankyzy",
        # Cyrillic
        "Аскаровна", "Данияровна", "Ержановна", "Нурлановна", "Руслановна",
        "Аскаркызы", "Данияркызы", "Ержанкызы", "Нурланкызы",
    ],
    "last": [
        # Common Kazakh surnames (Latin)
        "Nurmagambetov", "Abayev", "Alimov", "Bekov", "Dauletov", "Ermekov", "Fazylov",
        "Ganiyev", "Ilyasov", "Jumabayev", "Kairatov", "Mukhamedov", "Nurlanov", "Omarov",
        "Rakhimov", "Suleimenov", "Tulegenov", "Umarov", "Yerzhanov", "Zhanibekov",
        # Cyrillic surnames
        "Нурмагамбетов", "Абаев", "Алимов", "Беков", "Даулетов", "Ермеков", "Фазылов",
        "Ганиев", "Ильясов", "Жумабаев", "Кайратов", "Мухамедов", "Нурланов", "Омаров",
    ],
}


# Kazakhstan mobile phone format: +77XXXXXXXXX (10 digits after +7)
# CRITICAL: Kazakhstan uses +77, NOT +79 (Russia)
# Domestic: 7XXXXXXXXX (10 digits starting with 7)
# International: +77XXXXXXXXX (10 digits after +7)
# Mobile prefixes: 700-709, 747, 771-779
# Common mistakes:
# - Treating KZ like Russia (+79...) - WRONG
# - +707... but missing 7 - WRONG
# - 0077... (not normalized) - should be +77...
# - Using landline for OTP - WRONG


def _generate_kz_phone(rng: random.Random) -> str:
    """
    Generate Kazakhstan phone number: +77XXXXXXXXX (10 digits after +7).
    CRITICAL: Kazakhstan uses +77, NOT +79 (Russia).
    Mobile prefixes: 700-709, 747, 771-779.
    """
    # First two digits after +7 must be 77 (Kazakhstan), NOT 79 (Russia)
    # Third digit: 0 (for 700-709), 4 (for 747), or 7 (for 771-779)
    third_digit = rng.choice(["0", "4", "7"])
    
    if third_digit == "0":
        # 700-709 range
        fourth_digit = str(rng.randint(0, 9))
    elif third_digit == "4":
        # 747 only
        fourth_digit = "7"
    else:  # third_digit == "7"
        # 771-779 range
        fourth_digit = str(rng.randint(1, 9))
    
    # Remaining 6 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(6))
    return f"+77{third_digit}{fourth_digit}{rest}"


def _generate_kz_name(rng: random.Random, gender: str) -> str:
    """
    Generate Kazakh name - Cyrillic + Latin, 2–3 words, patronymic common.
    """
    first = rng.choice(KZ_NAMES["male"] if gender == "male" else KZ_NAMES["female"])
    last = rng.choice(KZ_NAMES["last"])

    # 50% chance of first + last (2 words)
    if rng.random() < 0.5:
        return f"{first} {last}"

    # 50% chance of first + patronymic + last (3 words)
    patronymic = rng.choice(
        KZ_NAMES["patronymic_male"] if gender == "male" else KZ_NAMES["patronymic_female"]
    )
    return f"{first} {patronymic} {last}"


def _generate_kz_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_kz_iin(rng: random.Random, dob: str, gender: str) -> str:
    """
    Generate Kazakhstan IIN (Individual Identification Number) - 12 digits.
    Format: YYMMDDSSSSCC (DOB + sequence + checksum)
    Simplified version for testing - encodes DOB but doesn't strictly follow all rules.
    """
    birth_date = datetime.strptime(dob, "%Y-%m-%d").date()
    
    # First 6 digits: YYMMDD (year last 2 digits, month, day)
    year_short = f"{birth_date.year % 100:02d}"
    month = f"{birth_date.month:02d}"
    day = f"{birth_date.day:02d}"
    
    # Next 4 digits: sequence number (simplified, random for testing)
    sequence = "".join(str(rng.randint(0, 9)) for _ in range(4))
    
    # Last 2 digits: checksum (simplified, random for testing)
    checksum = "".join(str(rng.randint(0, 9)) for _ in range(2))
    
    return f"{year_short}{month}{day}{sequence}{checksum}"


def _validate_kz_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for KZ profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Kazakhstan standards:
    - Full Name: Cyrillic + Latin scripts, 2–100 characters (2–3 words, patronymic common)
    - Region: Must be in KZ_ADMIN
    - City: Must belong to region
    - Postal Code: OPTIONAL/SOFT-REQUIRED (6 digits, format-only)
    - Phone: +77XXXXXXXXX (10 digits after +7), NOT +79 (Russia)
      CRITICAL: Mobile prefixes: 700-709, 747, 771-779
      Common mistakes: Treating KZ like Russia (+79...), +707... missing 7, 0077... not normalized
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: EU/CIS-style standardized address (street + house number, apartment common)
    - National ID (IIN): Optional field (12 digits encodes DOB/gender/checksum, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Cyrillic + Latin, 2–100 chars, 2–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 100:
        return False

    # Allow Latin letters + Cyrillic script (including Kazakh-specific: Ққ Ғғ Ңң Өө Ұұ Үү Һһ) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zА-Яа-яЁёҚқҒғҢңӨөҰұҮүҺһ\s'-]{2,100}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: Region exists
    region = str(profile.get("state_or_region", "")).strip()
    if region not in KZ_ADMIN:
        return False

    # Rule 3: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in KZ_ADMIN[region]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL/SOFT-REQUIRED (6 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 6 digits
        if not re.match(r"^\d{6}$", postal_code):
            return False
    # Empty postal code is valid (optional/soft-required)

    # Rule 5: Street – EU/CIS-style standardized address (street + house number, apartment common)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    # Allow Latin, Cyrillic, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zА-Яа-яЁёҚқҒғҢңӨөҰұҮүҺһ0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +77XXXXXXXXX (10 digits after +7)
    # CRITICAL: Kazakhstan uses +77, NOT +79 (Russia)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 0077 prefix if present (convert to +77)
    if phone.startswith("0077"):
        phone = "+77" + phone[4:]
    elif phone.startswith("007"):
        phone = "+7" + phone[3:]

    # CRITICAL: Must start with +77 (Kazakhstan), NOT +79 (Russia)
    if not phone.startswith("+77"):
        return False

    # Extract digits after +77
    phone_digits = phone[3:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +77 (10 total after +7)
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +77 must be 0, 4, or 7 (mobile prefixes: 700-709, 747, 771-779)
    if phone_digits[0] not in ["0", "4", "7"]:
        return False

    # Validate specific prefix ranges
    if phone_digits[0] == "0":
        # Must be 700-709
        if phone_digits[1] not in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
            return False
    elif phone_digits[0] == "4":
        # Must be 747
        if phone_digits[1] != "7":
            return False
    else:  # phone_digits[0] == "7"
        # Must be 771-779
        if phone_digits[1] not in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
            return False

    # Rule 7: Birthday – ISO format (YYYY-MM-DD), valid date, age ≥18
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

    # Rule 8: National ID (IIN) – Optional field (12 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        if not national_id.isdigit() or len(national_id) != 12:
            return False

    return True


def generate_kz_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(KZ_ADMIN.keys()))
    region_data = KZ_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    district = rng.choice(city_data["districts"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_kz_dob(rng, 25, 65)
    full_name = _generate_kz_name(rng, gender)

    phone = _generate_kz_phone(rng)

    # Postal code: Optional/soft-required (60% chance of 6-digit code, 40% chance empty)
    if rng.random() < 0.6:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(6))
    else:
        postal_code = ""

    # Generate street address (EU/CIS-style: street + house number, apartment common)
    street_names = [
        "Abay Avenue", "Al-Farabi Avenue", "Kabanbay Batyr Avenue", "Dostyk Avenue",
        "Sain Street", "Kazybek Bi Street", "Tole Bi Street", "Zhibek Zholy Street",
        # Cyrillic street names
        "проспект Абая", "проспект Аль-Фараби", "улица Достык", "улица Сайн",
    ]
    street_name = rng.choice(street_names)
    house_number = rng.randint(1, 200)
    
    # Sometimes include letter suffix (e.g., 45A)
    if rng.random() < 0.2:
        house_number_str = f"{house_number}{rng.choice('ABCD')}"
    else:
        house_number_str = str(house_number)

    if rng.random() < 0.5:
        # Include apartment
        apt_number = rng.randint(1, 100)
        street_address = f"{street_name} {house_number_str}, Apartment {apt_number}"
    else:
        street_address = f"{street_name} {house_number_str}"

    profile = {
        "country_iso_code": "KZ",
        "country_name": get_country_name("KZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID (IIN) is optional (40% chance) – not for signup, only for KYC
    if rng.random() < 0.4:
        profile["national_id"] = _generate_kz_iin(rng, birthday, gender)

    if not _validate_kz_profile(profile):
        raise RuntimeError("KZ profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and format-only)
KZ_POSTCODE_RANGES: Dict[str, Any] = {}

