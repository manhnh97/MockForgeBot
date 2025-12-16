"""
Main bot module for Telegram bot functionality.

This module handles all Telegram bot commands including:
- /fake: Generate fake user profiles
- /gen: Generate credit card numbers
- /bin: Look up BIN information
- /country: Look up country ISO codes by name or country by ISO code
- /me: Show user profile
- /menu: Show command menu
"""
import html
import traceback
import re
import time
import tempfile
import os
from datetime import datetime
from typing import Dict, Any

import httpx
import pycountry
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.enums import ParseMode, ChatAction

from ai_client import AIClient
from user_prompts import build_profile_prompt
from system_prompts import PROFILE_SYSTEM_PROMPT, BIN_SYSTEM_PROMPT
from data_generator import (
    generate_python_fields,
    generate_email_from_name,
    generate_credit_card_number,
    generate_expiry_date,
    generate_cvv,
    get_bin_info
)
from identity_tracker import tracker
from iban_service import IBANGenerationError, generate_iban
from utils.country import (
    get_country_flag_emoji,
    is_valid_iso_code,
    normalize_country_code,
)
from formatter import format_user_profile
from logger_config import setup_logger
from config import config

logger = setup_logger()

# Constants
DEFAULT_CARD_QUANTITY = 10
MIN_CARD_QUANTITY = 1
MAX_CARD_QUANTITY = 1000  # Increased to allow BIN export for large quantities
CREDIT_CARD_LENGTH = 16
BIN_LENGTH = 6
MAX_BIN_LENGTH = 15
MAX_EMAIL_GENERATION_ATTEMPTS = 10
MAX_AI_RETRIES = 1
EXPORT_THRESHOLD = 100  # Export to file if quantity >= this value
MAX_COUNTRY_SEARCH_RESULTS = 20  # Maximum number of country search results to display
CREDIT_CARD_PATTERN = re.compile(r'^[0-9xX]+$')

# Validate configuration
if not config.validate():
    missing = config.get_missing_config()
    raise ValueError(
        f"Missing required configuration: {', '.join(missing)}. "
        "Please set these environment variables or add them to .env file."
    )

ai_client = AIClient(config.AI_BASE_URL, config.AI_MODEL, config.AI_TIMEOUT)

app = Client(
    config.BOT_SESSION_NAME,
    api_id=config.TELEGRAM_API_ID,
    api_hash=config.TELEGRAM_API_HASH,
    bot_token=config.TELEGRAM_BOT_TOKEN
)

# Cache bot username to avoid FloodWait
bot_username: str | None = None
_username_lock: bool = False  # Simple lock to prevent concurrent requests

def _validate_ai_profile_result(ai_result: Dict[str, Any], attempt: int) -> bool:
    """
    Validate AI-generated profile result.
    
    Args:
        ai_result: AI response dictionary
        attempt: Current attempt number (for logging)
    
    Returns:
        True if valid, False otherwise
    """
    if not ai_result or not isinstance(ai_result, dict):
        logger.warning(f"AI result is empty or invalid (attempt {attempt + 1})")
        return False
    
    # Check required fields
    if "full_name" not in ai_result or not ai_result["full_name"]:
        logger.warning(f"AI result missing 'full_name' (attempt {attempt + 1})")
        return False
    
    # Validate full_name is not empty and not a place name
    full_name = str(ai_result["full_name"]).strip()
    if len(full_name) <= 2 or full_name.lower().endswith(("city", "province", "state", "region")):
        logger.warning(f"AI result 'full_name' invalid: {full_name} (attempt {attempt + 1})")
        return False
    
    # Check city
    if "city" not in ai_result or not ai_result["city"]:
        logger.warning(f"AI result missing 'city' (attempt {attempt + 1})")
        return False
    
    # Check state_or_region
    if "state_or_region" not in ai_result or not ai_result["state_or_region"]:
        logger.warning(f"AI result missing 'state_or_region' (attempt {attempt + 1})")
        return False
    
    return True


def _generate_ai_profile_with_retry(user_prompt: str, max_retries: int = 1) -> Dict[str, Any] | None:
    """
    Generate AI profile with retry logic.
    
    Args:
        user_prompt: User prompt for AI generation
        max_retries: Maximum number of retry attempts
    
    Returns:
        Validated AI result dictionary or None if all attempts failed
    """
    ai_result = None
    for attempt in range(max_retries + 1):
        try:
            ai_result = ai_client.generate(
                user_prompt=user_prompt,
                system_prompt=PROFILE_SYSTEM_PROMPT
            )
            
            # Validate AI result
            if _validate_ai_profile_result(ai_result, attempt):
                break
            
            # If validation failed and it's not the last attempt, retry
            if attempt < max_retries:
                logger.debug(f"Retrying AI generation (attempt {attempt + 2}/{max_retries + 1})...")
                ai_result = None
        except Exception as e:
            logger.error(f"Error calling AI (attempt {attempt + 1}): {e}")
            if attempt < max_retries:
                logger.debug(f"Retrying AI generation (attempt {attempt + 2}/{max_retries + 1})...")
                ai_result = None
            else:
                raise
    
    return ai_result


def is_admin(user_id: int) -> bool:
    """
    Check if user is admin.
    
    Args:
        user_id: Telegram user ID
    
    Returns:
        True if user is admin, False otherwise
    """
    return user_id in config.ADMIN_IDS

def get_requester_name(message: Message) -> str:
    """
    Extract requester name from message.
    
    Args:
        message: Telegram message object
    
    Returns:
        Formatted requester name string
    """
    if not message.from_user:
        return "User"
    
    requester_name = message.from_user.first_name or "User"
    if message.from_user.last_name:
        requester_name = f"{requester_name} {message.from_user.last_name}"
    
    return requester_name

async def send_to_admin(client: Client, message: Message, output_text: str, command_used: str = "") -> None:
    """
    Send copy of output message to admin if user is not admin.
    
    Args:
        client: Pyrogram Client instance
        message: Original Telegram message
        output_text: Formatted output text to send
        command_used: Command that was used (for logging)
    """
    if not config.ADMIN_IDS:
        return  # No admin configured
    
    user_id = message.from_user.id if message.from_user else None
    if not user_id or is_admin(user_id):
        return  # User is admin or no user info
    
    try:
        user_info = f"{message.from_user.first_name or 'Unknown'}"
        if message.from_user.last_name:
            user_info += f" {message.from_user.last_name}"
        if message.from_user.username:
            user_info += f" (@{message.from_user.username})"
        
        admin_header = (
            f"<b>📋 Forwarded from {html.escape(user_info)}</b>\n"
            f"<b>Command:</b> <code>{command_used}</code>\n"
        )
        
        full_output = admin_header + output_text
        
        # Send to all admins
        for admin_id in config.ADMIN_IDS:
            try:
                await client.send_message(admin_id, full_output, parse_mode=ParseMode.HTML)
                logger.info(f"Sent output copy to admin {admin_id} for command {command_used} from user {user_id}")
            except Exception as e:
                logger.error(f"Failed to send message to admin {admin_id}: {e}")
    except Exception as e:
        logger.error(f"Error sending to admin: {e}")

async def get_bot_username(client: Client) -> str:
    """
    Get bot username with caching to avoid FloodWait.
    
    Args:
        client: Pyrogram Client instance
    
    Returns:
        Bot username as string (e.g., "@ccmkay_bot")
    """
    global bot_username, _username_lock
    
    # Return cached username if available
    if bot_username:
        return bot_username
    
    # Prevent concurrent requests
    if _username_lock:
        return config.DEFAULT_BOT_USERNAME  # Return default while another request is in progress
    
    try:
        _username_lock = True
        me = await client.get_me()
        bot_username = f"@{me.username}" if me.username else config.DEFAULT_BOT_USERNAME
        logger.debug(f"Bot username cached: {bot_username}")
        return bot_username
    except Exception as e:
        logger.warning(f"Failed to get bot username: {e}. Using default.")
        bot_username = config.DEFAULT_BOT_USERNAME
        return bot_username
    finally:
        _username_lock = False

def is_credit_card_pattern(text: str) -> bool:
    """
    Check if input is a credit card BIN pattern (contains digits and x's).
    
    Args:
        text: Input string to check
    
    Returns:
        True if text matches credit card pattern format, False otherwise
    """
    # Pattern: digits and x's, at least 6 characters
    return bool(CREDIT_CARD_PATTERN.match(text)) and len(text) >= BIN_LENGTH and ('x' in text.lower())

def is_bin_only(text: str) -> bool:
    """
    Check if input is just a BIN (digits only, 6-15 digits).
    
    Args:
        text: Input string to check
    
    Returns:
        True if text is a valid BIN format, False otherwise
    """
    return text.isdigit() and BIN_LENGTH <= len(text) <= MAX_BIN_LENGTH

@app.on_message(filters.command("gen"))
async def handle_gen_command(client: Client, message: Message) -> None:
    """Handle credit card generation with format: BIN|MM|YYYY|CVV"""
    parts = message.text.split()
    
    if len(parts) < 2:
        help_text = """<b>🔐 CC Generator</b>

<code>/gen BIN [quantity]</code>
<code>/gen BIN|MM|YYYY|CVV [quantity]</code>

<b>Examples:</b>
• <code>/gen 415231</code> - BIN (default: 10 cards)
• <code>/gen 415231 20</code> - BIN with quantity (20 cards)
• <code>/gen 415231,412236,625814</code> - Multiple BINs (comma-separated)
• <code>/gen 415231,412236 50</code> - Multiple BINs with quantity
• <code>/gen 412236xxxx|xx|2025|xxx 15</code> - Full format with quantity
• <code>/gen 415231 {EXPORT_THRESHOLD}</code> - Export BINs to text file (quantity >= {EXPORT_THRESHOLD})

<b>💡 Tips:</b>
• Just enter BIN (6-15 digits), bot auto-generates remaining digits
• Add quantity (1-1000) after BIN to specify number of cards
• Use comma to separate multiple BINs: <code>/gen 415231,412236,625814</code>
• Or use full format: <code>BIN|MM|YYYY|CVV [quantity]</code>
• Use <code>xx</code> or <code>xxxx</code> for random values
• <b>Note:</b> If quantity >= {EXPORT_THRESHOLD}, only BINs (first 6 digits) will be exported to a text file"""
        await message.reply(help_text, parse_mode=ParseMode.HTML)
        return
    
    input_text = parts[1]
    
    # Parse quantity if provided (default: 10)
    quantity = DEFAULT_CARD_QUANTITY
    if len(parts) >= 3:
        try:
            quantity = int(parts[2])
            # Limit quantity between 1 and MAX_CARD_QUANTITY
            quantity = max(MIN_CARD_QUANTITY, min(MAX_CARD_QUANTITY, quantity))
        except ValueError:
            quantity = DEFAULT_CARD_QUANTITY
    
    # Check for multiple BINs separated by comma
    if ',' in input_text and '|' not in input_text:
        # Split by comma and process each BIN
        bin_list = [bin_str.strip() for bin_str in input_text.split(',')]
        if len(bin_list) > 1:
            await handle_multiple_bins(client, message, bin_list, quantity)
            return
    
    # Check if it's just a BIN (digits only, 6-15 digits)
    if is_bin_only(input_text):
        # Calculate how many digits needed to make 16 digits total
        digits_needed = CREDIT_CARD_LENGTH - len(input_text)
        if digits_needed > 0:
            # Create pattern with x's for remaining digits
            auto_pattern = f"{input_text}{'x' * digits_needed}|xx|xxxx|xxx"
        else:
            # BIN is already 16 digits, use as is
            auto_pattern = f"{input_text[:CREDIT_CARD_LENGTH]}|xx|xxxx|xxx"
        await handle_credit_card_generation_advanced(client, message, auto_pattern, quantity)
        return
    
    # Parse format: BIN|MM|YYYY|CVV
    if '|' in input_text:
        await handle_credit_card_generation_advanced(client, message, input_text, quantity)
    else:
        # Check if it's a BIN pattern with x's (e.g., 412236xxxx)
        if is_credit_card_pattern(input_text):
            # Auto-generate pattern: BINxxxxxx|xx|xxxx|xxx
            # Calculate how many x's needed to make 16 digits total
            fixed_digits = len(input_text.replace('x', '').replace('X', ''))
            x_needed = CREDIT_CARD_LENGTH - len(input_text)
            if x_needed > 0:
                auto_pattern = f"{input_text}{'x' * x_needed}|xx|xxxx|xxx"
            else:
                # Pattern is already 16 digits or more, use as is
                auto_pattern = f"{input_text[:CREDIT_CARD_LENGTH]}|xx|xxxx|xxx"
            await handle_credit_card_generation_advanced(client, message, auto_pattern, quantity)
        else:
            help_text = """<b>❌ Invalid Format!</b>

<code>{}</code> is not a valid format.

<b>📋 Usage:</b>
• <code>/gen 415231</code> - BIN (auto-generates remaining digits)
• <code>/gen 412236</code> - 6-digit BIN
• <code>/gen 6258142602</code> - 10-digit BIN
• <code>/gen BIN|MM|YYYY|CVV</code> - Full format

<b>Examples:</b>
• <code>/gen 412236</code> - Auto-generates 10 digits
• <code>/gen 6258142602</code> - Auto-generates 6 digits
• <code>/gen 412236xxxx|xx|2025|xxx</code> - Full format""".format(input_text)
            await message.reply(help_text, parse_mode=ParseMode.HTML)

@app.on_message(filters.command("fake"))
async def handle_fake_command(client: Client, message: Message) -> None:
    """Handle user profile generation with country code"""
    parts = message.text.split()
    
    if len(parts) < 2:
        help_text = ("<b>📋 User Profile Generator</b>\n\n"
          "<code>/fake &lt;ISO_COUNTRY_CODE&gt;</code>\n"
          "<b>Examples:</b>\n"
          "• <code>/fake US</code> - United States\n"
          "• <code>/fake FR</code> - France\n"
          "• <code>/fake JP</code> - Japan\n"
          "<b>💡 Tip:</b> Use 2-letter country codes")
        await message.reply(help_text, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
        return
    
    raw_code = parts[1].upper()
    iso_code = normalize_country_code(raw_code)
    logger.debug(f"Received /fake command for country: {raw_code} (normalized: {iso_code}) from user: {message.from_user.id if message.from_user else 'unknown'}")
    
    if not is_valid_iso_code(iso_code):
        help_text = f"""<b>❌ Invalid country code!</b>

<code>{iso_code}</code> is not a valid ISO country code.

<b>📋 Usage:</b>
<code>/fake &lt;ISO_COUNTRY_CODE&gt;</code>

<b>Examples:</b>
• <code>/fake US</code> - United States
• <code>/fake VN</code> - Vietnam  
• <code>/fake GB</code> - United Kingdom
• <code>/fake DE</code> - Germany

<b>💡 Tip:</b> Country codes must be exactly 2 letters (e.g., US, VN, FR)"""
        await message.reply(help_text, parse_mode=ParseMode.HTML)
        return
    
    try:
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)
        
        # Reset identity tracker for new request (freeze identity per request)
        tracker.reset()
        
        try:
            python_fields = generate_python_fields(iso_code)
            logger.debug(f"Python fields generated: {list(python_fields.keys())}")
        except Exception as e:
            logger.error(f"Error generating Python fields: {e}")
            logger.error(traceback.format_exc())
            await message.reply(f"Error: Failed to generate base fields - {str(e)}")
            return
        
        country_name = python_fields.get("country_name", iso_code)
        user_prompt = build_profile_prompt(iso_code)
        
        logger.debug("Calling AI client...")
        ai_result = _generate_ai_profile_with_retry(user_prompt, max_retries=MAX_AI_RETRIES)
        
        if ai_result and "full_name" in ai_result:
            # Filter out None values from AI result to avoid overwriting Python fields
            ai_result_clean = {k: v for k, v in ai_result.items() if v is not None}
            result = {**python_fields, **ai_result_clean}
            
            # Update gender based on full_name (infer from name for better accuracy)
            from data_generator import generate_gender
            result["gender"] = generate_gender(result["full_name"])
            
            result["email"] = generate_email_from_name(result["full_name"])
            logger.debug(f"Final merged profile fields: {list(result.keys())}")
            logger.info(f"Successfully generated profile for {iso_code}: {result.get('full_name', 'N/A')} in {result.get('city', 'N/A')}, {result.get('state_or_region', 'N/A')}")
            
            requester_name = get_requester_name(message)
            
            # Get bot username (cached to avoid FloodWait)
            bot_name = await get_bot_username(client)
            formatted_output = format_user_profile(result, requester_name, bot_name)
            sent_message = await message.reply(formatted_output, parse_mode=ParseMode.HTML)
            # Send copy to admin if user is not admin
            await send_to_admin(client, message, formatted_output, f"/fake {iso_code}")
        else:
            logger.warning(f"AI did not return valid response. Result: {ai_result}")
            await message.reply(
                "❌ <b>Error:</b> Failed to generate data. AI did not return valid response.\n\n"
                "Please try again or contact support if the issue persists.",
                parse_mode=ParseMode.HTML
            )
    except httpx.ConnectError as e:
        error_trace = traceback.format_exc()
        logger.error(f"Connection error: {str(e)}\n{error_trace}")
        await message.reply(
            "❌ <b>Connection Error</b>\n\n"
            "Cannot connect to AI server. Please check:\n"
            "• AI server is running\n"
            "• Network connectivity\n"
            "• Server URL configuration\n\n"
            "Contact administrator for assistance.",
            parse_mode=ParseMode.HTML
        )
    except httpx.HTTPStatusError as e:
        error_trace = traceback.format_exc()
        logger.error(f"HTTP error: {str(e)}\n{error_trace}")
        if e.response.status_code == 404:
            await message.reply(
                "❌ <b>AI Server Error (404)</b>\n\n"
                "The AI server endpoint was not found. Please check:\n"
                "• Ollama server is running\n"
                "• Model name is correct\n"
                "• API endpoint is accessible\n\n"
                "Contact administrator for assistance.",
                parse_mode=ParseMode.HTML
            )
        else:
            await message.reply(
                f"❌ <b>AI Server Error</b>\n\n"
                f"HTTP Error {e.response.status_code}: {str(e)}\n\n"
                "Please try again later or contact support.",
                parse_mode=ParseMode.HTML
            )
    except httpx.TimeoutException as e:
        error_trace = traceback.format_exc()
        logger.error(f"Timeout error: {str(e)}\n{error_trace}")
        await message.reply(
            "❌ <b>Timeout Error</b>\n\n"
            "The AI server took too long to respond. This may happen if:\n"
            "• The server is overloaded\n"
            "• The model is too large\n"
            "• Network is slow\n\n"
            "Please try again later.",
            parse_mode=ParseMode.HTML
        )
    except httpx.RequestError as e:
        error_trace = traceback.format_exc()
        logger.error(f"Request error: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Request Error</b>\n\n"
            f"Error: {str(e)}\n\n"
            "Please try again later or contact support.",
            parse_mode=ParseMode.HTML
        )
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error processing /fake command: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Error</b>\n\n"
            f"An unexpected error occurred: {str(e)}\n\n"
            "Please try again or contact support if the issue persists.",
            parse_mode=ParseMode.HTML
        )

async def handle_multiple_bins(client: Client, message: Message, bin_list: list[str], quantity: int = DEFAULT_CARD_QUANTITY) -> None:
    """Handle credit card generation for multiple BINs"""
    try:
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)
        
        start_time = time.time()
        
        # Limit quantity between 1 and MAX_CARD_QUANTITY
        count = max(MIN_CARD_QUANTITY, min(MAX_CARD_QUANTITY, quantity))
        
        all_cards = []
        all_bins = []
        valid_bins = []
        bin_data = []  # Store (bin_prefix, cards, bins) for each BIN
        
        for bin_input in bin_list:
            # Skip invalid BINs
            if not bin_input or not bin_input.replace('x', '').replace('X', '').isdigit():
                continue
            
            # Check if it's a valid BIN pattern
            if is_bin_only(bin_input) or is_credit_card_pattern(bin_input):
                # Calculate how many digits needed to make 16 digits total
                if is_bin_only(bin_input):
                    digits_needed = CREDIT_CARD_LENGTH - len(bin_input)
                    if digits_needed > 0:
                        bin_pattern = f"{bin_input}{'x' * digits_needed}"
                    else:
                        bin_pattern = bin_input[:CREDIT_CARD_LENGTH]
                else:
                    # BIN pattern with x's
                    fixed_digits = len(bin_input.replace('x', '').replace('X', ''))
                    x_needed = CREDIT_CARD_LENGTH - len(bin_input)
                    if x_needed > 0:
                        bin_pattern = f"{bin_input}{'x' * x_needed}"
                    else:
                        bin_pattern = bin_input[:CREDIT_CARD_LENGTH]
                
                # Generate cards for this BIN
                cards = generate_credit_card_number(bin_pattern, count)
                all_cards.extend(cards)
                
                # Extract BIN prefix
                bin_prefix = bin_pattern.replace('x', '').replace('X', '')[:BIN_LENGTH]
                if len(bin_prefix) < BIN_LENGTH:
                    bin_prefix = bin_prefix.ljust(BIN_LENGTH, '0')
                
                # Extract BINs from cards for this BIN
                bins_for_this = [card[:BIN_LENGTH] for card in cards]
                bin_data.append((bin_prefix, cards, bins_for_this))
                valid_bins.append(bin_prefix)
                all_bins.extend(bins_for_this)
        
        if not all_cards:
            await message.reply(
                "❌ <b>Error</b>\n\n"
                "No valid BINs found. Please check your input format.",
                parse_mode=ParseMode.HTML
            )
            return
        
        # If quantity >= threshold, export only BINs to text file (one file per BIN)
        if count >= EXPORT_THRESHOLD:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            elapsed_time = time.time() - start_time
            files_created = []
            
            # Create a separate file for each BIN
            for bin_prefix, cards, bins_for_this in bin_data:
                filename = os.path.join(tempfile.gettempdir(), f"bin_{bin_prefix}_{timestamp}.txt")
                
                with open(filename, 'w', encoding='utf-8') as f:
                    # Write BINs, one per line
                    f.write('\n'.join(bins_for_this))
                
                files_created.append((filename, bin_prefix, len(bins_for_this)))
            
            # Send each file separately
            try:
                for filename, bin_prefix, bin_count in files_created:
                    await message.reply_document(
                        document=filename,
                        caption=f"🎲 <b>Generated {bin_count} BINs</b>\n\n<b>BIN:</b> <code>{bin_prefix}</code>\n<b>Time:</b> {elapsed_time:.2f}s",
                        parse_mode=ParseMode.HTML
                    )
                logger.info(f"Exported {len(all_bins)} BINs in {len(files_created)} files from {len(valid_bins)} BIN prefixes")
            finally:
                # Clean up all temporary files
                for filename, _, _ in files_created:
                    try:
                        os.unlink(filename)
                    except Exception as e:
                        logger.warning(f"Failed to delete temp file {filename}: {e}")
            return
        
        # Format output for quantities < threshold
        output_lines = [f"🎲 <b>Generate Credit Cards</b> ({len(valid_bins)} BINs)\n"]
        
        for card in all_cards:
            expiry_month, expiry_year = generate_expiry_date()
            cvv = generate_cvv()
            output_lines.append(f"<code>{card}|{expiry_month}|{expiry_year}|{cvv}</code>")
        
        elapsed_time = time.time() - start_time
        output_lines.append(f"\n<b>Total Cards:</b> {len(all_cards)} • <b>BINs:</b> {len(valid_bins)} • <b>Time:</b> {elapsed_time:.2f}s")
        output_lines.append("")
        
        requester_name = get_requester_name(message)
        bot_name = await get_bot_username(client)
        output_lines.append(f"<b>👤 Requester:</b> {html.escape(requester_name)}")
        output_lines.append(f"<b>🤖 Bot:</b> {bot_name}")
        
        output = "\n".join(output_lines)
        await message.reply(output, parse_mode=ParseMode.HTML)
        # Send copy to admin if user is not admin
        await send_to_admin(client, message, output, f"/gen {','.join(bin_list)}")
        
        logger.info(f"Generated {len(all_cards)} credit cards from {len(valid_bins)} BINs")
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error generating credit cards for multiple BINs: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Error</b>\n\n"
            f"Failed to generate credit cards: {str(e)}",
            parse_mode=ParseMode.HTML
        )

async def handle_credit_card_generation(client: Client, message: Message, bin_pattern: str, quantity: int = DEFAULT_CARD_QUANTITY) -> None:
    """Handle credit card generation with BIN pattern"""
    try:
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)
        
        start_time = time.time()
        
        # Extract BIN prefix (first 6 digits)
        bin_prefix = bin_pattern.replace('x', '').replace('X', '')[:BIN_LENGTH]
        if len(bin_prefix) < BIN_LENGTH:
            # Pad with zeros if needed
            bin_prefix = bin_prefix.ljust(BIN_LENGTH, '0')
        
        # Limit quantity between 1 and MAX_CARD_QUANTITY
        count = max(MIN_CARD_QUANTITY, min(MAX_CARD_QUANTITY, quantity))
        cards = generate_credit_card_number(bin_pattern, count)
        
        # Generate output (fixed PIPE format: CARD|MM|YYYY|CVV)
        output_lines = ["🎲 <b>Generate Credit Cards</b>\n"]
        
        for card in cards:
            expiry_month, expiry_year = generate_expiry_date()
            cvv = generate_cvv()
            output_lines.append(f"<code>{card}|{expiry_month}|{expiry_year}|{cvv}</code>")
        
        elapsed_time = time.time() - start_time
        output_lines.append(f"\n<b>Amount:</b> {count} • <b>Time:</b> {elapsed_time:.2f}s")
        output_lines.append("")
        output_lines.append(f"<b>BIN:</b> <code>{bin_prefix}</code>")
        
        requester_name = get_requester_name(message)
        bot_name = await get_bot_username(client)
        output_lines.append(f"<b>👤 Requester:</b> {html.escape(requester_name)}")
        output_lines.append(f"<b>🤖 Bot:</b> {bot_name}")
        
        output = "\n".join(output_lines)
        await message.reply(output, parse_mode=ParseMode.HTML)
        # Send copy to admin if user is not admin
        await send_to_admin(client, message, output, f"/gen {bin_pattern}")
        
        logger.debug(f"Generated {count} credit cards with BIN pattern: {bin_pattern}")
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error generating credit cards: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Error</b>\n\n"
            f"Failed to generate credit cards: {str(e)}\n\n"
            "Please check the BIN pattern format.",
            parse_mode=ParseMode.HTML
        )

# BIN info cache to avoid repeated AI calls
_bin_info_cache: Dict[str, Dict[str, str]] = {}

async def get_bin_info_with_ai(
    client: Client, 
    bin_prefix: str, 
    chat_id: int | None = None
) -> Dict[str, str]:
    """
    Get BIN info with AI fallback if not in database.
    
    Args:
        client: Pyrogram Client instance
        bin_prefix: 6-digit BIN prefix
        chat_id: Optional chat ID for typing indicator
    
    Returns:
        Dictionary with BIN information (type, network, level, bank, country, country_code)
    """
    # Check cache first
    if bin_prefix in _bin_info_cache:
        return _bin_info_cache[bin_prefix]
    
    # Try static database first
    from data_generator import get_bin_info
    bin_info = get_bin_info(bin_prefix)
    
    # If found in database and not UNKNOWN, cache and return
    if bin_info.get("network") != "UNKNOWN" and bin_info.get("bank") != "Unknown Bank":
        _bin_info_cache[bin_prefix] = bin_info
        return bin_info
    
    # If not found, try AI lookup
    try:
        logger.debug(f"BIN {bin_prefix} not in database, trying AI lookup...")
        
        # Send typing indicator to show bot is working
        if chat_id:
            try:
                await client.send_chat_action(chat_id, ChatAction.TYPING)
            except Exception as e:
                logger.warning(f"Failed to send typing action: {e}")
        
        bin_prompt = f"""What is the BIN (Bank Identification Number) information for BIN {bin_prefix}?

IMPORTANT: Use accurate, real-world BIN database information. BIN lookup is critical for financial data accuracy.

Return ONLY valid JSON with these fields:
- "type": CREDIT or DEBIT (must be accurate based on actual card type)
- "network": VISA, MASTERCARD, AMEX, DISCOVER, CHINA_UNIONPAY, or other network name (must match actual network)
- "level": CLASSIC, STANDARD, GOLD, PLATINUM, BUSINESS, or other level
- "bank": Bank name (full official name, must be the actual issuing bank)
- "country": Country name (must be the actual country where the bank is located)
- "country_code": ISO 3166-1 alpha-2 country code (2 letters, must be accurate)

Rules:
1. BIN {bin_prefix} - Look up the actual bank and network for this specific BIN
2. Be precise: Mastercard BINs start with 5, Visa BINs start with 4
3. Use real bank names, not generic placeholders
4. Country must match the bank's actual location

Example: {{"type": "DEBIT", "network": "MASTERCARD", "level": "STANDARD", "bank": "Banco Nacional de Mexico, S.A.", "country": "Mexico", "country_code": "MX"}}

Return only valid JSON, no other text."""
        
        ai_result = ai_client.generate(
            user_prompt=bin_prompt,
            system_prompt=BIN_SYSTEM_PROMPT
        )
        
        if ai_result and isinstance(ai_result, dict):
            # Validate and use AI result
            if "network" in ai_result and "bank" in ai_result:
                bin_info = {
                    "type": ai_result.get("type", "CREDIT").upper(),
                    "network": ai_result.get("network", "UNKNOWN").upper(),
                    "level": ai_result.get("level", "STANDARD").upper(),
                    "bank": ai_result.get("bank", "Unknown Bank"),
                    "country": ai_result.get("country", "Unknown"),
                    "country_code": ai_result.get("country_code", "XX").upper()
                }
                # Cache the result
                _bin_info_cache[bin_prefix] = bin_info
                logger.debug(f"AI found BIN info for {bin_prefix}: {bin_info['network']} - {bin_info['bank']}")
                return bin_info
    except Exception as e:
        logger.error(f"Error getting BIN info from AI: {e}")
    
    # Fallback to default
    return bin_info

async def handle_credit_card_generation_advanced(client: Client, message: Message, pattern: str, quantity: int = DEFAULT_CARD_QUANTITY) -> None:
    """Handle credit card generation with format: BIN|MM|YYYY|CVV"""
    try:
        await client.send_chat_action(message.chat.id, ChatAction.TYPING)
        
        start_time = time.time()
        
        # Parse format: BIN|MM|YYYY|CVV
        parts = pattern.split('|')
        if len(parts) != 4:
            await message.reply(
                "❌ <b>Invalid Format</b>\n\n"
                "Format must be: <code>BIN|MM|YYYY|CVV</code>\n\n"
                "Example: <code>412236xxxx|xx|2025|xxx</code>",
                parse_mode=ParseMode.HTML
            )
            return
        
        bin_pattern, mm_pattern, yyyy_pattern, cvv_pattern = parts
        
        # Extract BIN prefix
        bin_prefix = bin_pattern.replace('x', '').replace('X', '')[:BIN_LENGTH]
        if len(bin_prefix) < BIN_LENGTH:
            bin_prefix = bin_prefix.ljust(BIN_LENGTH, '0')
        
        # Limit quantity between 1 and MAX_CARD_QUANTITY
        count = max(MIN_CARD_QUANTITY, min(MAX_CARD_QUANTITY, quantity))
        cards = generate_credit_card_number(bin_pattern, count)
        
        # If quantity >= threshold, export only BINs to text file
        if count >= EXPORT_THRESHOLD:
            # Extract BINs (first 6 digits) from each card
            bins = [card[:BIN_LENGTH] for card in cards]
            
            # Create temporary file with descriptive name
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(tempfile.gettempdir(), f"bin_{bin_prefix}_{timestamp}.txt")
            
            with open(filename, 'w', encoding='utf-8') as f:
                # Write BINs, one per line
                f.write('\n'.join(bins))
            
            try:
                elapsed_time = time.time() - start_time
                await message.reply_document(
                    document=filename,
                    caption=f"🎲 <b>Generated {count} BINs</b>\n\n<b>Time:</b> {elapsed_time:.2f}s\n<b>BIN Prefix:</b> <code>{bin_prefix}</code>",
                    parse_mode=ParseMode.HTML
                )
                logger.info(f"Exported {count} BINs to file for pattern: {pattern}")
            finally:
                # Clean up temporary file
                try:
                    os.unlink(filename)
                except Exception as e:
                    logger.warning(f"Failed to delete temp file {filename}: {e}")
            return
        
        # Format output for quantities < threshold
        output_lines = ["🎲 <b>Generate Credit Cards</b>\n"]
        
        for card in cards:
            # Parse MM pattern
            if mm_pattern.lower() in ['xx', 'xxxx'] or mm_pattern == '':
                expiry_month, _ = generate_expiry_date()
            else:
                try:
                    expiry_month = f"{int(mm_pattern):02d}"
                except (ValueError, TypeError):
                    expiry_month, _ = generate_expiry_date()
            
            # Parse YYYY pattern
            if yyyy_pattern.lower() in ['xxxx', 'xx'] or yyyy_pattern == '':
                _, expiry_year = generate_expiry_date()
            else:
                try:
                    expiry_year = str(int(yyyy_pattern))
                except (ValueError, TypeError):
                    _, expiry_year = generate_expiry_date()
            
            # Parse CVV pattern
            if cvv_pattern.lower() in ['xxx', 'xx', 'xxxx'] or cvv_pattern == '':
                cvv = generate_cvv()
            else:
                try:
                    cvv = f"{int(cvv_pattern):03d}"
                except (ValueError, TypeError):
                    cvv = generate_cvv()
            
            output_lines.append(f"<code>{card}|{expiry_month}|{expiry_year}|{cvv}</code>")
        
        elapsed_time = time.time() - start_time
        output_lines.append(f"\n<b>Amount:</b> {count} • <b>Time:</b> {elapsed_time:.2f}s")
        output_lines.append("")
        
        requester_name = get_requester_name(message)
        bot_name = await get_bot_username(client)
        output_lines.append(f"<b>👤 Requester:</b> {html.escape(requester_name)}")
        output_lines.append(f"<b>🤖 Bot:</b> {bot_name}")
        
        output = "\n".join(output_lines)
        await message.reply(output, parse_mode=ParseMode.HTML)
        # Send copy to admin if user is not admin
        await send_to_admin(client, message, output, f"/gen {pattern}")
        
        logger.info(f"Generated {count} credit cards with pattern: {pattern}")
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error generating credit cards: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Error</b>\n\n"
            f"Failed to generate credit cards: {str(e)}\n\n"
            "Please check the format: <code>BIN|MM|YYYY|CVV</code>",
            parse_mode=ParseMode.HTML
        )

@app.on_message(filters.command("bin"))
async def handle_bin_command(client: Client, message: Message) -> None:
    """Handle BIN info lookup"""
    parts = message.text.split()
    
    if len(parts) < 2:
        help_text = """<b>💳 BIN Info</b>

<code>/bin &lt;6-digit&gt;</code>

<b>Example:</b>
• <code>/bin 412236</code>

<b>💡 Tip:</b> Enter 6-digit BIN to get card information"""
        await message.reply(help_text, parse_mode=ParseMode.HTML)
        return
    
    bin_input = parts[1].strip()
    
    # Validate 6-digit BIN
    if not bin_input.isdigit() or len(bin_input) != BIN_LENGTH:
        await message.reply(
            f"❌ <b>Invalid BIN</b>\n\n"
            f"BIN must be exactly 6 digits.\n\n"
            f"Example: <code>/bin 412236</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    # Get BIN info (try database first, then AI)
    bin_info = await get_bin_info_with_ai(client, bin_input, message.chat.id)
    
    output_lines = [
        "<b>💳 BIN Information</b>\n",
        f"<b>BIN:</b> <code>{bin_input}</code>",
        f"<b>Type:</b> {bin_info['type']}",
        f"<b>Network:</b> {bin_info['network']}",
        f"<b>Level:</b> {bin_info['level']}",
        f"<b>Bank:</b> {bin_info['bank']}",
        f"<b>Country:</b> {bin_info['country']} ({bin_info['country_code']}) {get_country_flag_emoji(bin_info['country_code'])}"
    ]
    
    output = "\n".join(output_lines)
    await message.reply(output, parse_mode=ParseMode.HTML)
    # Send copy to admin if user is not admin
    await send_to_admin(client, message, output, f"/bin {bin_input}")
    
    logger.info(f"BIN lookup: {bin_input}")

# IBAN command has been removed

@app.on_message(filters.command("me"))
async def handle_me_command(client: Client, message: Message) -> None:
    """Handle user profile info"""
    if not message.from_user:
        await message.reply("❌ Unable to get user information.")
        return
    
    user = message.from_user
    output_lines = [
        "<b>👤 Profile Info</b>\n",
        f"<b>ID:</b> <code>{user.id}</code>",
        f"<b>First Name:</b> {html.escape(user.first_name or 'N/A')}",
    ]
    
    if user.last_name:
        output_lines.append(f"<b>Last Name:</b> {html.escape(user.last_name)}")
    
    if user.username:
        output_lines.append(f"<b>Username:</b> @{user.username}")
    
    if user.language_code:
        output_lines.append(f"<b>Language:</b> {user.language_code}")
    
    output_lines.append(f"\n<b>💡 Tip:</b> Use <code>/fake</code> to generate fake user profiles")
    
    output = "\n".join(output_lines)
    await message.reply(output, parse_mode=ParseMode.HTML)
    # Send copy to admin if user is not admin
    await send_to_admin(client, message, output, "/me")
    
    logger.info(f"Profile info requested by user: {user.id}")

@app.on_message(filters.command("country"))
async def handle_country_command(client: Client, message: Message) -> None:
    """Handle country/ISO code lookup"""
    parts = message.text.split()
    
    if len(parts) < 2:
        help_text = """<b>🌍 Country/ISO Code Lookup</b>

<code>/country &lt;country_name_or_iso_code&gt;</code>

<b>Examples:</b>
• <code>/country US</code> - Look up by ISO code
• <code>/country United States</code> - Search by country name
• <code>/country germany</code> - Partial name search
• <code>/country japan</code> - Find ISO code for Japan

<b>💡 Tip:</b> 
• Enter ISO code (2 letters) to get country name
• Enter country name (full or partial) to find ISO code
• Search is case-insensitive"""
        await message.reply(help_text, parse_mode=ParseMode.HTML)
        return
    
    search_term = ' '.join(parts[1:]).strip()
    
    if not search_term:
        await message.reply(
            "❌ <b>Invalid input</b>\n\n"
            "Please provide a country name or ISO code.\n\n"
            "Example: <code>/country US</code> or <code>/country United States</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    search_term_upper = search_term.upper()
    
    # First, check if it's a valid ISO code (2 letters)
    if len(search_term) == 2 and search_term.isalpha():
        try:
            country = pycountry.countries.get(alpha_2=search_term_upper)
            if country:
                flag_emoji = get_country_flag_emoji(search_term_upper)
                output = (
                    f"<b>🌍 Country Information</b>\n\n"
                    f"<b>ISO Code:</b> <code>{search_term_upper}</code>\n"
                    f"<b>Country:</b> {country.name} {flag_emoji}\n\n"
                    f"<b>💡 Usage:</b>\n"
                    f"• <code>/fake {search_term_upper}</code> - Generate fake profile\n"
                )
                await message.reply(output, parse_mode=ParseMode.HTML)
                await send_to_admin(client, message, output, f"/country {search_term_upper}")
                logger.info(f"Country lookup by ISO: {search_term_upper} -> {country.name}")
                return
        except Exception as e:
            logger.debug(f"Error looking up ISO code {search_term_upper}: {e}")
    
    # Search by country name (case-insensitive partial match)
    matches = []
    search_lower = search_term.lower()
    
    try:
        for country in pycountry.countries:
            if hasattr(country, 'alpha_2') and hasattr(country, 'name'):
                country_name_lower = country.name.lower()
                # Check if search term matches country name (partial or full)
                if search_lower in country_name_lower or country_name_lower.startswith(search_lower):
                    matches.append((country.alpha_2, country.name))
        
        # Also check common names and aliases
        if not matches:
            # Check aliases
            normalized = normalize_country_code(search_term_upper)
            if normalized != search_term_upper:
                try:
                    country = pycountry.countries.get(alpha_2=normalized)
                    if country:
                        matches.append((normalized, country.name))
                except Exception:
                    pass
        
        if not matches:
            output = (
                f"❌ <b>Country not found</b>\n\n"
                f"No country found matching: <code>{html.escape(search_term)}</code>\n\n"
                f"<b>💡 Tips:</b>\n"
                f"• Try using the full country name\n"
                f"• Or use 2-letter ISO code (e.g., <code>US</code>, <code>GB</code>)\n"
                f"• Examples: <code>/country United States</code> or <code>/country US</code>"
            )
            await message.reply(output, parse_mode=ParseMode.HTML)
            return
        
        # Limit results to avoid message being too long
        if len(matches) > MAX_COUNTRY_SEARCH_RESULTS:
            matches = matches[:MAX_COUNTRY_SEARCH_RESULTS]
            output_lines = [
                f"<b>🌍 Country Search Results</b>\n",
                f"Found {len(matches)}+ matches for: <code>{html.escape(search_term)}</code>\n",
                f"<b>Showing first {MAX_COUNTRY_SEARCH_RESULTS} results:</b>\n"
            ]
        else:
            output_lines = [
                f"<b>🌍 Country Search Results</b>\n",
                f"Found {len(matches)} match(es) for: <code>{html.escape(search_term)}</code>\n"
            ]
        
        for iso_code, country_name in matches:
            flag_emoji = get_country_flag_emoji(iso_code)
            output_lines.append(f"• {flag_emoji} <b>{country_name}</b> - <code>{iso_code}</code>")
        
        output_lines.append(f"\n<b>💡 Usage:</b>")
        output_lines.append(f"• <code>/fake {matches[0][0]}</code> - Generate fake profile")
        
        output = "\n".join(output_lines)
        await message.reply(output, parse_mode=ParseMode.HTML)
        await send_to_admin(client, message, output, f"/country {search_term}")
        logger.info(f"Country search: '{search_term}' -> {len(matches)} matches")
        
    except Exception as e:
        error_trace = traceback.format_exc()
        logger.error(f"Error in country lookup: {str(e)}\n{error_trace}")
        await message.reply(
            f"❌ <b>Error</b>\n\n"
            f"Failed to search for country: {str(e)}",
            parse_mode=ParseMode.HTML
        )


@app.on_message(filters.command("iban"))
async def handle_iban_command(client: Client, message: Message) -> None:
    """Generate IBANs for one or multiple country codes."""
    parts = message.text.split()

    if len(parts) < 2:
        await message.reply(
            "<b>🏦 IBAN Generator</b>\n\n"
            "<code>/iban COUNTRY[,COUNTRY...] [COUNT]</code>\n\n"
            "Examples:\n"
            "• <code>/iban DE</code>\n"
            "• <code>/iban DE,NL,GB</code>\n"
            "• <code>/iban DE 3</code> (3 IBANs for DE)\n"
            "• <code>/iban DE,NL 2</code> (2 each)",
            parse_mode=ParseMode.HTML,
        )
        return

    countries_raw = parts[1]
    count = 1
    if len(parts) >= 3:
        try:
            count = max(1, min(50, int(parts[2])))
        except ValueError:
            count = 1

    country_codes = [c.strip().upper() for c in countries_raw.split(",") if c.strip()]
    country_codes = country_codes[:10]  # safety cap

    if not country_codes:
        await message.reply("❌ Please provide at least one country code.", parse_mode=ParseMode.HTML)
        return

    lines = ["<b>🏦 IBANs</b>"]
    errors = []

    for code in country_codes:
        iso = normalize_country_code(code)
        if not is_valid_iso_code(iso):
            errors.append(f"{code}: invalid ISO code")
            continue
        try:
            for _ in range(count):
                iban_info = generate_iban(iso)
                lines.append(
                    f"{iban_info['flag']} <b>{iban_info['iso']}</b> "
                    f"<code>{iban_info['iban']}</code>"
                )
        except IBANGenerationError:
            errors.append(f"{iso}: unsupported")
        except Exception as exc:
            logger.error(f"Failed to generate IBAN for {iso}: {exc}")
            errors.append(f"{iso}: error")

    if errors:
        lines.append("")
        lines.append("<b>⚠️ Issues</b>")
        lines.extend(errors)

    output = "\n".join(lines)
    await message.reply(output, parse_mode=ParseMode.HTML)
    await send_to_admin(client, message, output, f"/iban {countries_raw}")
    logger.info(f"Generated IBANs for {country_codes} x{count}")

@app.on_message(filters.command("menu"))
async def handle_menu_command(client: Client, message: Message) -> None:
    """Show bot commands menu"""
    menu_text = f"""<b>📜 Quick Menu</b>

<b>💳 BIN</b>
• <code>/bin 412236</code> → bank + network

<b>🔐 Cards</b>
• <code>/gen 415231 [qty]</code>
• <code>/gen BIN|MM|YYYY|CVV [qty]</code>

<b>🏦 IBAN</b>
• <code>/iban DE</code> • <code>/iban DE,NL</code> • <code>/iban DE 5</code>

<b>📍 Fake Profile</b>
• <code>/fake US</code> • <code>/fake FR</code> • <code>/fake VN</code>

<b>🌍 Country</b>
• <code>/country US</code> or <code>/country United States</code>

<b>👤 Me</b>
• <code>/me</code>

<i>Qty 1–{MAX_CARD_QUANTITY}. Exports when ≥{EXPORT_THRESHOLD}.</i>"""
    
    await message.reply(menu_text, parse_mode=ParseMode.HTML)
    logger.info("Menu requested")

if __name__ == "__main__":
    app.run()

