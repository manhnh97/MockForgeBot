"""
Logger configuration module
"""
import logging
from datetime import datetime
from pathlib import Path
from config import config


def setup_logger(name: str = "mock_forge_bot") -> logging.Logger:
    """
    Setup logger with file and console handlers.
    
    Log levels are configurable via LOG_LEVEL environment variable.
    Default: INFO for file, WARNING for console (to reduce verbosity).
    """
    
    # Create logs directory - ensures logs are written to app/logs/
    # In Docker: /app/app/logs, on host: ./app/logs
    logs_dir = Path(config.LOG_DIR)
    # If LOG_DIR is relative and starts with "app/", resolve it relative to workspace root
    # Otherwise, resolve relative to the app directory (where logger_config.py is located)
    if not logs_dir.is_absolute():
        if config.LOG_DIR.startswith("app/"):
            # If LOG_DIR is "app/logs", resolve from workspace root
            # This works when running from workspace root or from app/ directory
            import os
            # Try to find workspace root (parent of app/ directory)
            app_dir = Path(__file__).parent  # app/ directory
            workspace_root = app_dir.parent  # workspace root
            logs_dir = workspace_root / config.LOG_DIR
        else:
            # Relative path like "logs" - resolve relative to app directory
            app_dir = Path(__file__).parent
            logs_dir = app_dir / config.LOG_DIR
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    
    # Parse log level from config (default to INFO to reduce verbosity)
    log_level_map = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }
    file_log_level = log_level_map.get(config.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(file_log_level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # File handler - logs to file with date
    log_file = logs_dir / f"bot_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(file_log_level)
    
    # Console handler - reduced verbosity (WARNING level for console)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)  # Only show warnings and errors
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

