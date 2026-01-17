"""
Ingredient parser for extracting and normalizing ingredients from recipe text.
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Ingredient:
    """Represents a parsed ingredient."""
    raw_text: str
    name: str
    quantity: Optional[float] = None
    unit: Optional[str] = None

    def __str__(self):
        if self.quantity and self.unit:
            return f"{self.quantity} {self.unit} {self.name}"
        elif self.quantity:
            return f"{self.quantity} {self.name}"
        else:
            return self.name


class IngredientParser:
    """Parser for extracting ingredients from recipe text."""

    # Common units of measurement
    UNITS = [
        # Volume
        'cup', 'cups', 'c',
        'tablespoon', 'tablespoons', 'tbsp', 'tbs', 'T',
        'teaspoon', 'teaspoons', 'tsp', 't',
        'fluid ounce', 'fluid ounces', 'fl oz', 'fl. oz.',
        'pint', 'pints', 'pt',
        'quart', 'quarts', 'qt',
        'gallon', 'gallons', 'gal',
        'milliliter', 'milliliters', 'ml', 'mL',
        'liter', 'liters', 'l', 'L',
        # Weight
        'pound', 'pounds', 'lb', 'lbs',
        'ounce', 'ounces', 'oz',
        'gram', 'grams', 'g',
        'kilogram', 'kilograms', 'kg',
        # Other
        'package', 'packages', 'pkg',
        'can', 'cans',
        'jar', 'jars',
        'bottle', 'bottles',
        'box', 'boxes',
        'bag', 'bags',
        'bunch', 'bunches',
        'clove', 'cloves',
        'slice', 'slices',
        'piece', 'pieces',
        'whole', 'head', 'heads',
        'pinch', 'dash',
    ]

    # Fraction mappings
    FRACTIONS = {
        '¼': 0.25, '1/4': 0.25,
        '½': 0.5, '1/2': 0.5,
        '¾': 0.75, '3/4': 0.75,
        '⅓': 0.33, '1/3': 0.33,
        '⅔': 0.67, '2/3': 0.67,
        '⅛': 0.125, '1/8': 0.125,
        '⅜': 0.375, '3/8': 0.375,
        '⅝': 0.625, '5/8': 0.625,
        '⅞': 0.875, '7/8': 0.875,
    }

    # Common ingredient section headers
    SECTION_HEADERS = [
        'ingredients',
        'ingredient list',
        'you will need',
        'what you need',
        'shopping list',
        'groceries',
    ]

    # Patterns to skip (not ingredients)
    SKIP_PATTERNS = [
        r'^ingredients?:?\s*$',
        r'^instructions?:?\s*$',
        r'^directions?:?\s*$',
        r'^method:?\s*$',
        r'^steps?:?\s*$',
        r'^preparation:?\s*$',
        r'^notes?:?\s*$',
        r'^tips?:?\s*$',
    ]

    def __init__(self):
        """Initialize the ingredient parser."""
        self.unit_pattern = '|'.join(re.escape(unit) for unit in self.UNITS)

    def parse_recipe_content(self, content: str) -> List[Ingredient]:
        """
        Parse recipe content and extract ingredients.

        Args:
            content: Full recipe page content

        Returns:
            List of parsed Ingredient objects
        """
        logger.info("Parsing recipe content for ingredients")

        # Split content into lines
        lines = content.split('\n')

        # Try to find ingredient section
        ingredient_lines = self._extract_ingredient_section(lines)

        if not ingredient_lines:
            # If no clear section found, try parsing all lines
            logger.warning("No clear ingredient section found, parsing all lines")
            ingredient_lines = lines

        # Parse each line as a potential ingredient
        ingredients = []
        for line in ingredient_lines:
            line = line.strip()

            # Skip empty lines and section headers
            if not line or self._should_skip_line(line):
                continue

            # Clean up bullet points, numbers, etc.
            cleaned_line = self._clean_line(line)

            if cleaned_line:
                ingredient = self._parse_ingredient_line(cleaned_line)
                if ingredient:
                    ingredients.append(ingredient)

        logger.info(f"Parsed {len(ingredients)} ingredients")
        return ingredients

    def _extract_ingredient_section(self, lines: List[str]) -> List[str]:
        """
        Try to identify and extract just the ingredients section.

        Args:
            lines: All lines from the recipe

        Returns:
            Lines that appear to be in the ingredients section
        """
        ingredient_section = []
        in_ingredient_section = False
        found_ingredient_header = False

        for i, line in enumerate(lines):
            line_lower = line.strip().lower()

            # Check if this is an ingredient section header
            if any(header in line_lower for header in self.SECTION_HEADERS):
                in_ingredient_section = True
                found_ingredient_header = True
                continue

            # Check if we've hit a different section (like instructions)
            if in_ingredient_section and re.match(r'^(instructions?|directions?|method|steps?|preparation):', line_lower):
                break

            # If we're in the ingredient section, collect the line
            if in_ingredient_section:
                ingredient_section.append(line)

                # If we see several empty lines, we might have left the section
                if not line.strip():
                    # Check if next few lines are also empty
                    next_lines = lines[i+1:i+3]
                    if all(not l.strip() for l in next_lines):
                        break

        # If we found a header and have content, return it
        if found_ingredient_header and ingredient_section:
            return ingredient_section

        # Otherwise, try heuristic: look for lines that start with numbers or bullets
        if not ingredient_section:
            for line in lines:
                if re.match(r'^\s*[-•*\d]', line):
                    ingredient_section.append(line)

        return ingredient_section

    def _should_skip_line(self, line: str) -> bool:
        """Check if a line should be skipped."""
        line_lower = line.lower()

        for pattern in self.SKIP_PATTERNS:
            if re.match(pattern, line_lower):
                return True

        return False

    def _clean_line(self, line: str) -> str:
        """
        Clean up a line by removing bullets, numbers, etc.

        Args:
            line: Raw line text

        Returns:
            Cleaned line text
        """
        # Remove leading bullets, numbers, dashes
        cleaned = re.sub(r'^\s*[-•*○●▪▫]\s*', '', line)
        cleaned = re.sub(r'^\s*\d+\.\s*', '', cleaned)
        cleaned = re.sub(r'^\s*\d+\)\s*', '', cleaned)

        return cleaned.strip()

    def _parse_ingredient_line(self, line: str) -> Optional[Ingredient]:
        """
        Parse a single ingredient line.

        Args:
            line: Cleaned ingredient line

        Returns:
            Ingredient object or None if parsing fails
        """
        try:
            # Try to match pattern: [quantity] [fraction] [unit] ingredient
            # Examples:
            # - "2 cups flour"
            # - "1 1/2 tablespoons olive oil"
            # - "3 large tomatoes"
            # - "salt to taste"

            quantity = None
            unit = None
            name = line

            # Pattern for number + optional fraction + optional unit
            pattern = r'^(\d+(?:\.\d+)?)\s*([^\s]+)?\s+(?:(' + self.unit_pattern + r')(?:s)?\s+)?(.+)$'
            match = re.match(pattern, line, re.IGNORECASE)

            if match:
                qty_str = match.group(1)
                fraction_str = match.group(2)
                unit_str = match.group(3)
                name_str = match.group(4)

                # Parse quantity
                quantity = float(qty_str)

                # Check if second group is a fraction
                if fraction_str and fraction_str in self.FRACTIONS:
                    quantity += self.FRACTIONS[fraction_str]
                    unit = unit_str
                    name = name_str
                elif fraction_str and unit_str:
                    # Second group might be the unit
                    if any(fraction_str.lower() == u.lower() for u in self.UNITS):
                        unit = fraction_str
                        name = f"{unit_str} {name_str}".strip()
                    else:
                        # It's part of the name
                        name = f"{fraction_str} {unit_str} {name_str}".strip()
                elif fraction_str:
                    # Part of the name
                    if unit_str:
                        name = f"{fraction_str} {unit_str} {name_str}".strip()
                    else:
                        name = f"{fraction_str} {name_str}".strip() if name_str else fraction_str
                else:
                    unit = unit_str
                    name = name_str

            else:
                # Try simpler pattern: just fraction + unit + name
                fraction_pattern = r'^([¼½¾⅓⅔⅛⅜⅝⅞]|[\d/]+)\s+(?:(' + self.unit_pattern + r')(?:s)?\s+)?(.+)$'
                match = re.match(fraction_pattern, line, re.IGNORECASE)

                if match:
                    fraction_str = match.group(1)
                    unit_str = match.group(2)
                    name_str = match.group(3)

                    if fraction_str in self.FRACTIONS:
                        quantity = self.FRACTIONS[fraction_str]
                    elif '/' in fraction_str:
                        parts = fraction_str.split('/')
                        if len(parts) == 2:
                            try:
                                quantity = float(parts[0]) / float(parts[1])
                            except:
                                quantity = None

                    unit = unit_str
                    name = name_str

            # Clean up the name
            if name:
                name = name.strip()
                # Remove common trailing notes in parentheses
                name = re.sub(r'\s*\([^)]*\)\s*$', '', name)

            return Ingredient(
                raw_text=line,
                name=name,
                quantity=quantity,
                unit=unit
            )

        except Exception as e:
            logger.warning(f"Error parsing ingredient line '{line}': {e}")
            # Return as-is if parsing fails
            return Ingredient(raw_text=line, name=line)

    def adjust_quantities(self, ingredients: List[Ingredient], multiplier: float) -> List[Ingredient]:
        """
        Adjust ingredient quantities by a multiplier.

        Args:
            ingredients: List of ingredients
            multiplier: Quantity multiplier (e.g., 2.0 for double)

        Returns:
            New list with adjusted quantities
        """
        adjusted = []

        for ing in ingredients:
            new_quantity = ing.quantity * multiplier if ing.quantity else None

            adjusted.append(Ingredient(
                raw_text=ing.raw_text,
                name=ing.name,
                quantity=new_quantity,
                unit=ing.unit
            ))

        logger.info(f"Adjusted quantities by {multiplier}x")
        return adjusted
