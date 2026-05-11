# Isometric Farm Game

A browser-based isometric farming game with a market and inventory system.

## Features
- Isometric farm grid with tilled soil and growing crops
- Market at top-right to buy water, seeds, and fertilizer
- Inventory panel at top-right showing water, seeds, fertilizer, and harvest count
- Rain events that speed crop growth
- Tool selection for tilling, planting, watering, and harvesting

## Run
Open `index.html` in a browser for the web version.

For the Python Pygame version:
1. Install dependencies: `pip install -r requirements.txt`
2. Run: `python farm_game.py`

## Files
- `index.html` — game UI and layout
- `styles.css` — styling for the canvas and GUI
- `game.js` — browser game logic and interaction
- `farm_game.py` — Python Pygame farm game with market and inventory
- `requirements.txt` — Python dependencies for the Pygame version
- `assets/` — PNG textures for the farm and GUI icons
- `package.sh` — script to package the game into a ZIP
