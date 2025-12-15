"""
Formatter module for user profile display
"""
import html
from typing import Dict, Any
from config import config


def escape(text: Any) -> str:
    """Escape HTML special characters in text"""
    if text is None:
        return "N/A"
    return html.escape(str(text))

def format_user_profile(
    data: Dict[str, Any], 
    requester_name: str = "User", 
    bot_name: str = None
) -> str:
    """Format user profile data into HTML message"""
    if bot_name is None:
        bot_name = config.DEFAULT_BOT_USERNAME
    
    gender = data.get("gender") or ""
    gender_display = gender.capitalize() if gender else "N/A"
    
    return (
        f"<b>User Profile Generated</b> 💥\n\n"

        f"<b>👤 Full Name:</b> <code>{escape(data.get('full_name', 'N/A'))}</code>\n"
        f"<b>📧 Email:</b> <code>{escape(data.get('email', 'N/A'))}</code>\n"
        f"<b>🏛️ State:</b> <code>{escape(data.get('state_or_region', 'N/A'))}</code>\n"
        f"<b>🏙️ City:</b> <code>{escape(data.get('city', 'N/A'))}</code>\n"
        f"<b>🏠 Street:</b> <code>{escape(data.get('street_address', 'N/A'))}</code>\n"
        f"<b>📮 Zip Code:</b> <code>{escape(data.get('postal_code', 'N/A'))}</code>\n"
        f"<b>🌍 Country:</b> <code>{escape(data.get('country_name', 'N/A'))}</code>\n"
        f"<b>🚻 Gender:</b> <code>{gender_display}</code>\n"
        f"<b>🎂 Birthday:</b> <code>{escape(data.get('birthday', 'N/A'))}</code>\n"
        f"<b>📞 Phone:</b> <code>{escape(data.get('phone', 'N/A'))}</code>\n"
        f"━━━━━━━━━━━━━━\n"
        f"<b>🙋 Requester:</b> {escape(requester_name)}\n"
        f"<b>🤖 Bot by:</b> {bot_name}"
    )
