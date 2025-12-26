"""
Uzbekistan (UZ) specific data generation logic.
PASS 100% (geo+format) + deterministic option.
- COUNTRY-ISOLATED (no mixing regions/cities/districts)
- Region -> City -> postal code (6 digits, optional/soft-required, format-only validation)
- EU-style standardized address validation
- Deterministic via seed (same seed => same output)

NOTE: Uzbekistan is "Central Asia – EU-style address, CIS-style identity" market:
- Phone rules are country-specific (+998, 9 digits after +998, mobile prefixes: 90, 91, 93, 94, 95, 97, 99)
- Address format is EU-style (Region -> City/District -> Street + House number, apartment common)
- Name supports Latin + Cyrillic scripts, 2–3 words, patronymic common (-ovich, -ovna)
- Postal code exists but optional/soft-required (6 digits, format-only)
- National ID (PINFL) exists but optional (14 digits, not for signup, or old Passport: 2 letters + 7 digits)
"""
import random
from typing import Dict, Any, Optional
from datetime import date, datetime

from .base import get_country_name


# Uzbekistan administrative hierarchy (Region -> City/District)
# Uzbekistan postal codes: 6 digits, optional/soft-required, format-only validation
UZ_ADMIN: Dict[str, Dict[str, Any]] = {
    "Tashkent City": {
        "cities": {
            "Tashkent": {
                "districts": [
                    "Yunusabad", "Mirobod", "Olmazor", "Uchtepa", "Sergeli",
                    "Shaykhontohur", "Yakkasaray", "Chilonzor", "Bektemir",
                ],
            },
        },
    },
    "Tashkent Region": {
        "cities": {
            "Angren": {
                "districts": [
                    "Angren", "Chirchiq", "Bekabad",
                ],
            },
            "Chirchiq": {
                "districts": [
                    "Chirchiq", "Gazalkent",
                ],
            },
        },
    },
    "Samarkand": {
        "cities": {
            "Samarkand": {
                "districts": [
                    "Samarkand", "Urgut", "Kattakurgan",
                ],
            },
        },
    },
    "Bukhara": {
        "cities": {
            "Bukhara": {
                "districts": [
                    "Bukhara", "Kagan", "Gijduvon",
                ],
            },
        },
    },
    "Andijan": {
        "cities": {
            "Andijan": {
                "districts": [
                    "Andijan", "Asaka", "Khanabad",
                ],
            },
        },
    },
    "Fergana": {
        "cities": {
            "Fergana": {
                "districts": [
                    "Fergana", "Kokand", "Margilan",
                ],
            },
        },
    },
    "Namangan": {
        "cities": {
            "Namangan": {
                "districts": [
                    "Namangan", "Chust", "Pop",
                ],
            },
        },
    },
    "Kashkadarya": {
        "cities": {
            "Karshi": {
                "districts": [
                    "Karshi", "Shakhrisabz", "Kitab",
                ],
            },
        },
    },
    "Surxondaryo": {
        "cities": {
            "Termez": {
                "districts": [
                    "Termez", "Denau", "Shargun",
                ],
            },
        },
    },
    "Khorezm": {
        "cities": {
            "Urgench": {
                "districts": [
                    "Urgench", "Khiva", "Khanka",
                ],
            },
        },
    },
    "Karakalpakstan": {
        "cities": {
            "Nukus": {
                "districts": [
                    "Nukus", "Muynak", "Kungrad",
                ],
            },
        },
    },
}


# Latin + Cyrillic names dataset (2–3 words, patronymic common)
UZ_NAMES = {
    "male": [
        # Latin transliterations
        "Alisher", "Aziz", "Bekzod", "Davron", "Farhod", "Jahongir", "Kamol", "Nodir",
        "Olim", "Rustam", "Shavkat", "Temur", "Ulugbek", "Yusuf", "Zafar", "Akmal",
        "Bahodir", "Dilshod", "Elyor", "Fazliddin", "Gulom", "Hakim", "Ibrohim", "Javohir",
        # Cyrillic names (common in older documents)
        "Алишер", "Азиз", "Бекзод", "Даврон", "Фарход", "Жахонгир", "Камол", "Нодир",
        "Олим", "Рустам", "Шавкат", "Темур", "Улугбек", "Юсуф", "Зафар", "Акмал",
    ],
    "female": [
        # Latin transliterations
        "Dilnoza", "Feruza", "Gulnora", "Hilola", "Iroda", "Kamola", "Laylo", "Madina",
        "Nigora", "Omina", "Parvina", "Rano", "Saida", "Tanzila", "Umida", "Yulduz",
        "Zarina", "Aziza", "Bakhtiyor", "Dilbar", "Elyora", "Fotima", "Gulchehra", "Hilola",
        # Cyrillic names (common in older documents)
        "Дилноза", "Феруза", "Гулнора", "Хилола", "Ирода", "Камола", "Лайло", "Мадина",
        "Нигора", "Омина", "Парвина", "Рано", "Саида", "Танзила", "Умида", "Юлдуз",
    ],
    "patronymic_male": [
        "Alisherovich", "Azizovich", "Bekzodovich", "Davronovich", "Farhodovich",
        "Temurovich", "Ulugbekovich", "Yusufovich", "Zafarovich", "Akmalovich",
        # Cyrillic
        "Алишерович", "Азизович", "Бекзодович", "Давронович", "Фарходович",
    ],
    "patronymic_female": [
        "Alisherovna", "Azizovna", "Bekzodovna", "Davronovna", "Farhodovna",
        "Temurovna", "Ulugbekovna", "Yusufovna", "Zarovna", "Akmalovna",
        # Cyrillic
        "Алишеровна", "Азизовна", "Бекзодовна", "Давроновна", "Фарходовна",
    ],
    "last": [
        # Common Uzbek surnames (Latin)
        "Karimov", "Toshmatov", "Yuldashev", "Rakhimov", "Nurmatov", "Alimov", "Khalilov",
        "Ismailov", "Mamatov", "Sattorov", "Abdullaev", "Rasulov", "Tashmatov", "Yusupov",
        # Cyrillic surnames
        "Каримов", "Тошматов", "Юлдашев", "Рахимов", "Нурматов", "Алимов", "Халилов",
        "Исмаилов", "Маматов", "Сатторов", "Абдуллаев", "Расулов", "Ташматов", "Юсупов",
    ],
}


# Uzbekistan mobile phone format: +9989XXXXXXXX (9 digits after +998)
# Domestic: 9X XXXXXXX (9 digits starting with 9)
# International: +9989XXXXXXXX (9 digits after +998)
# Mobile prefixes: 90, 91 (Beeline), 93, 94 (Ucell), 95, 99 (Uzmobile), 97 (Mobiuz)
# Common mistakes:
# - +99809... (extra 0) - should be +9989...
# - 00998... (not normalized) - should be +998...
# - Missing +998 prefix
# - Using landline for OTP - WRONG


def _generate_uz_phone(rng: random.Random) -> str:
    """
    Generate Uzbekistan phone number: +9989XXXXXXXX (9 digits after +998).
    Mobile prefixes: 90, 91, 93, 94, 95, 97, 99.
    """
    # Mobile prefix (second digit after +9989, must be 0, 1, 3, 4, 5, 7, or 9)
    mobile_prefix = rng.choice(["0", "1", "3", "4", "5", "7", "9"])
    # Remaining 7 digits
    rest = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+9989{mobile_prefix}{rest}"


def _generate_uz_name(rng: random.Random, gender: str) -> str:
    """
    Generate Uzbek name - Latin + Cyrillic, 2–3 words, patronymic common.
    """
    first = rng.choice(UZ_NAMES["male"] if gender == "male" else UZ_NAMES["female"])
    last = rng.choice(UZ_NAMES["last"])

    # 50% chance of first + last (2 words)
    if rng.random() < 0.5:
        return f"{first} {last}"

    # 50% chance of first + patronymic + last (3 words)
    patronymic = rng.choice(
        UZ_NAMES["patronymic_male"] if gender == "male" else UZ_NAMES["patronymic_female"]
    )
    return f"{first} {patronymic} {last}"


def _generate_uz_dob(rng: random.Random, min_age: int = 25, max_age: int = 65) -> str:
    current_year = date.today().year
    birth_year = current_year - rng.randint(min_age, max_age)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    return f"{birth_year}-{birth_month:02d}-{birth_day:02d}"


def _generate_uz_pinfl(rng: random.Random) -> str:
    """
    Generate Uzbekistan PINFL (Personal Identification Number) - 14 digits.
    """
    return "".join(str(rng.randint(0, 9)) for _ in range(14))


def _generate_uz_passport(rng: random.Random) -> str:
    """
    Generate old Uzbekistan Passport format - 2 letters + 7 digits (e.g., AA1234567).
    """
    letters = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(2))
    digits = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"{letters}{digits}"


def _validate_uz_profile(profile: Dict[str, Any]) -> bool:
    """
    Auto-reject rules for UZ profiles.
    Returns True if profile is valid, False if should be rejected.

    Validation rules based on Uzbekistan standards:
    - Full Name: Latin + Cyrillic scripts, 2–100 characters (2–3 words, patronymic common)
    - Region: Must be in UZ_ADMIN
    - City: Must belong to region
    - Postal Code: OPTIONAL/SOFT-REQUIRED (6 digits, format-only)
    - Phone: +9989XXXXXXXX (9 digits after +998, mobile prefixes: 90, 91, 93, 94, 95, 97, 99)
      Common mistakes: +99809... (extra 0), 00998... (not normalized), missing +998
    - Birthday: ISO format (YYYY-MM-DD), valid date, age ≥18
    - Street: EU-style standardized address (street + house number, apartment common)
    - National ID: Optional field (PINFL: 14 digits, or old Passport: 2 letters + 7 digits, not for signup)
    """
    import re
    from datetime import datetime, date

    # Rule 1: Full Name – Latin + Cyrillic, 2–100 chars, 2–3 words
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 100:
        return False

    # Allow Latin letters + Cyrillic script (including Uzbek-specific: Ўў Ққ Ғғ Ҳҳ) + spaces + apostrophes + hyphens
    if not re.match(r"^[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ\s'-]{2,100}$", full_name):
        return False

    # Must have 2-3 words
    words = full_name.split()
    if len(words) < 2 or len(words) > 3:
        return False

    # Rule 2: Region exists
    region = str(profile.get("state_or_region", "")).strip()
    if region not in UZ_ADMIN:
        return False

    # Rule 3: City exists in region
    city = str(profile.get("city", "")).strip()
    if city not in UZ_ADMIN[region]["cities"]:
        return False

    # Rule 4: Postal Code – OPTIONAL/SOFT-REQUIRED (6 digits, format-only)
    postal_code = str(profile.get("postal_code", "")).strip()
    if postal_code:
        # If provided, must be 6 digits
        if not re.match(r"^\d{6}$", postal_code):
            return False
    # Empty postal code is valid (optional/soft-required)

    # Rule 5: Street – EU-style standardized address (street + house number, apartment common)
    street_address = str(profile.get("street_address", "")).strip()
    if not street_address or len(street_address) < 5:
        return False

    # Allow Latin, Cyrillic, numbers, spaces, commas, etc.
    if not re.match(r"^[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ0-9\s/.,-]{5,200}$", street_address):
        return False

    # Rule 6: Phone – Must be +9989XXXXXXXX (9 digits after +998)
    # CRITICAL: NO leading 0 after +998 (common mistake: +99809... should be +9989...)
    phone = str(profile.get("phone", "")).strip()

    # Normalize: Remove 00998 prefix if present (convert to +998)
    if phone.startswith("00998"):
        phone = "+998" + phone[5:]

    if not phone.startswith("+998"):
        return False

    # Extract digits after +998
    phone_digits = phone[4:].replace(" ", "").replace("-", "")

    # Must be 9 digits total after +998
    if len(phone_digits) != 9 or not phone_digits.isdigit():
        return False

    # First digit after +998 must be 9 (mobile prefix)
    # CRITICAL: Must NOT start with 0 (common mistake: +99809...)
    if phone_digits[0] != "9":
        return False

    # Second digit must be 0, 1, 3, 4, 5, 7, or 9 (mobile prefixes: 90, 91, 93, 94, 95, 97, 99)
    if phone_digits[1] not in ["0", "1", "3", "4", "5", "7", "9"]:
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

    # Rule 8: National ID – Optional field (PINFL: 14 digits, or old Passport: 2 letters + 7 digits)
    national_id = profile.get("national_id", "")
    national_id = national_id.strip() if isinstance(national_id, str) else ""

    if national_id:
        # PINFL: 14 digits
        if national_id.isdigit() and len(national_id) == 14:
            pass  # Valid PINFL
        # Old Passport: 2 letters + 7 digits
        elif re.match(r"^[A-Z]{2}\d{7}$", national_id):
            pass  # Valid old Passport format
        else:
            return False

    return True


def generate_uz_profile(seed: Optional[int] = None) -> Dict[str, Any]:
    """
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    """
    rng = random.Random(seed)

    region = rng.choice(list(UZ_ADMIN.keys()))
    region_data = UZ_ADMIN[region]

    city = rng.choice(list(region_data["cities"].keys()))
    city_data = region_data["cities"][city]
    district = rng.choice(city_data["districts"])

    gender = rng.choice(["male", "female"])
    birthday = _generate_uz_dob(rng, 25, 65)
    full_name = _generate_uz_name(rng, gender)

    phone = _generate_uz_phone(rng)

    # Postal code: Optional/soft-required (60% chance of 6-digit code, 40% chance empty)
    if rng.random() < 0.6:
        postal_code = "".join(str(rng.randint(0, 9)) for _ in range(6))
    else:
        postal_code = ""

    # Generate street address (EU-style: street + house number, apartment common)
    street_names = [
        "Amir Temur Street", "Mustaqillik Avenue", "Navoi Avenue", "Uzbekiston Avenue",
        "Buyuk Ipak Yuli", "Farobiy Street", "Rashidov Street", "Alisher Navoi Street",
        # Cyrillic street names (still common)
        "улица Амир Темур", "проспект Мустакиллик", "улица Навои",
    ]
    street_name = rng.choice(street_names)
    house_number = rng.randint(1, 200)
    
    # Sometimes include letter suffix (e.g., 15A)
    if rng.random() < 0.2:
        house_number_str = f"{house_number}{rng.choice('ABCD')}"
    else:
        house_number_str = str(house_number)

    if rng.random() < 0.5:
        # Include apartment
        apt_number = rng.randint(1, 100)
        street_address = f"{house_number_str} {street_name}, Apartment {apt_number}"
    else:
        street_address = f"{house_number_str} {street_name}"

    profile = {
        "country_iso_code": "UZ",
        "country_name": get_country_name("UZ"),
        "full_name": full_name,
        "city": city,
        "state_or_region": region,
        "gender": gender,
        "birthday": birthday,
        "phone": phone,
        "street_address": street_address,
        "postal_code": postal_code,
    }

    # National ID is optional (35% chance) – not for signup, only for KYC
    if rng.random() < 0.35:
        # 80% chance PINFL, 20% chance old Passport
        if rng.random() < 0.8:
            profile["national_id"] = _generate_uz_pinfl(rng)
        else:
            profile["national_id"] = _generate_uz_passport(rng)

    if not _validate_uz_profile(profile):
        raise RuntimeError("UZ profile generation failed validation unexpectedly.")

    return profile


# Export postcode ranges for compatibility (empty dict - postal codes are optional and format-only)
UZ_POSTCODE_RANGES: Dict[str, Any] = {}

