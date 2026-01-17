"""
Notion API client for accessing recipe database and extracting ingredients.
"""

import logging
from typing import List, Dict, Any, Optional
from notion_client import Client
from notion_client.errors import APIResponseError

logger = logging.getLogger(__name__)


class NotionRecipeClient:
    """Client for interacting with Notion Recipe Book database."""

    def __init__(self, api_token: str, database_id: str):
        """
        Initialize Notion client.

        Args:
            api_token: Notion integration API token
            database_id: ID of the Recipe Book database
        """
        self.client = Client(auth=api_token)
        self.database_id = database_id
        logger.info("Notion client initialized")

    def get_all_recipes(self) -> List[Dict[str, Any]]:
        """
        Fetch all recipes from the Recipe Book database.

        Returns:
            List of recipe dictionaries with id, title, and url
        """
        try:
            logger.info(f"Fetching recipes from database {self.database_id}")
            recipes = []

            # Query the database
            response = self.client.databases.query(database_id=self.database_id)

            for page in response.get("results", []):
                recipe = self._extract_recipe_info(page)
                if recipe:
                    recipes.append(recipe)

            # Handle pagination
            while response.get("has_more"):
                response = self.client.databases.query(
                    database_id=self.database_id,
                    start_cursor=response.get("next_cursor")
                )
                for page in response.get("results", []):
                    recipe = self._extract_recipe_info(page)
                    if recipe:
                        recipes.append(recipe)

            logger.info(f"Found {len(recipes)} recipes")
            return recipes

        except APIResponseError as e:
            logger.error(f"Error fetching recipes: {e}")
            raise

    def _extract_recipe_info(self, page: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Extract basic recipe information from a Notion page.

        Args:
            page: Notion page object

        Returns:
            Dictionary with recipe id, title, and url
        """
        try:
            page_id = page["id"]
            url = page["url"]

            # Extract title from properties
            # The title property might be under different names, commonly "Name" or "Title"
            title = "Untitled"
            properties = page.get("properties", {})

            for prop_name, prop_value in properties.items():
                if prop_value.get("type") == "title":
                    title_array = prop_value.get("title", [])
                    if title_array:
                        title = title_array[0].get("plain_text", "Untitled")
                    break

            return {
                "id": page_id,
                "title": title,
                "url": url
            }

        except Exception as e:
            logger.warning(f"Error extracting recipe info: {e}")
            return None

    def get_recipe_content(self, page_id: str) -> str:
        """
        Retrieve the full content/body of a recipe page.

        Args:
            page_id: Notion page ID

        Returns:
            Full text content of the page
        """
        try:
            logger.info(f"Fetching content for page {page_id}")

            # Get all blocks (content) from the page
            blocks = self.client.blocks.children.list(block_id=page_id)

            content_parts = []
            for block in blocks.get("results", []):
                text = self._extract_text_from_block(block)
                if text:
                    content_parts.append(text)

            # Handle pagination for pages with many blocks
            while blocks.get("has_more"):
                blocks = self.client.blocks.children.list(
                    block_id=page_id,
                    start_cursor=blocks.get("next_cursor")
                )
                for block in blocks.get("results", []):
                    text = self._extract_text_from_block(block)
                    if text:
                        content_parts.append(text)

            full_content = "\n".join(content_parts)
            logger.debug(f"Retrieved {len(content_parts)} content blocks")

            return full_content

        except APIResponseError as e:
            logger.error(f"Error fetching page content: {e}")
            raise

    def _extract_text_from_block(self, block: Dict[str, Any]) -> str:
        """
        Extract text content from a Notion block.

        Args:
            block: Notion block object

        Returns:
            Plain text from the block
        """
        block_type = block.get("type")

        if not block_type:
            return ""

        block_data = block.get(block_type, {})

        # Handle different block types
        if block_type in ["paragraph", "heading_1", "heading_2", "heading_3",
                          "bulleted_list_item", "numbered_list_item", "to_do", "quote"]:
            rich_text = block_data.get("rich_text", [])
            text_parts = [rt.get("plain_text", "") for rt in rich_text]
            return "".join(text_parts)

        elif block_type == "code":
            rich_text = block_data.get("rich_text", [])
            text_parts = [rt.get("plain_text", "") for rt in rich_text]
            return "".join(text_parts)

        elif block_type == "callout":
            rich_text = block_data.get("rich_text", [])
            text_parts = [rt.get("plain_text", "") for rt in rich_text]
            return "".join(text_parts)

        return ""

    def get_recipe_by_id(self, recipe_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific recipe by its ID.

        Args:
            recipe_id: Notion page ID

        Returns:
            Recipe dictionary with id, title, url, and content
        """
        try:
            page = self.client.pages.retrieve(page_id=recipe_id)
            recipe_info = self._extract_recipe_info(page)

            if recipe_info:
                recipe_info["content"] = self.get_recipe_content(recipe_id)
                return recipe_info

            return None

        except APIResponseError as e:
            logger.error(f"Error fetching recipe {recipe_id}: {e}")
            raise

    def search_recipes(self, query: str) -> List[Dict[str, Any]]:
        """
        Search for recipes by name.

        Args:
            query: Search query

        Returns:
            List of matching recipes
        """
        all_recipes = self.get_all_recipes()
        query_lower = query.lower()

        matches = [
            recipe for recipe in all_recipes
            if query_lower in recipe["title"].lower()
        ]

        logger.info(f"Found {len(matches)} recipes matching '{query}'")
        return matches
