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
    
    # Create logs directory - will be at /app/app/logs in Docker, mounted to ./app/logs on host
    logs_dir = Path(config.LOG_DIR)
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

