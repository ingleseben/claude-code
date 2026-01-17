# Notion to ShopRite Recipe Shopping Integration

Automate your grocery shopping by extracting ingredients from your Notion recipe database and adding them directly to your ShopRite cart.

## Features

- 🔗 **Notion Integration**: Connect to your Notion Recipe Book database
- 📝 **Intelligent Parsing**: Extract ingredients from recipe page bodies with support for various formatting
- 🛒 **ShopRite Automation**: Automatically search and add items to your ShopRite cart
- 📊 **Rich CLI**: Interactive command-line interface with recipe selection and preview
- 📏 **Quantity Adjustment**: Scale recipes up or down (e.g., double or halve)
- 📦 **Batch Processing**: Add multiple recipes at once for meal planning
- 📋 **Summary Reports**: Track what was added successfully and what needs manual attention
- 🪵 **Comprehensive Logging**: Detailed logs for debugging and tracking

## Prerequisites

- Python 3.8 or higher
- A Notion account with a Recipe Book database
- A ShopRite account (shoprite.com)
- Notion API integration token
- Recipe Book database ID

## Installation

### 1. Clone or Download

```bash
cd notion-shoprite-integration
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers

Playwright requires browser binaries to be installed:

```bash
playwright install chromium
```

## Configuration

### 1. Set Up Notion Integration

#### Create a Notion Integration:

1. Go to [https://www.notion.so/my-integrations](https://www.notion.so/my-integrations)
2. Click **"+ New integration"**
3. Give it a name (e.g., "ShopRite Recipe Shopping")
4. Select the workspace containing your Recipe Book
5. Click **"Submit"**
6. Copy the **"Internal Integration Token"** (starts with `secret_`)

#### Connect Integration to Your Database:

1. Open your Recipe Book database in Notion
2. Click the **"••• "** menu in the top-right corner
3. Scroll down and click **"+ Add connections"**
4. Select your integration

#### Get Your Database ID:

1. Open your Recipe Book database in Notion
2. Look at the URL in your browser. It will look like:
   ```
   https://www.notion.so/your-workspace/DATABASE_ID?v=...
   ```
3. Copy the `DATABASE_ID` part (32 characters, mix of letters and numbers)
   - Example: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`

### 2. Create .env File

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# Notion API Configuration
NOTION_API_TOKEN=secret_your_notion_token_here
NOTION_DATABASE_ID=your_32_character_database_id

# ShopRite Account Credentials
SHOPRITE_EMAIL=your_email@example.com
SHOPRITE_PASSWORD=your_password_here

# Optional Configuration
LOG_LEVEL=INFO
HEADLESS_MODE=true
```

**Important**: Never commit the `.env` file to version control! It's already in `.gitignore`.

### 3. Notion Recipe Structure

Your Notion Recipe Book database should have:

- **Database Type**: Any database (Table, Board, List, etc.)
- **Recipe Pages**: Each recipe is a separate page in the database
- **Title Property**: A title property (usually "Name" or "Title")
- **Ingredients in Body**: Ingredients should be in the page body/content, not in database properties

#### Supported Ingredient Formats:

The parser can handle various formats:

**Bulleted Lists:**
```
• 2 cups flour
• 1/2 cup sugar
• 3 large eggs
```

**Numbered Lists:**
```
1. 1 lb ground beef
2. 2 tablespoons olive oil
3. 1 can (14 oz) tomatoes
```

**Plain Text:**
```
2 cups flour
1/2 cup sugar
3 large eggs
```

The parser supports:
- Fractions: 1/2, 1/4, 3/4, ½, ¼, ¾, etc.
- Units: cups, tablespoons, teaspoons, ounces, pounds, grams, etc.
- Quantities: Whole numbers, decimals, mixed numbers (2 1/2)

## Usage

### Run the Application

```bash
python main.py
```

### Main Menu Options

When you run the application, you'll see:

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Notion to ShopRite Recipe Shopping              ┃
┃ Automate your grocery shopping from your        ┃
┃ recipe book                                      ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Main Menu:
1. List all recipes
2. Search recipes
3. Add recipe ingredients to ShopRite cart
4. Add multiple recipes to cart
5. Exit
```

#### Option 1: List All Recipes

Displays all recipes from your Notion Recipe Book in a table.

#### Option 2: Search Recipes

Search for recipes by name (case-insensitive partial matching).

#### Option 3: Add Single Recipe to Cart

1. Select a recipe (by list, search, or ID)
2. Preview the parsed ingredients
3. Optionally adjust quantities (e.g., double the recipe)
4. Confirm to add to ShopRite cart
5. Watch as items are automatically added
6. Review the summary of added/failed items

#### Option 4: Add Multiple Recipes to Cart

1. View all recipes with numbers
2. Enter comma-separated recipe numbers (e.g., `1,3,5`)
3. Preview combined ingredient list
4. Confirm to add all ingredients to cart

### Example Workflow

```bash
$ python main.py

Choose an option: 3

How would you like to select a recipe? [list/search/id]: search
Enter search term: pasta

Search Results (2 found)
┌───┬────────────────────────────┐
│ # │ Recipe Name                │
├───┼────────────────────────────┤
│ 1 │ Spaghetti Carbonara        │
│ 2 │ Pasta Primavera            │
└───┴────────────────────────────┘

Enter recipe number [1]: 1

Spaghetti Carbonara
Found 8 ingredients

┌───┬──────────┬─────────┬────────────────────┐
│ # │ Quantity │ Unit    │ Ingredient         │
├───┼──────────┼─────────┼────────────────────┤
│ 1 │ 1        │ lb      │ spaghetti          │
│ 2 │ 4        │ -       │ large eggs         │
│ 3 │ 1        │ cup     │ parmesan cheese    │
│ 4 │ 8        │ oz      │ pancetta           │
│ 5 │ 4        │ cloves  │ garlic             │
│ 6 │ -        │ -       │ black pepper       │
│ 7 │ -        │ -       │ salt               │
│ 8 │ 2        │ tbsp    │ olive oil          │
└───┴──────────┴─────────┴────────────────────┘

Add these ingredients to ShopRite cart? [y/n]: y

Adjust quantities? (e.g., double the recipe) [y/n]: n

Starting ShopRite automation...
✓ Logged in successfully

Adding 8 ingredients to cart...

Adding items... ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 100% 8/8

Results:
✓ Successfully added (7):
  • 1.0 lb spaghetti
  • 4.0 large eggs
  • 1.0 cup parmesan cheese
  ...

✗ Could not add (1):
┌────────────────┬─────────────────────────┐
│ Ingredient     │ Reason                  │
├────────────────┼─────────────────────────┤
│ pancetta       │ No add button found     │
└────────────────┴─────────────────────────┘

Summary: 7/8 items added (87.5% success rate)

Open cart in browser? [y/n]: y
Cart opened. Press Enter when done...
```

## Features in Detail

### Ingredient Parsing

The intelligent ingredient parser can:

- **Identify Sections**: Automatically finds the ingredients section in your recipe
- **Handle Various Formats**: Supports bullets, numbers, plain text
- **Extract Quantities**: Parses whole numbers, decimals, fractions
- **Recognize Units**: Knows common cooking measurements
- **Clean Text**: Removes parenthetical notes like "(fresh)" or "(optional)"

### ShopRite Automation

The automation handles:

- **Secure Login**: Uses credentials from `.env` file
- **Smart Search**: Simplifies ingredient names for better matching
- **Item Selection**: Automatically selects first matching result
- **Quantity Setting**: Attempts to set quantities when specified
- **Error Recovery**: Logs failed items for manual review

### Logging

Logs are saved to `logs/notion_shoprite.log` and include:

- Notion API calls and responses
- Ingredient parsing details
- ShopRite automation steps
- Errors and warnings

Set log level in `.env`:
```env
LOG_LEVEL=DEBUG  # For detailed debugging
LOG_LEVEL=INFO   # For normal operation (default)
LOG_LEVEL=WARNING  # For warnings and errors only
```

## Troubleshooting

### Notion API Errors

**Error: "Could not find database"**
- Verify your `NOTION_DATABASE_ID` is correct
- Ensure you've connected your integration to the database
- Check that the integration has read access

**Error: "Unauthorized"**
- Verify your `NOTION_API_TOKEN` is correct
- Make sure the token starts with `secret_`
- Check that the integration is still active

### ShopRite Automation Issues

**Login Fails**
- Verify your email and password in `.env`
- Try logging in manually at shoprite.com to ensure credentials work
- ShopRite may have updated their site; selectors may need adjustment

**Items Not Found**
- Some ingredients may not be available online
- Try manually searching on shoprite.com to verify availability
- The search query simplification may need adjustment

**Browser Doesn't Open**
- If `HEADLESS_MODE=true`, the browser runs invisibly
- Set `HEADLESS_MODE=false` in `.env` to see the browser
- Useful for debugging automation issues

### Parsing Issues

**Ingredients Not Found**
- Check that your recipe has an "Ingredients" section header
- Or use bullets/numbers for ingredient lists
- The parser looks for these patterns to identify ingredients

**Incorrect Quantities**
- Verify the format matches supported patterns
- Use standard units (cups, tablespoons, etc.)
- Mixed fractions should be like "1 1/2" or "1½"

## Development

### Project Structure

```
notion-shoprite-integration/
├── src/
│   └── notion_shoprite/
│       ├── __init__.py
│       ├── notion_client.py       # Notion API client
│       ├── ingredient_parser.py   # Ingredient parsing logic
│       ├── shoprite_automation.py # ShopRite web automation
│       ├── cli.py                 # Command-line interface
│       └── config.py              # Configuration and logging
├── main.py                        # Entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── .gitignore
└── README.md
```

### Running in Development Mode

To see the browser while testing:

```env
HEADLESS_MODE=false
LOG_LEVEL=DEBUG
```

## Limitations & Known Issues

1. **ShopRite Site Changes**: The automation uses web scraping which may break if ShopRite updates their website
2. **Item Matching**: Not all ingredients may be found or may match incorrectly
3. **Substitutions**: The automation doesn't handle substitutions (e.g., "Roma tomatoes" vs "tomatoes")
4. **Store Selection**: You may need to manually set your preferred store on first use
5. **Rate Limiting**: Adding many items quickly may trigger rate limiting

## Security Notes

- **Never commit** your `.env` file
- **Keep credentials secure**: The `.env` file contains sensitive information
- **Use strong passwords**: For both Notion and ShopRite accounts
- **Review permissions**: Ensure your Notion integration only has access to the Recipe Book

## Future Enhancements

Potential features to add:

- [ ] Smart ingredient merging (combine duplicates)
- [ ] Substitution suggestions
- [ ] Price tracking and cost estimation
- [ ] Support for other grocery stores
- [ ] Web interface instead of CLI
- [ ] Recipe scheduling/meal planning
- [ ] Nutritional information extraction

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This project is provided as-is for personal use.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the logs in `logs/notion_shoprite.log`
3. Enable DEBUG logging for more details
4. Verify your credentials and Notion setup

## Acknowledgments

- Built with [notion-client](https://github.com/ramnes/notion-sdk-py)
- Web automation powered by [Playwright](https://playwright.dev/python/)
- CLI interface using [Rich](https://rich.readthedocs.io/)
