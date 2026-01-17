#!/usr/bin/env python3
"""
Test script to verify ingredient parsing without needing API credentials.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from notion_shoprite.ingredient_parser import IngredientParser


def test_ingredient_parsing():
    """Test ingredient parsing with sample recipes."""

    parser = IngredientParser()

    # Sample recipe content
    sample_recipe = """
    Spaghetti Carbonara

    Ingredients:
    • 1 lb spaghetti
    • 4 large eggs
    • 1 cup grated parmesan cheese
    • 8 oz pancetta, diced
    • 4 cloves garlic, minced
    • 1/2 teaspoon black pepper
    • Salt to taste
    • 2 tablespoons olive oil

    Instructions:
    1. Bring a large pot of salted water to boil
    2. Cook pasta according to package directions
    3. Meanwhile, cook pancetta in olive oil
    """

    print("=" * 60)
    print("Testing Ingredient Parser")
    print("=" * 60)
    print("\nSample Recipe Content:")
    print("-" * 60)
    print(sample_recipe)
    print("-" * 60)

    # Parse ingredients
    ingredients = parser.parse_recipe_content(sample_recipe)

    print(f"\n✓ Found {len(ingredients)} ingredients:\n")

    # Display parsed ingredients
    print(f"{'#':<4} {'Qty':<8} {'Unit':<12} {'Name':<30}")
    print("-" * 60)

    for i, ing in enumerate(ingredients, 1):
        qty = f"{ing.quantity}" if ing.quantity else "-"
        unit = ing.unit if ing.unit else "-"
        print(f"{i:<4} {qty:<8} {unit:<12} {ing.name:<30}")

    # Test quantity adjustment
    print("\n" + "=" * 60)
    print("Testing Quantity Adjustment (2x)")
    print("=" * 60)

    doubled = parser.adjust_quantities(ingredients, 2.0)

    print(f"\n{'Original':<30} {'Doubled':<30}")
    print("-" * 60)

    for orig, doubled_ing in zip(ingredients, doubled):
        orig_str = str(orig)
        doubled_str = str(doubled_ing)
        print(f"{orig_str:<30} {doubled_str:<30}")

    # Test different formats
    print("\n" + "=" * 60)
    print("Testing Various Ingredient Formats")
    print("=" * 60)

    test_cases = [
        "2 cups flour",
        "1 1/2 tablespoons olive oil",
        "3 large tomatoes",
        "Salt and pepper to taste",
        "1/4 cup sugar",
        "½ teaspoon vanilla extract",
        "2 lbs ground beef",
        "1 can (14 oz) diced tomatoes",
        "Fresh basil leaves",
    ]

    print("\nInput → Parsed Result")
    print("-" * 60)

    for test in test_cases:
        ing = parser._parse_ingredient_line(test)
        if ing:
            result = f"Qty: {ing.quantity}, Unit: {ing.unit}, Name: {ing.name}"
            print(f"{test:<35} → {result}")

    print("\n" + "=" * 60)
    print("✓ Parsing test complete!")
    print("=" * 60)


if __name__ == '__main__':
    test_ingredient_parsing()
