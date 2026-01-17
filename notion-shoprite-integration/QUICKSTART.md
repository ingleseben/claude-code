# Quick Start Guide

Get up and running in 5 minutes!

## 1. Install Dependencies

### macOS/Linux:
```bash
chmod +x setup.sh
./setup.sh
```

### Windows:
```cmd
setup.bat
```

### Manual Installation:
```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
playwright install chromium
```

## 2. Get Your Notion Credentials

### Get Notion API Token:
1. Go to https://www.notion.so/my-integrations
2. Click "New integration"
3. Name it "ShopRite Shopping"
4. Copy the token (starts with `secret_`)

### Get Database ID:
1. Open your Recipe Book in Notion
2. Copy the URL
3. Extract the database ID from the URL:
   ```
   https://notion.so/workspace/DATABASE_ID?v=...
                              ^^^^^^^^^^^^
   ```

### Connect Integration:
1. Open your Recipe Book in Notion
2. Click "•••" menu → "Add connections"
3. Select your integration

## 3. Configure Environment

Edit `.env` file:
```env
NOTION_API_TOKEN=secret_YOUR_TOKEN_HERE
NOTION_DATABASE_ID=YOUR_DATABASE_ID_HERE
SHOPRITE_EMAIL=your_email@example.com
SHOPRITE_PASSWORD=your_password
```

## 4. Run the App

```bash
python main.py
```

## 5. Add Your First Recipe

1. Choose option `3` (Add recipe to cart)
2. Select `list` to see all recipes
3. Choose a recipe number
4. Review ingredients
5. Confirm to add to cart
6. Watch the magic happen! ✨

## Tips

- **See the browser**: Set `HEADLESS_MODE=false` in `.env`
- **Debug issues**: Set `LOG_LEVEL=DEBUG` in `.env`
- **Multiple recipes**: Use option `4` to batch add recipes

## Example Recipe Format in Notion

Your recipe pages should look like:

```
Recipe Name: Spaghetti Carbonara

Ingredients:
• 1 lb spaghetti
• 4 large eggs
• 1 cup parmesan cheese
• 8 oz pancetta
• 4 cloves garlic
• Salt and pepper to taste

Instructions:
1. Boil water and cook pasta...
2. ...
```

The app will extract just the ingredients!

## Need Help?

- See full documentation: `README.md`
- Check logs: `logs/notion_shoprite.log`
- Enable debug mode: `LOG_LEVEL=DEBUG` in `.env`

Happy shopping! 🛒
