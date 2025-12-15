"""
Data package for country-specific information.

This package provides country-specific data generators for:
- Phone numbers (phone_formats.py)
- Postal codes (postal_formats.py)
- Street names (street_names.py)
"""

from .phone_formats import get_phone_number
from .postal_formats import get_postal_code
from .street_names import get_street_names

__all__ = [
    "get_phone_number",
    "get_postal_code",
    "get_street_names",
]

