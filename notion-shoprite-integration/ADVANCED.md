# Advanced Usage & Tips

## Recipe Formatting Best Practices

### Optimal Ingredient Format

For best parsing results, format ingredients like this:

```
Ingredients:

• [quantity] [unit] [ingredient name]
```

### Examples

**Good formatting:**
```
Ingredients:
• 2 cups all-purpose flour
• 1 tablespoon olive oil
• 3 large eggs
• 1/2 teaspoon salt
• 1 lb ground beef
```

**Also works:**
```
1. 2 cups flour
2. 1 tbsp olive oil
3. 3 eggs (large)
4. ½ tsp salt
5. 1 pound ground beef
```

**Plain text:**
```
2 cups flour
1 tablespoon olive oil
3 large eggs
1/2 teaspoon salt
1 lb ground beef
```

### Tips for Complex Ingredients

**Multiple components:**
```
• 1 can (14 oz) diced tomatoes
• 2 packages (8 oz each) cream cheese
```

**With preparation notes:**
```
• 3 cloves garlic, minced
• 1 onion, diced
• 2 cups spinach, chopped
```
*Note: The parser will remove the preparation notes (after commas)*

**Variable amounts:**
```
• Salt and pepper to taste
• Fresh basil leaves
• Olive oil for drizzling
```
*These will be parsed without quantities*

## Ingredient Sections

### Section Headers

The parser recognizes these section headers:
- "Ingredients"
- "Ingredient List"
- "You Will Need"
- "What You Need"
- "Shopping List"
- "Groceries"

### Multiple Sections

If your recipe has multiple sections:

```
For the Dough:
• 2 cups flour
• 1 tsp yeast
• 1 cup water

For the Filling:
• 2 cups cheese
• 1 cup spinach
```

The parser will extract ingredients from both sections.

## Customization

### Adjusting Quantities

When adding a recipe, you can multiply quantities:

```
Adjust quantities? [y/n]: y
Enter multiplier (e.g., 2 for double, 0.5 for half): 2
```

Common multipliers:
- `2` - Double the recipe
- `0.5` - Half the recipe
- `1.5` - Make 50% more
- `0.25` - Quarter the recipe (for testing)

### Batch Processing

Add multiple recipes for meal planning:

```
Enter recipe numbers: 1,3,5,7
```

This combines all ingredients into one shopping list.

## Troubleshooting Parsing Issues

### Ingredients Not Detected

If ingredients aren't being found:

1. **Add a section header:**
   ```
   Ingredients:
   • 2 cups flour
   ```

2. **Use bullets or numbers:**
   ```
   1. 2 cups flour
   2. 1 cup sugar
   ```

3. **Check for typos** in section headers

### Incorrect Quantities

If quantities are parsed incorrectly:

1. **Use standard formats:**
   - ✓ `1/2 cup` or `½ cup`
   - ✗ `half a cup`

2. **Use recognized units:**
   - ✓ `2 tablespoons` or `2 tbsp`
   - ✗ `2 big spoons`

3. **Keep numbers together:**
   - ✓ `1 1/2 cups` or `1.5 cups`
   - ✗ `one and a half cups`

### Test Your Recipes

Use the test script to see how your recipes are parsed:

```bash
python test_parsing.py
```

Or create a custom test:

```python
from notion_shoprite.ingredient_parser import IngredientParser

parser = IngredientParser()

# Your recipe text
recipe_text = """
Your recipe content here
"""

ingredients = parser.parse_recipe_content(recipe_text)

for ing in ingredients:
    print(f"{ing.quantity} {ing.unit} {ing.name}")
```

## ShopRite Automation Tips

### Improving Match Rate

**Generic vs. Specific:**
- The automation simplifies ingredient names
- "Roma tomatoes" → searches for "tomatoes"
- "Fresh basil leaves" → searches for "basil"

**Manual Review:**
- Always review the failed items list
- Some specialty items may not be available online
- Consider substitutions for unavailable items

### Browser Visibility

**See what's happening:**
```env
HEADLESS_MODE=false
```

This opens a visible browser window so you can:
- Watch the automation in action
- Debug login issues
- See search results
- Verify items being added

### Delay Between Items

The automation includes a 2-second delay between items to avoid rate limiting. This is configured in `shoprite_automation.py`:

```python
delay_between_items: float = 2.0
```

You can adjust this if needed.

### Store Selection

On first use, you may need to manually:
1. Select your preferred store
2. Choose delivery/pickup
3. Set your address

The automation will remember these settings in cookies.

## Logging & Debugging

### Log Levels

Set in `.env`:

```env
# See everything (verbose)
LOG_LEVEL=DEBUG

# Normal operation (recommended)
LOG_LEVEL=INFO

# Warnings and errors only
LOG_LEVEL=WARNING

# Errors only
LOG_LEVEL=ERROR
```

### Log File Location

```
logs/notion_shoprite.log
```

### What's Logged

- Notion API requests and responses
- Recipe content fetching
- Ingredient parsing results
- ShopRite login attempts
- Search queries and results
- Items added/failed
- Errors and exceptions

### Reading Logs

```bash
# View recent logs
tail -f logs/notion_shoprite.log

# Search for errors
grep ERROR logs/notion_shoprite.log

# Search for specific recipe
grep "Recipe Name" logs/notion_shoprite.log
```

## Performance Tips

### Speed Up Recipe Selection

Use recipe IDs for quick access:

```python
# In Notion, get the page ID from URL
# Then use it directly:
recipe_id = "abc123def456..."
```

### Reduce API Calls

The app caches recipe lists during a session. To refresh:
- Restart the application
- Or use search to query fresh results

### Parallel Processing

Currently, ingredients are added sequentially. For faster processing, the code could be modified to add multiple items in parallel.

## Security Best Practices

### Credential Management

1. **Never share your `.env` file**
2. **Use strong passwords**
3. **Enable 2FA** on your accounts when possible
4. **Rotate credentials** periodically

### Notion Integration Security

1. **Limit scope**: Only give integration access to Recipe Book
2. **Read-only**: The integration only needs read permission
3. **Review access**: Periodically check connected integrations

### ShopRite Account

1. **Dedicated password**: Use unique password for ShopRite
2. **Monitor orders**: Check for unexpected items in cart
3. **Secure the .env**: Set file permissions: `chmod 600 .env`

## Extending the Code

### Add New Grocery Stores

To add support for another store:

1. Create a new file: `src/notion_shoprite/store_automation.py`
2. Implement the same interface as `ShopRiteAutomation`
3. Update CLI to allow store selection

### Custom Ingredient Parsers

To handle special recipe formats:

```python
from notion_shoprite.ingredient_parser import IngredientParser

class MyCustomParser(IngredientParser):
    def parse_recipe_content(self, content: str):
        # Your custom parsing logic
        pass
```

### API Integration

Instead of web automation, you could:
1. Use store APIs if available
2. Integrate with grocery delivery services
3. Generate shopping list exports

### Add Features

Some ideas:
- Price tracking
- Nutrition calculation
- Recipe rating/favorites
- Meal planning calendar
- Shopping list sharing

## Common Issues & Solutions

### Issue: "Could not find database"

**Solution:**
1. Verify `NOTION_DATABASE_ID` in `.env`
2. Check integration is connected to database
3. Ensure database is in the same workspace

### Issue: "Login failed"

**Solution:**
1. Verify credentials in `.env`
2. Try logging in manually at shoprite.com
3. Check for special characters in password
4. Disable 2FA or handle it manually

### Issue: "No ingredients found"

**Solution:**
1. Check recipe has "Ingredients:" header
2. Use bullets or numbers for ingredients
3. Run `test_parsing.py` to verify parsing
4. Check logs for parsing details

### Issue: "Items not found on ShopRite"

**Solution:**
1. Verify items are available online
2. Try simpler search terms
3. Check store selection
4. Manual add specialty items

### Issue: "Browser crashes"

**Solution:**
1. Update Playwright: `playwright install chromium`
2. Reduce headless mode: `HEADLESS_MODE=false`
3. Check system resources
4. Close other browser instances

## Performance Metrics

Typical performance:
- **Recipe fetching**: 1-2 seconds per recipe
- **Ingredient parsing**: < 1 second
- **ShopRite login**: 5-10 seconds
- **Adding items**: 3-5 seconds per item

For a typical recipe with 10 ingredients:
- **Total time**: ~1-2 minutes

## Best Practices Checklist

- [ ] Use clear section headers ("Ingredients:")
- [ ] Format ingredients consistently
- [ ] Use standard units of measurement
- [ ] Review parsed ingredients before adding
- [ ] Check failed items list after automation
- [ ] Keep credentials secure in `.env`
- [ ] Monitor logs for issues
- [ ] Test new recipes with `test_parsing.py`
- [ ] Verify ShopRite cart before checkout
- [ ] Keep dependencies updated

## Resources

- [Notion API Documentation](https://developers.notion.com/)
- [Playwright Documentation](https://playwright.dev/python/)
- [Rich Documentation](https://rich.readthedocs.io/)

## Getting Help

1. Check `README.md` for basic setup
2. Review `QUICKSTART.md` for quick setup
3. Check logs: `logs/notion_shoprite.log`
4. Enable DEBUG logging
5. Test with `test_parsing.py`
6. Review this advanced guide

Happy cooking and shopping! 👨‍🍳🛒
