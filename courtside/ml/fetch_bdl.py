import argparse
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
from dotenv import load_dotenv


ML_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = ML_DIR / "data" / "raw"

load_dotenv(ML_DIR.parent / ".env.local")

API_KEY = os.getenv("BALLDONTLIE_API_KEY")
if not API_KEY:
    raise ValueError("BALLDONTLIE_API_KEY was not found in .env.local")

BASE_URL = "https://api.balldontlie.io/nba/v1"
HEADERS = {"Authorization": API_KEY}
SEASONS = [2024, 2025, 2026]
REQUEST_DELAY = 0.5


def fetch_games(params):
    """Fetch all pages for a BALLDONTLIE games query."""
    params = {**params, "per_page": 100}
    games = []

    while True:
        response = requests.get(
            f"{BASE_URL}/games",
            headers=HEADERS,
            params=params,
            timeout=30,
        )
        response.raise_for_status()

        payload = response.json()
        games.extend(payload["data"])

        cursor = (payload.get("meta") or {}).get("next_cursor")
        if cursor is None:
            return games

        params["cursor"] = cursor
        time.sleep(REQUEST_DELAY)


def get_games():
    """Retrieve regular-season games for the configured NBA seasons."""
    return fetch_games({"seasons[]": SEASONS, "postseason": "false"})


def get_games_by_date(date):
    """Retrieve NBA games for one date in YYYY-MM-DD format."""
    return fetch_games({"dates[]": [date]})


def save_json(data, filename):
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    file_path = RAW_DATA_DIR / filename

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    print(f"Data saved to: {file_path}")


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"Invalid date {value!r}. Use YYYY-MM-DD."
        ) from error


def main():
    parser = argparse.ArgumentParser(
        description="Download completed NBA games for an inclusive date range."
    )
    parser.add_argument("--start-date", required=True, type=parse_date)
    parser.add_argument("--end-date", required=True, type=parse_date)
    args = parser.parse_args()

    if args.end_date < args.start_date:
        parser.error("--end-date must be on or after --start-date.")

    current_date = args.start_date
    total_games = 0

    while current_date <= args.end_date:
        game_date = current_date.isoformat()
        print(f"\nFetching NBA games for {game_date}...")

        completed_games = [
            game
            for game in get_games_by_date(game_date)
            if game.get("status") == "Final"
        ]
        print(f"Found {len(completed_games)} completed games")

        if completed_games:
            save_json(completed_games, f"nba_games_{game_date}.json")
            total_games += len(completed_games)

        current_date += timedelta(days=1)
        if current_date <= args.end_date:
            time.sleep(REQUEST_DELAY)

    print(f"\nTotal completed games fetched: {total_games}")


if __name__ == "__main__":
    main()
