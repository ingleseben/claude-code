#!/usr/bin/env python3
"""
Main entry point for Notion to ShopRite integration.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from notion_shoprite.config import Config, setup_logging
from notion_shoprite.notion_client import NotionRecipeClient
from notion_shoprite.cli import RecipeShoppingCLI


def main():
    """Main entry point."""
    # Setup logging
    setup_logging()

    # Validate configuration
    if not Config.validate():
        sys.exit(1)

    # Initialize Notion client
    try:
        notion_client = NotionRecipeClient(
            api_token=Config.NOTION_API_TOKEN,
            database_id=Config.NOTION_DATABASE_ID
        )
    except Exception as e:
        print(f"Error initializing Notion client: {e}")
        sys.exit(1)

    # Initialize and run CLI
    cli = RecipeShoppingCLI(
        notion_client=notion_client,
        shoprite_email=Config.SHOPRITE_EMAIL,
        shoprite_password=Config.SHOPRITE_PASSWORD,
        headless=Config.HEADLESS_MODE
    )

    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
