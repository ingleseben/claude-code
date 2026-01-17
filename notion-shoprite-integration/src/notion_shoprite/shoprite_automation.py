"""
ShopRite web automation for adding ingredients to cart.
"""

import logging
import time
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright, Page, Browser, TimeoutError
from .ingredient_parser import Ingredient

logger = logging.getLogger(__name__)


class ShopRiteAutomation:
    """Automates ShopRite website interactions for adding items to cart."""

    BASE_URL = "https://www.shoprite.com"
    LOGIN_URL = "https://www.shoprite.com/account/sign-in"

    def __init__(self, email: str, password: str, headless: bool = True):
        """
        Initialize ShopRite automation.

        Args:
            email: ShopRite account email
            password: ShopRite account password
            headless: Run browser in headless mode
        """
        self.email = email
        self.password = password
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
        self.is_logged_in = False
        self.failed_items: List[Dict[str, str]] = []
        self.added_items: List[Dict[str, str]] = []

    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

    def start(self):
        """Start the browser and initialize the page."""
        logger.info("Starting browser")
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)

        # Create context with user agent to avoid detection
        context = self.browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )

        self.page = context.new_page()
        logger.info("Browser started successfully")

    def close(self):
        """Close the browser."""
        if self.page:
            self.page.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        logger.info("Browser closed")

    def login(self) -> bool:
        """
        Log in to ShopRite account.

        Returns:
            True if login successful, False otherwise
        """
        try:
            logger.info("Attempting to log in to ShopRite")
            self.page.goto(self.LOGIN_URL, wait_until="networkidle")

            # Wait for and fill email
            logger.debug("Entering email")
            email_input = self.page.wait_for_selector('input[type="email"], input[name="email"], input[id*="email"]', timeout=10000)
            email_input.fill(self.email)

            # Fill password
            logger.debug("Entering password")
            password_input = self.page.wait_for_selector('input[type="password"], input[name="password"]', timeout=10000)
            password_input.fill(self.password)

            # Click sign in button
            logger.debug("Clicking sign in button")
            sign_in_button = self.page.wait_for_selector('button[type="submit"], button:has-text("Sign In")', timeout=10000)
            sign_in_button.click()

            # Wait for navigation or error message
            time.sleep(3)

            # Check if login was successful
            # This might need adjustment based on actual ShopRite site behavior
            current_url = self.page.url

            if "sign-in" not in current_url.lower() or self._check_logged_in_state():
                self.is_logged_in = True
                logger.info("Successfully logged in to ShopRite")
                return True
            else:
                logger.error("Login failed - still on sign-in page")
                return False

        except TimeoutError as e:
            logger.error(f"Timeout during login: {e}")
            return False
        except Exception as e:
            logger.error(f"Error during login: {e}")
            return False

    def _check_logged_in_state(self) -> bool:
        """
        Check if user is currently logged in.

        Returns:
            True if logged in, False otherwise
        """
        try:
            # Look for common logged-in indicators
            # This may need to be adjusted based on actual ShopRite site
            account_indicators = [
                'text="My Account"',
                'text="Sign Out"',
                'text="Logout"',
                '[aria-label*="Account"]'
            ]

            for indicator in account_indicators:
                try:
                    self.page.wait_for_selector(indicator, timeout=2000)
                    return True
                except:
                    continue

            return False
        except:
            return False

    def set_delivery_method(self) -> bool:
        """
        Set fulfillment method to delivery.

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info("Setting delivery method")

            # This is site-specific and may need adjustment
            # Look for delivery/pickup selector
            try:
                delivery_button = self.page.wait_for_selector(
                    'button:has-text("Delivery"), [aria-label*="Delivery"], a:has-text("Delivery")',
                    timeout=5000
                )
                delivery_button.click()
                time.sleep(2)
                logger.info("Delivery method set")
                return True
            except TimeoutError:
                logger.warning("Could not find delivery method selector - may already be set")
                return True

        except Exception as e:
            logger.error(f"Error setting delivery method: {e}")
            return False

    def search_and_add_ingredient(self, ingredient: Ingredient) -> bool:
        """
        Search for an ingredient and add it to cart.

        Args:
            ingredient: Ingredient to search for and add

        Returns:
            True if successfully added, False otherwise
        """
        try:
            search_query = self._prepare_search_query(ingredient)
            logger.info(f"Searching for: {search_query}")

            # Find and use search box
            search_input = self.page.wait_for_selector(
                'input[type="search"], input[placeholder*="Search"], input[name*="search"]',
                timeout=10000
            )

            # Clear and enter search query
            search_input.fill('')
            search_input.fill(search_query)
            search_input.press('Enter')

            # Wait for search results
            time.sleep(2)

            # Look for "Add to Cart" or "Add" button for first result
            try:
                # This selector may need adjustment based on actual site
                add_buttons = self.page.query_selector_all(
                    'button:has-text("Add to Cart"), button:has-text("Add"), button[aria-label*="Add"]'
                )

                if add_buttons:
                    # Click first available add button
                    add_buttons[0].click()
                    time.sleep(1)

                    # Handle quantity if needed
                    if ingredient.quantity and ingredient.quantity > 1:
                        self._update_quantity(int(ingredient.quantity))

                    self.added_items.append({
                        'ingredient': str(ingredient),
                        'search_query': search_query,
                        'status': 'added'
                    })

                    logger.info(f"Successfully added: {search_query}")
                    return True
                else:
                    logger.warning(f"No add button found for: {search_query}")
                    self.failed_items.append({
                        'ingredient': str(ingredient),
                        'search_query': search_query,
                        'reason': 'No add button found'
                    })
                    return False

            except Exception as e:
                logger.warning(f"Could not add item {search_query}: {e}")
                self.failed_items.append({
                    'ingredient': str(ingredient),
                    'search_query': search_query,
                    'reason': str(e)
                })
                return False

        except Exception as e:
            logger.error(f"Error searching for ingredient: {e}")
            self.failed_items.append({
                'ingredient': str(ingredient),
                'search_query': ingredient.name,
                'reason': str(e)
            })
            return False

    def _prepare_search_query(self, ingredient: Ingredient) -> str:
        """
        Prepare search query from ingredient.

        Args:
            ingredient: Ingredient object

        Returns:
            Search query string
        """
        # Use just the ingredient name, removing common modifiers
        name = ingredient.name

        # Remove common descriptors that might limit results
        descriptors = [
            'fresh', 'organic', 'raw', 'whole', 'large', 'small', 'medium',
            'ripe', 'dried', 'frozen', 'canned', 'chopped', 'sliced',
            'diced', 'minced', 'crushed', 'ground'
        ]

        words = name.split()
        filtered_words = [w for w in words if w.lower() not in descriptors]

        return ' '.join(filtered_words) if filtered_words else name

    def _update_quantity(self, quantity: int):
        """
        Update quantity for the last added item.

        Args:
            quantity: Desired quantity
        """
        try:
            # Look for quantity input in cart/modal
            # This is very site-specific
            quantity_input = self.page.wait_for_selector(
                'input[type="number"], input[aria-label*="quantity"]',
                timeout=3000
            )
            quantity_input.fill(str(quantity))
            time.sleep(1)
        except:
            logger.warning(f"Could not update quantity to {quantity}")

    def add_ingredients_to_cart(self, ingredients: List[Ingredient],
                                delay_between_items: float = 2.0) -> Dict[str, List]:
        """
        Add multiple ingredients to cart.

        Args:
            ingredients: List of ingredients to add
            delay_between_items: Delay in seconds between adding items

        Returns:
            Dictionary with 'added' and 'failed' lists
        """
        logger.info(f"Adding {len(ingredients)} ingredients to cart")

        self.added_items = []
        self.failed_items = []

        for i, ingredient in enumerate(ingredients, 1):
            logger.info(f"Processing ingredient {i}/{len(ingredients)}: {ingredient.name}")

            success = self.search_and_add_ingredient(ingredient)

            if success:
                logger.info(f"✓ Added: {ingredient.name}")
            else:
                logger.warning(f"✗ Failed: {ingredient.name}")

            # Delay between items to avoid rate limiting
            if i < len(ingredients):
                time.sleep(delay_between_items)

        logger.info(f"Finished adding ingredients. Added: {len(self.added_items)}, Failed: {len(self.failed_items)}")

        return {
            'added': self.added_items,
            'failed': self.failed_items
        }

    def get_cart_url(self) -> str:
        """
        Get the shopping cart URL.

        Returns:
            Cart URL
        """
        return f"{self.BASE_URL}/cart"

    def open_cart(self):
        """Navigate to shopping cart."""
        logger.info("Opening shopping cart")
        self.page.goto(self.get_cart_url(), wait_until="networkidle")
        time.sleep(2)
