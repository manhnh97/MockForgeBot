"""
Configuration module for MockForgeBot.

Centralizes all configuration settings from environment variables
with sensible defaults.
"""
import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration."""
    
    # Telegram Bot Configuration
    TELEGRAM_API_ID: int = int(os.getenv("TELEGRAM_API_ID", "0"))
    TELEGRAM_API_HASH: str = os.getenv("TELEGRAM_API_HASH", "")
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    DEFAULT_BOT_USERNAME: str = os.getenv("DEFAULT_BOT_USERNAME", "@ccmkay_bot")
    
    # AI/Ollama Configuration removed - using Faker library instead
    
    # Admin Configuration
    ADMIN_IDS: List[int] = []
    
    # Bot Session Configuration
    BOT_SESSION_NAME: str = os.getenv("BOT_SESSION_NAME", "mock_forge_bot")
    
    # Logging Configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "DEBUG")
    LOG_DIR: str = os.getenv("LOG_DIR", "app/logs")
    
    @classmethod
    def _load_admin_ids(cls) -> List[int]:
        """Load admin IDs from environment variable."""
        admin_ids_str = os.getenv("ADMIN_IDS", "")
        if not admin_ids_str:
            return []
        
        admin_ids = []
        for uid in admin_ids_str.split(","):
            uid = uid.strip()
            if uid.isdigit():
                admin_ids.append(int(uid))
        
        return admin_ids
    
    @classmethod
    def validate(cls) -> bool:
        """
        Validate that required configuration is present.
        
        For API mode, Telegram config is optional.
        For Bot mode, Telegram config is required.
        
        Returns:
            True if configuration is valid, False otherwise
        """
        # Telegram config is optional for API-only mode
        # If any Telegram config is set, all must be set
        has_telegram_config = any([
            cls.TELEGRAM_API_ID,
            cls.TELEGRAM_API_HASH,
            cls.TELEGRAM_BOT_TOKEN
        ])
        
        if has_telegram_config:
            required = [
                ("TELEGRAM_API_ID", cls.TELEGRAM_API_ID),
                ("TELEGRAM_API_HASH", cls.TELEGRAM_API_HASH),
                ("TELEGRAM_BOT_TOKEN", cls.TELEGRAM_BOT_TOKEN),
            ]
            
            for name, value in required:
                if not value:
                    return False
        
        return True
    
    @classmethod
    def get_missing_config(cls) -> List[str]:
        """
        Get list of missing required configuration keys.
        
        Returns:
            List of missing configuration key names
        """
        missing = []
        
        if not cls.TELEGRAM_API_ID:
            missing.append("TELEGRAM_API_ID")
        if not cls.TELEGRAM_API_HASH:
            missing.append("TELEGRAM_API_HASH")
        if not cls.TELEGRAM_BOT_TOKEN:
            missing.append("TELEGRAM_BOT_TOKEN")
        
        return missing


# Initialize admin IDs
Config.ADMIN_IDS = Config._load_admin_ids()

# Create a singleton instance for easy access
config = Config()
