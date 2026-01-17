"""
Configuration and logging setup.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def setup_logging(level: str = None):
    """
    Set up logging configuration.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    if level is None:
        level = os.getenv('LOG_LEVEL', 'INFO')

    # Create logs directory if it doesn't exist
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / 'notion_shoprite.log'),
            logging.StreamHandler()
        ]
    )

    # Reduce noise from some libraries
    logging.getLogger('playwright').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)


class Config:
    """Application configuration."""

    # Notion
    NOTION_API_TOKEN = os.getenv('NOTION_API_TOKEN')
    NOTION_DATABASE_ID = os.getenv('NOTION_DATABASE_ID')

    # ShopRite
    SHOPRITE_EMAIL = os.getenv('SHOPRITE_EMAIL')
    SHOPRITE_PASSWORD = os.getenv('SHOPRITE_PASSWORD')

    # Options
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    HEADLESS_MODE = os.getenv('HEADLESS_MODE', 'true').lower() == 'true'

    @classmethod
    def validate(cls) -> bool:
        """
        Validate that all required configuration is present.

        Returns:
            True if valid, False otherwise
        """
        missing = []

        if not cls.NOTION_API_TOKEN:
            missing.append('NOTION_API_TOKEN')

        if not cls.NOTION_DATABASE_ID:
            missing.append('NOTION_DATABASE_ID')

        if not cls.SHOPRITE_EMAIL:
            missing.append('SHOPRITE_EMAIL')

        if not cls.SHOPRITE_PASSWORD:
            missing.append('SHOPRITE_PASSWORD')

        if missing:
            print(f"Error: Missing required environment variables: {', '.join(missing)}")
            print("\nPlease create a .env file with the following variables:")
            for var in missing:
                print(f"  {var}=...")
            print("\nSee .env.example for a template.")
            return False

        return True
