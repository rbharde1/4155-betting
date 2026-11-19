import os
import json
import time
from pathlib import Path
from datetime import datetime, timedelta

import requests
from dotenv import load_dotenv


# ==========================================
# 1. API CONFIGURATION
# ==========================================

# Load API key from .env.local
load_dotenv(".env.local")

API_KEY = os.getenv("BALLDONTLIE_API_KEY")

if not API_KEY:
    raise ValueError("BALLDONTLIE_API_KEY was not found in .env.local")

BASE_URL = "https://api.balldontlie.io/nba/v1"

HEADERS = {
    "Authorization": API_KEY
}

# NBA seasons to collect
SEASONS = [2024, 2025]

# Folder for storing raw API data
RAW_DATA_DIR = Path(__file__).resolve().parent / "data" / "raw"


# ==========================================
# 2. FETCH NBA GAMES
# ==========================================

def get_games():
    """
    Retrieve all regular-season NBA games
    from the 2024-25 and 2025-26 seasons.
    """

    games = []
    cursor = None

    while True:

        # API request parameters
        params = {
            "seasons[]": SEASONS,
            "postseason": "false",
            "per_page": 100
        }

        # Continue from the previous page
        if cursor is not None:
            params["cursor"] = cursor

        # Request game data
        response = requests.get(
            f"{BASE_URL}/games",
            headers=HEADERS,
            params=params,
            timeout=30
        )

        # Check for unsuccessful requests
        response.raise_for_status()

        # Convert response to Python dictionary
        data = response.json()

        # Add games from this page
        games.extend(data["data"])

        print(f"Games collected: {len(games)}")

        # Find the next page
        cursor = data.get("meta", {}).get("next_cursor")

        # Stop when no more pages exist
        if cursor is None:
            break

        # Small delay between requests
        time.sleep(0.5)

    return games

def get_games_by_date(date):
    """
    Retrieve NBA games for a specific date.
    Example: 2026-10-21
    """

    games = []
    cursor = None

    while True:

        params = {
            "dates[]": [date],
            "per_page": 100
        }

        if cursor is not None:
            params["cursor"] = cursor

        response = requests.get(
            f"{BASE_URL}/games",
            headers=HEADERS,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        games.extend(data["data"])

        cursor = data.get("meta", {}).get("next_cursor")

        if cursor is None:
            break

        time.sleep(0.5)

    return games


# ==========================================
# 3. SAVE DATA
# ==========================================

def save_json(data, filename):
    """
    Save API data to a JSON file.
    """

    # Create folder if it doesn't exist
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DATA_DIR / filename

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    print(f"\nData saved to: {file_path}")


# ==========================================
# 4. MAIN PROGRAM
# ==========================================

def main():

    start_date = datetime.strptime("2026-10-25", "%Y-%m-%d")
    end_date = datetime.strptime("2026-11-18", "%Y-%m-%d")

    current_date = start_date
    total_games = 0

    while current_date <= end_date:

        date = current_date.strftime("%Y-%m-%d")

        print(f"\nFetching NBA games for {date}...")

        games = get_games_by_date(date)

        # Only save completed games
        games = [
            game for game in games
            if game.get("status") == "Final"
        ]

        print(f"Found {len(games)} completed games")

        if games:
            filename = f"nba_games_{date}.json"
            save_json(games, filename)
            total_games += len(games)

        current_date += timedelta(days=1)

        time.sleep(0.5)

    print("\nNBA game collection completed!")
    print(f"Total completed games fetched: {total_games}")


if __name__ == "__main__":
    main()