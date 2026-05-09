# utils.py - Helper functions for the Email Automation System

import os
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def setup_logging():
    """
    Sets up the logging configuration.
    Logs are saved to logs/app.log and also shown in the terminal.
    """
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler("logs/app.log"),     # Save to file
            logging.StreamHandler()                   # Show in terminal
        ]
    )
    return logging.getLogger(__name__)


def get_env_variable(key: str, default=None):
    """
    Safely retrieves environment variable.
    Never hardcode passwords - always use .env file!
    """
    value = os.getenv(key, default)
    if value is None:
        raise ValueError(f"Missing required environment variable: {key}")
    return value


def is_dry_run() -> bool:
    """
    Check if we are in DRY RUN mode.
    In dry run mode: emails are NOT actually sent.
    Perfect for testing without real email sending.
    """
    return get_env_variable("DRY_RUN", "True").lower() == "true"


def get_current_timestamp() -> str:
    """Returns current timestamp as formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def ensure_directories():
    """Create required directories if they don't exist."""
    directories = ["data", "templates", "outputs", "logs", "images", "docs"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ All required directories are ready.")