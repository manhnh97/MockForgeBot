"""
Turkey-specific data generation logic.
COUNTRY-ISOLATED GENERATOR - No mixing provinces/districts/streets.
Ensures İl → İlçe → Street hierarchy and phone uses standard +90 5xx mobile prefix.
90-95% LEGIT (human glance) + strong validation.
"""
import random
import unicodedata
from typing import Dict, Any, Optional
from datetime import date, timedelta

from .base import get_country_name


# Turkish administrative hierarchy (İl → İlçe → Streets)
# CRITICAL: Streets must belong to district, district must belong to province
# Turkey postcodes: 5 digits
TR_ADMIN = {
    "İstanbul": {
        "zip_range": (34000, 34990),
        "districts": {
            "Şişli": ["Halaskargazi Caddesi", "Cumhuriyet Caddesi", "Abide-i Hürriyet Caddesi", "Büyükdere Caddesi"],
            "Kadıköy": ["Bahariye Caddesi", "Moda Caddesi", "Bağdat Caddesi", "Acıbadem Caddesi"],
            "Beşiktaş": ["Barbaros Bulvarı", "Ihlamurdere Caddesi", "Nispetiye Caddesi", "Bebek Caddesi"],
            "Beyoğlu": ["İstiklal Caddesi", "Taksim Meydanı", "Galata Kulesi Sokak"],
            "Üsküdar": ["Kızkulesi Caddesi", "Ahmediye Caddesi", "Selimiye Caddesi"],
            "Fatih": ["Sultanahmet Meydanı", "Divan Yolu Caddesi", "Fevzi Paşa Caddesi"],
        },
    },
    "Ankara": {
        "zip_range": (6000, 6990),  # 06000-06990
        "districts": {
            "Çankaya": ["Atatürk Bulvarı", "Tunalı Hilmi Caddesi", "Kızılay Meydanı", "Kavaklıdere Caddesi"],
            "Keçiören": ["Fatih Caddesi", "Akpınar Caddesi", "Etlik Caddesi"],
            "Yenimahalle": ["İvedik Caddesi", "Demetevler Caddesi", "Batıkent Caddesi"],
            "Mamak": ["Tuzluçayır Caddesi", "Dikmen Caddesi"],
            "Etimesgut": ["Etimesgut Bulvarı", "Bağlıca Caddesi"],
        },
    },
    "İzmir": {
        "zip_range": (35000, 35990),
        "districts": {
            "Konak": ["Gazi Bulvarı", "Anafartalar Caddesi", "Kordon Boyu Caddesi", "Alsancak Caddesi"],
            "Karşıyaka": ["Cemal Gürsel Caddesi", "Bostanlı Caddesi", "Alaybey Caddesi"],
            "Bornova": ["Ege Üniversitesi Caddesi", "Erzene Caddesi", "Ata Caddesi"],
            "Buca": ["Şirinyer Caddesi", "Buca Caddesi", "Kaynaklar Caddesi"],
        },
    },
    "Bursa": {
        "zip_range": (16000, 16990),
        "districts": {
            "Osmangazi": ["Atatürk Caddesi", "Fomara Caddesi", "Ulucami Caddesi"],
            "Nilüfer": ["Konak Caddesi", "Özlüce Caddesi", "Görükle Caddesi"],
            "Yıldırım": ["Yıldırım Caddesi", "Yeşil Caddesi"],
        },
    },
    "Antalya": {
        "zip_range": (7000, 7990),  # 07000-07990
        "districts": {
            "Muratpaşa": ["Cumhuriyet Caddesi", "Atatürk Caddesi", "Konyaaltı Caddesi"],
            "Kepez": ["Dumlupınar Bulvarı", "Varsak Caddesi"],
            "Konyaaltı": ["Konyaaltı Sahil Caddesi", "Akdeniz Bulvarı"],
        },
    },
    "Adana": {
        "zip_range": (1000, 1990),  # 01000-01990
        "districts": {
            "Seyhan": ["Atatürk Caddesi", "Kurtuluş Caddesi", "Ziyapaşa Bulvarı"],
            "Çukurova": ["Öğretmenler Caddesi", "Toros Caddesi", "Çukurova Bulvarı"],
            "Yüreğir": ["Yüreğir Caddesi", "Kozan Caddesi"],
        },
    },
    "Konya": {
        "zip_range": (42000, 42990),
        "districts": {
            "Selçuklu": ["Alaaddin Caddesi", "Mevlana Caddesi", "Konya Caddesi"],
            "Meram": ["Meram Caddesi", "Akyokuş Caddesi"],
            "Karatay": ["Karatay Caddesi", "Aziziye Caddesi"],
        },
    },
    "Gaziantep": {
        "zip_range": (27000, 27990),
        "districts": {
            "Şahinbey": ["Atatürk Bulvarı", "İnönü Caddesi", "Kurtuluş Caddesi"],
            "Şehitkamil": ["Şehitkamil Caddesi", "Organize Sanayi Caddesi"],
        },
    },
    "Mersin": {
        "zip_range": (33000, 33990),
        "districts": {
            "Akdeniz": ["Atatürk Caddesi", "İstiklal Caddesi", "Kordon Boyu Caddesi"],
            "Yenişehir": ["Yenişehir Caddesi", "Çiftçiler Caddesi"],
            "Toroslar": ["Toroslar Caddesi", "Çamlıbel Caddesi"],
        },
    },
    "Diyarbakır": {
        "zip_range": (21000, 21990),
        "districts": {
            "Sur": ["Gazi Caddesi", "Mardinkapı Caddesi", "Dağkapı Caddesi"],
            "Yenişehir": ["Yenişehir Caddesi", "Kayapınar Caddesi"],
        },
    },
    "Kayseri": {
        "zip_range": (38000, 38990),
        "districts": {
            "Melikgazi": ["Talas Caddesi", "Sahabiye Caddesi", "Cumhuriyet Meydanı"],
            "Kocasinan": ["Kocasinan Caddesi", "Erciyes Caddesi"],
        },
    },
    "Eskişehir": {
        "zip_range": (26000, 26990),
        "districts": {
            "Tepebaşı": ["Atatürk Bulvarı", "Porsuk Bulvarı", "İnönü Caddesi"],
            "Odunpazarı": ["Odunpazarı Caddesi", "Arifiye Caddesi"],
        },
    },
    "Urfa": {
        "zip_range": (63000, 63990),
        "districts": {
            "Haliliye": ["Atatürk Caddesi", "Kurtuluş Caddesi", "Balıklıgöl Caddesi"],
            "Eyyübiye": ["Eyyübiye Caddesi", "Şanlıurfa Caddesi"],
        },
    },
    "Malatya": {
        "zip_range": (44000, 44990),
        "districts": {
            "Battalgazi": ["Atatürk Caddesi", "İnönü Caddesi"],
            "Yeşilyurt": ["Yeşilyurt Caddesi", "Malatya Caddesi"],
        },
    },
    "Erzurum": {
        "zip_range": (25000, 25990),
        "districts": {
            "Yakutiye": ["Cumhuriyet Caddesi", "Atatürk Bulvarı"],
            "Palandöken": ["Palandöken Caddesi", "Erzurum Caddesi"],
        },
    },
    "Van": {
        "zip_range": (65000, 65990),
        "districts": {
            "İpekyolu": ["Cumhuriyet Caddesi", "Van Caddesi"],
            "Tuşba": ["Tuşba Caddesi", "Van Bulvarı"],
        },
    },
}

# Turkish names dataset (gendered first names)
TR_NAMES = {
    "male": [
        "Ahmet", "Mehmet", "Mustafa", "Ali", "Emre", "Yusuf", "Burak", "Can", "Kerem",
        "Arda", "Ege", "Deniz", "Kaan", "Berk", "Onur", "Serkan", "Tolga", "Murat",
        "Hakan", "Okan", "Cem", "Barış", "Özgür", "Erkan", "Volkan",
    ],
    "female": [
        "Ayşe", "Fatma", "Elif", "Zeynep", "Merve", "Esra", "Selin", "Seda", "Derya",
        "Burcu", "Gizem", "Ceren", "Pınar", "Özge", "Ebru", "Şeyma", "Büşra", "Melis",
        "İrem", "Dilan", "Ece", "İpek", "Defne", "Azra",
    ],
    "last": [
        "Yılmaz", "Kaya", "Demir", "Şahin", "Çelik", "Yıldız", "Aydın", "Gülen",
        "Özdemir", "Arslan", "Doğan", "Kılıç", "Aslan", "Çetin", "Kara", "Koç",
        "Özkan", "Şimşek", "Polat", "Ateş", "Aksoy", "Türk", "Kurt", "Öztürk",
    ],
}

# Turkish mobile operator prefixes (after +90): 5xx
TR_PHONE_PREFIX = [
    "501", "505", "506", "507", "530", "531", "532", "533", "534", "535",
    "536", "537", "538", "539", "541", "542", "543", "544", "545", "546",
    "547", "548", "549", "551", "552", "553", "554", "555", "559",
]


def _pick_tr_postcode(rng: random.Random, province_data: Dict[str, Any]) -> str:
    """Generate Turkey 5-digit postcode within the province zip_range."""
    lo, hi = province_data["zip_range"]
    return f"{rng.randint(lo, hi):05d}"


def _generate_tr_phone(rng: random.Random) -> str:
    """
    Generate Turkish mobile: +90 + 10 digits where first 3 digits are a 5xx operator code.
    Example: +905321234567
    """
    prefix = rng.choice(TR_PHONE_PREFIX)
    suffix = "".join(str(rng.randint(0, 9)) for _ in range(7))
    return f"+90{prefix}{suffix}"


def _generate_tr_name(rng: random.Random, gender: str) -> str:
    """Generate Turkish name (FirstName LastName)."""
    first = rng.choice(TR_NAMES["male"] if gender.lower() == "male" else TR_NAMES["female"])
    last = rng.choice(TR_NAMES["last"])
    return f"{first} {last}"


def _safe_year_shift(d: date, years: int) -> date:
    """Safely shift a date by N years, handling Feb 29 edge cases."""
    y = d.year + years
    try:
        return d.replace(year=y)
    except ValueError:
        return d.replace(year=y, day=28)  # Feb 29 -> Feb 28


def _generate_tr_dob(rng: random.Random, min_age: int = 25, max_age: int = 65, today: Optional[date] = None) -> str:
    """Generate DOB ensuring age is strictly in [min_age, max_age] range."""
    today = today or date.today()
    earliest = _safe_year_shift(today, -(max_age + 1)) + timedelta(days=1)
    latest = _safe_year_shift(today, -min_age)
    span = (latest - earliest).days
    dob = earliest + timedelta(days=rng.randint(0, span))  # inclusive
    return dob.strftime("%Y-%m-%d")


def _tr_norm(s: str) -> str:
    """
    Normalize Turkish text for comparison.
    Uses casefold + Unicode normalization to handle Turkish İ/ı properly.
    """
    s = s.casefold()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.replace("ı", "i")


def _validate_tr_profile(profile: Dict[str, Any], today: Optional[date] = None) -> bool:
    """
    Auto-reject rules for TR profiles.
    Returns True if profile is valid, False if should be rejected.
    
    Validation rules based on Turkey standards:
    - Full Name: Turkish characters (İ, ı, ğ, ş, ö, ü, ç) + Latin, 2-50 chars
    - Province: Must be in TR_ADMIN (case-sensitive for Turkish İ)
    - District: Must belong to province
    - ZIP Code: 5 digits, must be in province zip_range
    - Phone: +90 + 5xx (GSM) + 7 digits = 10 digits total
    - Birthday: ISO format (YYYY-MM-DD), valid date, age 18-100
    - Street: Must contain Caddesi/Sokak/Bulvarı, must belong to district
    """
    import re
    from datetime import datetime, date
    
    # Rule 1: Full Name - Turkish characters + Latin, 2-50 characters
    full_name = str(profile.get("full_name", "")).strip()
    if len(full_name) < 2 or len(full_name) > 50:
        return False
    
    # Regex: Turkish alphabet + Latin + spaces
    # Turkish special chars: ÇĞİÖŞÜçğıöşü (İ with dot, ı without dot)
    if not re.match(r'^[A-Za-zÇĞİÖŞÜçğıöşü\s]{2,50}$', full_name):
        return False
    
    # Rule 2: Name must match gender
    gender = str(profile.get("gender", "")).lower().strip()
    if gender not in {"male", "female"}:
        return False
    
    parts = full_name.split()
    if len(parts) < 2:
        return False
    
    first = parts[0]
    if gender == "male" and first not in TR_NAMES["male"]:
        return False
    if gender == "female" and first not in TR_NAMES["female"]:
        return False
    
    # Rule 3: Province exists (case-sensitive for Turkish İ)
    province = str(profile.get("state_or_region", "")).strip()
    if province not in TR_ADMIN:
        return False
    
    # Rule 4: Postcode must be 5 digits and in province zip range
    postal_code = str(profile.get("postal_code", "")).strip()
    if len(postal_code) != 5 or not postal_code.isdigit():
        return False
    postal_int = int(postal_code)
    
    lo, hi = TR_ADMIN[province]["zip_range"]
    if not (lo <= postal_int <= hi):
        return False
    
    # Rule 5: District belongs to province
    district = str(profile.get("city", "")).strip()
    if district not in TR_ADMIN[province]["districts"]:
        return False
    
    # Rule 6: Street belongs to district
    street = str(profile.get("street_address", "")).strip()
    if not street:
        return False
    
    # Must contain Turkish street type: Caddesi, Sokak, Bulvarı, Meydanı
    street_patterns = ["Caddesi", "Sokak", "Bulvarı", "Meydanı", "Sok.", "Cd."]
    has_street_type = any(pattern in street for pattern in street_patterns)
    if not has_street_type:
        return False
    
    # Extract street name: strip leading building number(s)
    # Format: "123 Street Name" -> "Street Name"
    parts = street.split()
    if len(parts) < 2:
        return False
    
    # Remove leading numeric parts (building numbers)
    street_name_parts = []
    found_non_numeric = False
    for part in parts:
        if not found_non_numeric and part.isdigit():
            continue  # Skip leading numbers
        found_non_numeric = True
        street_name_parts.append(part)
    
    if not street_name_parts:
        return False
    
    extracted_street = " ".join(street_name_parts)
    
    # Street must belong to district - exact match with proper Turkish normalization
    valid_streets = TR_ADMIN[province]["districts"][district]
    extracted_norm = _tr_norm(extracted_street)
    street_found = False
    for valid_street in valid_streets:
        if _tr_norm(valid_street) == extracted_norm:
            street_found = True
            break
    
    if not street_found:
        return False
    
    # Rule 7: Phone must be +90 + 10 digits, starting with valid 5xx operator code
    phone = str(profile.get("phone", "")).strip()
    if not phone.startswith("+90"):
        return False
    
    # Extract digits after +90
    phone_digits = phone[3:].replace(" ", "").replace("-", "")
    if len(phone_digits) != 10 or not phone_digits.isdigit():
        return False
    
    # First 3 digits must be a valid GSM operator code (5xx)
    operator_code = phone_digits[:3]
    if operator_code not in TR_PHONE_PREFIX:
        return False
    
    # Rule 8: Birthday - ISO format (YYYY-MM-DD), valid date, age 18-100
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


def generate_tr_profile(seed: Optional[int] = None, today: Optional[date] = None) -> Dict[str, Any]:
    """
    Generate a complete Turkey profile following strict administrative hierarchy.
    Flow: İl → İlçe → Street → Postcode → Phone → Name
    
    Deterministic generator:
    - Same seed => same output 100%
    - No seed => random but still always passes validation
    - Pass today for deterministic date-dependent fields (DOB, age validation)
    """
    rng = random.Random(seed)
    
    max_attempts = 10
    for _ in range(max_attempts):
        province = rng.choice(list(TR_ADMIN.keys()))
        province_data = TR_ADMIN[province]

        district = rng.choice(list(province_data["districts"].keys()))
        street_name = rng.choice(province_data["districts"][district])

        postal_code = _pick_tr_postcode(rng, province_data)

        gender = rng.choice(["male", "female"])
        full_name = _generate_tr_name(rng, gender)

        phone = _generate_tr_phone(rng)
        birthday = _generate_tr_dob(rng, 25, 65, today=today)

        street_no = rng.randint(1, 999)
        street_address = f"{street_no} {street_name}"

        profile = {
            "country_iso_code": "TR",
            "country_name": get_country_name("TR"),
            "full_name": full_name,
            "city": district,           # İlçe
            "state_or_region": province, # İl
            "gender": gender,
            "birthday": birthday,
            "phone": phone,
            "street_address": street_address,
            "postal_code": postal_code,
        }

        if _validate_tr_profile(profile, today=today):
            return profile

    # Fallback (should be rare) - but must still validate
    province = rng.choice(list(TR_ADMIN.keys()))
    province_data = TR_ADMIN[province]
    district = rng.choice(list(province_data["districts"].keys()))
    street_name = rng.choice(province_data["districts"][district])

    profile = {
        "country_iso_code": "TR",
        "country_name": get_country_name("TR"),
        "full_name": _generate_tr_name(rng, "male"),
        "city": district,
        "state_or_region": province,
        "gender": "male",
        "birthday": _generate_tr_dob(rng, 25, 65, today=today),
        "phone": _generate_tr_phone(rng),
        "street_address": f"{rng.randint(1, 999)} {street_name}",
        "postal_code": _pick_tr_postcode(rng, province_data),
    }
    
    if not _validate_tr_profile(profile, today=today):
        raise RuntimeError("TR profile generation failed validation.")
    
    return profile


# Export postal ranges for compatibility
TR_PROVINCE_POSTAL_RANGES = {
    province: [data["zip_range"]]
    for province, data in TR_ADMIN.items()
}
