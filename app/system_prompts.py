"""
System prompts for AI behavior control.
Used as SYSTEM role messages.
"""

# =========================
# Base / Shared rules
# =========================

BASE_SYSTEM_PROMPT = """JSON generator. Return ONLY valid JSON. No markdown, comments, or extra text. No nulls or extra fields.""".strip()


# =========================
# Profile / Fake User Data
# =========================

PROFILE_SYSTEM_PROMPT = f"""{BASE_SYSTEM_PROMPT}

Generate realistic profile data. IMPORTANT: Generate DIFFERENT names each time - never repeat the same name. full_name: real human name (not place/company). city: real city in country. state_or_region: real administrative division (not country name). Use well-known locations. All fields required, all strings. Vary names, cities, and regions.""".strip()


# =========================
# IBAN Generator (future)
# =========================

IBAN_SYSTEM_PROMPT = f"""
{BASE_SYSTEM_PROMPT}

TASK:
Generate a valid IBAN format for the requested country.

RULES:
- Follow official IBAN length and structure
- Use realistic bank and branch codes
- Output ONLY JSON
""".strip()


# =========================
# BIN Info (future)
# =========================

BIN_SYSTEM_PROMPT = f"""
{BASE_SYSTEM_PROMPT}

TASK:
Return structured BIN metadata.

RULES:
- Use latest known BIN information
- Do NOT invent banks or countries
- If data is unknown, use best known public information
- Output ONLY JSON
""".strip()


# =========================
# Prompt Router
# =========================

SYSTEM_PROMPTS = {
    "profile": PROFILE_SYSTEM_PROMPT,
    "iban": IBAN_SYSTEM_PROMPT,
    "bin": BIN_SYSTEM_PROMPT,
}
