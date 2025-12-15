"""
User prompts for AI data generation.
These are USER role messages.
"""

import json
import pycountry


REQUIRED_FIELDS = [
    "full_name",
    "city",
    "state_or_region",
]


def resolve_country_name(iso_code: str) -> str:
    """Resolve country name from ISO code safely"""
    try:
        country = pycountry.countries.get(alpha_2=iso_code.upper())
        return country.name if country else iso_code.upper()
    except Exception:
        return iso_code.upper()


def build_profile_prompt(iso_code: str) -> str:
    """
    Build user prompt for generating fake profile data.
    This prompt works together with PROFILE_SYSTEM_PROMPT.
    """
    iso_code = iso_code.upper()
    country_name = resolve_country_name(iso_code)

    # Representative examples (FORMAT REFERENCE ONLY)
    examples = {
        "VN": {
            "full_name": "Nguyen Minh Quang",
            "city": "Da Nang",
            "state_or_region": "Da Nang",
        },
        "US": {
            "full_name": "Michael Johnson",
            "city": "New York",
            "state_or_region": "New York",
        },
        "DE": {
            "full_name": "Hans Mueller",
            "city": "Berlin",
            "state_or_region": "Berlin",
        },
        "JP": {
            "full_name": "Tanaka Yuki",
            "city": "Tokyo",
            "state_or_region": "Tokyo",
        },
        "FR": {
            "full_name": "Pierre Dubois",
            "city": "Paris",
            "state_or_region": "Île-de-France",
        },
    }

    example = examples.get(
        iso_code,
        {
            "full_name": "Local Person Name",
            "city": "Major City",
            "state_or_region": "Administrative Region",
        },
    )

    example_json = json.dumps(example, ensure_ascii=False)

    return f"""Generate profile for {country_name} ({iso_code}).

Required: full_name, city, state_or_region
Example format: {example_json}

IMPORTANT: Generate a DIFFERENT name than the example. Use variety in names, cities, and regions.
Return JSON only."""
