#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
zip -r isometric-farm-game.zip index.html styles.css game.js farm_game.py README.md requirements.txt assets
echo "Created isometric-farm-game.zip"
