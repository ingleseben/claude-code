"""
Command-line interface for Notion to ShopRite integration.
"""

import sys
import logging
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich import print as rprint

from .notion_client import NotionRecipeClient
from .ingredient_parser import IngredientParser, Ingredient
from .shoprite_automation import ShopRiteAutomation

logger = logging.getLogger(__name__)
console = Console()


class RecipeShoppingCLI:
    """Command-line interface for recipe-based shopping."""

    def __init__(self, notion_client: NotionRecipeClient,
                 shoprite_email: str, shoprite_password: str,
                 headless: bool = True):
        """
        Initialize CLI.

        Args:
            notion_client: Initialized Notion client
            shoprite_email: ShopRite account email
            shoprite_password: ShopRite account password
            headless: Run browser in headless mode
        """
        self.notion = notion_client
        self.parser = IngredientParser()
        self.shoprite_email = shoprite_email
        self.shoprite_password = shoprite_password
        self.headless = headless

    def run(self):
        """Run the main CLI loop."""
        console.print(Panel.fit(
            "[bold cyan]Notion to ShopRite Recipe Shopping[/bold cyan]\n"
            "Automate your grocery shopping from your recipe book",
            border_style="cyan"
        ))

        while True:
            console.print("\n[bold]Main Menu:[/bold]")
            console.print("1. List all recipes")
            console.print("2. Search recipes")
            console.print("3. Add recipe ingredients to ShopRite cart")
            console.print("4. Add multiple recipes to cart")
            console.print("5. Exit")

            choice = Prompt.ask("\nChoose an option", choices=["1", "2", "3", "4", "5"])

            if choice == "1":
                self.list_all_recipes()
            elif choice == "2":
                self.search_recipes()
            elif choice == "3":
                self.add_recipe_to_cart()
            elif choice == "4":
                self.add_multiple_recipes_to_cart()
            elif choice == "5":
                console.print("\n[bold green]Goodbye![/bold green]")
                break

    def list_all_recipes(self):
        """Display all recipes from Notion."""
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Fetching recipes from Notion...", total=None)

            try:
                recipes = self.notion.get_all_recipes()
                progress.update(task, completed=True)

                if not recipes:
                    console.print("[yellow]No recipes found in your Recipe Book.[/yellow]")
                    return

                # Display recipes in a table
                table = Table(title=f"Recipe Book ({len(recipes)} recipes)", show_header=True)
                table.add_column("#", style="cyan", width=4)
                table.add_column("Recipe Name", style="green")
                table.add_column("ID", style="dim", width=12)

                for i, recipe in enumerate(recipes, 1):
                    # Shorten ID for display
                    short_id = recipe['id'][:8] + "..."
                    table.add_column(str(i), recipe['title'], short_id)

                console.print(table)

            except Exception as e:
                progress.update(task, completed=True)
                console.print(f"[bold red]Error fetching recipes:[/bold red] {e}")
                logger.error(f"Error fetching recipes: {e}")

    def search_recipes(self):
        """Search for recipes by name."""
        query = Prompt.ask("Enter search term")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task(f"Searching for '{query}'...", total=None)

            try:
                recipes = self.notion.search_recipes(query)
                progress.update(task, completed=True)

                if not recipes:
                    console.print(f"[yellow]No recipes found matching '{query}'.[/yellow]")
                    return

                # Display results
                table = Table(title=f"Search Results ({len(recipes)} found)", show_header=True)
                table.add_column("#", style="cyan", width=4)
                table.add_column("Recipe Name", style="green")

                for i, recipe in enumerate(recipes, 1):
                    table.add_row(str(i), recipe['title'])

                console.print(table)

            except Exception as e:
                progress.update(task, completed=True)
                console.print(f"[bold red]Error searching recipes:[/bold red] {e}")
                logger.error(f"Error searching recipes: {e}")

    def add_recipe_to_cart(self):
        """Add a single recipe's ingredients to ShopRite cart."""
        # Get recipe selection
        recipe = self._select_recipe()
        if not recipe:
            return

        # Get and parse ingredients
        ingredients = self._get_recipe_ingredients(recipe)
        if not ingredients:
            return

        # Preview ingredients
        if not self._preview_ingredients(ingredients, recipe['title']):
            console.print("[yellow]Cancelled.[/yellow]")
            return

        # Ask about quantity adjustment
        multiplier = self._ask_quantity_multiplier()
        if multiplier != 1.0:
            ingredients = self.parser.adjust_quantities(ingredients, multiplier)
            console.print(f"[cyan]Adjusted quantities by {multiplier}x[/cyan]")

        # Add to cart
        self._add_to_shoprite_cart(ingredients)

    def add_multiple_recipes_to_cart(self):
        """Add multiple recipes' ingredients to cart."""
        console.print("\n[bold]Select multiple recipes[/bold]")
        console.print("Enter recipe numbers separated by commas (e.g., 1,3,5)")
        console.print("Or 'search' to search first\n")

        # First show all recipes
        try:
            recipes = self.notion.get_all_recipes()

            if not recipes:
                console.print("[yellow]No recipes found.[/yellow]")
                return

            # Display recipes
            table = Table(title="Available Recipes", show_header=True)
            table.add_column("#", style="cyan", width=4)
            table.add_column("Recipe Name", style="green")

            for i, recipe in enumerate(recipes, 1):
                table.add_row(str(i), recipe['title'])

            console.print(table)

            # Get selection
            selection = Prompt.ask("\nEnter recipe numbers")

            if selection.lower() == 'search':
                console.print("[yellow]Search not implemented for multi-select yet.[/yellow]")
                return

            # Parse selection
            try:
                indices = [int(x.strip()) - 1 for x in selection.split(',')]
                selected_recipes = [recipes[i] for i in indices if 0 <= i < len(recipes)]
            except (ValueError, IndexError):
                console.print("[red]Invalid selection.[/red]")
                return

            if not selected_recipes:
                console.print("[yellow]No valid recipes selected.[/yellow]")
                return

            console.print(f"\n[cyan]Selected {len(selected_recipes)} recipes[/cyan]")

            # Collect all ingredients
            all_ingredients = []
            for recipe in selected_recipes:
                console.print(f"[dim]Processing {recipe['title']}...[/dim]")
                ingredients = self._get_recipe_ingredients(recipe, show_progress=False)
                if ingredients:
                    all_ingredients.extend(ingredients)

            if not all_ingredients:
                console.print("[yellow]No ingredients found.[/yellow]")
                return

            # Preview all ingredients
            if not self._preview_ingredients(all_ingredients, "Combined Shopping List"):
                console.print("[yellow]Cancelled.[/yellow]")
                return

            # Add to cart
            self._add_to_shoprite_cart(all_ingredients)

        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")
            logger.error(f"Error in multi-recipe selection: {e}")

    def _select_recipe(self) -> Optional[dict]:
        """
        Let user select a recipe.

        Returns:
            Selected recipe dictionary or None
        """
        choice = Prompt.ask(
            "How would you like to select a recipe?",
            choices=["list", "search", "id"],
            default="list"
        )

        try:
            if choice == "list":
                recipes = self.notion.get_all_recipes()

                if not recipes:
                    console.print("[yellow]No recipes found.[/yellow]")
                    return None

                # Display recipes
                table = Table(title="Available Recipes", show_header=True)
                table.add_column("#", style="cyan", width=4)
                table.add_column("Recipe Name", style="green")

                for i, recipe in enumerate(recipes, 1):
                    table.add_row(str(i), recipe['title'])

                console.print(table)

                # Get selection
                selection = Prompt.ask(
                    "Enter recipe number",
                    default="1"
                )

                try:
                    index = int(selection) - 1
                    if 0 <= index < len(recipes):
                        return recipes[index]
                    else:
                        console.print("[red]Invalid selection.[/red]")
                        return None
                except ValueError:
                    console.print("[red]Invalid number.[/red]")
                    return None

            elif choice == "search":
                query = Prompt.ask("Enter search term")
                recipes = self.notion.search_recipes(query)

                if not recipes:
                    console.print(f"[yellow]No recipes found matching '{query}'.[/yellow]")
                    return None

                if len(recipes) == 1:
                    return recipes[0]

                # Display and let user choose
                table = Table(title=f"Search Results", show_header=True)
                table.add_column("#", style="cyan", width=4)
                table.add_column("Recipe Name", style="green")

                for i, recipe in enumerate(recipes, 1):
                    table.add_row(str(i), recipe['title'])

                console.print(table)

                selection = Prompt.ask("Enter recipe number", default="1")
                try:
                    index = int(selection) - 1
                    if 0 <= index < len(recipes):
                        return recipes[index]
                except ValueError:
                    pass

                console.print("[red]Invalid selection.[/red]")
                return None

            elif choice == "id":
                recipe_id = Prompt.ask("Enter recipe ID")
                return self.notion.get_recipe_by_id(recipe_id)

        except Exception as e:
            console.print(f"[bold red]Error selecting recipe:[/bold red] {e}")
            logger.error(f"Error selecting recipe: {e}")
            return None

    def _get_recipe_ingredients(self, recipe: dict, show_progress: bool = True) -> List[Ingredient]:
        """
        Get and parse ingredients from a recipe.

        Args:
            recipe: Recipe dictionary
            show_progress: Show progress spinner

        Returns:
            List of parsed ingredients
        """
        try:
            if show_progress:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console
                ) as progress:
                    task = progress.add_task(f"Fetching recipe content...", total=None)

                    content = self.notion.get_recipe_content(recipe['id'])
                    progress.update(task, description="Parsing ingredients...")

                    ingredients = self.parser.parse_recipe_content(content)
                    progress.update(task, completed=True)
            else:
                content = self.notion.get_recipe_content(recipe['id'])
                ingredients = self.parser.parse_recipe_content(content)

            return ingredients

        except Exception as e:
            console.print(f"[bold red]Error getting ingredients:[/bold red] {e}")
            logger.error(f"Error getting ingredients: {e}")
            return []

    def _preview_ingredients(self, ingredients: List[Ingredient], title: str) -> bool:
        """
        Preview ingredients and confirm.

        Args:
            ingredients: List of ingredients
            title: Title for the preview

        Returns:
            True if user confirms, False otherwise
        """
        console.print(f"\n[bold cyan]{title}[/bold cyan]")
        console.print(f"[dim]Found {len(ingredients)} ingredients[/dim]\n")

        table = Table(show_header=True)
        table.add_column("#", style="cyan", width=4)
        table.add_column("Quantity", style="yellow")
        table.add_column("Unit", style="yellow")
        table.add_column("Ingredient", style="green")

        for i, ing in enumerate(ingredients, 1):
            qty = str(ing.quantity) if ing.quantity else "-"
            unit = ing.unit if ing.unit else "-"
            table.add_row(str(i), qty, unit, ing.name)

        console.print(table)

        return Confirm.ask("\n[bold]Add these ingredients to ShopRite cart?[/bold]", default=True)

    def _ask_quantity_multiplier(self) -> float:
        """
        Ask user if they want to adjust quantities.

        Returns:
            Quantity multiplier
        """
        adjust = Confirm.ask("\nAdjust quantities? (e.g., double the recipe)", default=False)

        if not adjust:
            return 1.0

        multiplier_str = Prompt.ask("Enter multiplier (e.g., 2 for double, 0.5 for half)", default="1")

        try:
            multiplier = float(multiplier_str)
            if multiplier <= 0:
                console.print("[yellow]Invalid multiplier, using 1.0[/yellow]")
                return 1.0
            return multiplier
        except ValueError:
            console.print("[yellow]Invalid number, using 1.0[/yellow]")
            return 1.0

    def _add_to_shoprite_cart(self, ingredients: List[Ingredient]):
        """
        Add ingredients to ShopRite cart using automation.

        Args:
            ingredients: List of ingredients to add
        """
        console.print("\n[bold cyan]Starting ShopRite automation...[/bold cyan]")

        try:
            with ShopRiteAutomation(
                self.shoprite_email,
                self.shoprite_password,
                headless=self.headless
            ) as shoprite:

                # Login
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console
                ) as progress:
                    task = progress.add_task("Logging in to ShopRite...", total=None)

                    if not shoprite.login():
                        progress.update(task, completed=True)
                        console.print("[bold red]Failed to log in to ShopRite.[/bold red]")
                        console.print("[yellow]Please check your credentials in .env file.[/yellow]")
                        return

                    progress.update(task, description="Setting delivery method...")
                    shoprite.set_delivery_method()
                    progress.update(task, completed=True)

                console.print("[green]✓ Logged in successfully[/green]")

                # Add ingredients
                console.print(f"\n[bold]Adding {len(ingredients)} ingredients to cart...[/bold]\n")

                with Progress(console=console) as progress:
                    task = progress.add_task("[cyan]Adding items...", total=len(ingredients))

                    for i, ingredient in enumerate(ingredients):
                        progress.update(task, description=f"[cyan]Adding: {ingredient.name}")
                        shoprite.search_and_add_ingredient(ingredient)
                        progress.update(task, advance=1)

                # Show results
                results = {
                    'added': shoprite.added_items,
                    'failed': shoprite.failed_items
                }

                self._show_results(results)

                # Open cart
                if Confirm.ask("\n[bold]Open cart in browser?[/bold]", default=True):
                    shoprite.open_cart()
                    console.print("[cyan]Cart opened. Press Enter when done...[/cyan]")
                    input()

        except Exception as e:
            console.print(f"\n[bold red]Error during automation:[/bold red] {e}")
            logger.error(f"Error during ShopRite automation: {e}")

    def _show_results(self, results: dict):
        """
        Display results of adding items to cart.

        Args:
            results: Dictionary with 'added' and 'failed' lists
        """
        console.print("\n[bold]Results:[/bold]")

        # Successfully added
        if results['added']:
            console.print(f"\n[bold green]✓ Successfully added ({len(results['added'])}):[/bold green]")
            for item in results['added']:
                console.print(f"  • {item['ingredient']}")

        # Failed items
        if results['failed']:
            console.print(f"\n[bold red]✗ Could not add ({len(results['failed'])}):[/bold red]")
            console.print("[yellow]These items need to be added manually:[/yellow]")

            table = Table(show_header=True)
            table.add_column("Ingredient", style="yellow")
            table.add_column("Reason", style="dim")

            for item in results['failed']:
                table.add_row(item['ingredient'], item.get('reason', 'Unknown'))

            console.print(table)

        # Summary
        total = len(results['added']) + len(results['failed'])
        success_rate = (len(results['added']) / total * 100) if total > 0 else 0

        console.print(f"\n[bold]Summary:[/bold] {len(results['added'])}/{total} items added ({success_rate:.1f}% success rate)")
