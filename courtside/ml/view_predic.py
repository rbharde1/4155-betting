from pathlib import Path

import pandas as pd


ML_DIR = Path(__file__).resolve().parent
PREDICTIONS_PATH = ML_DIR / "data" / "processed" / "nba_prop_predictions.csv"
PAGE_SIZE = 15

PROPS = [
    ("pts", "PTS"),
    ("reb", "REB"),
    ("ast", "AST"),
    ("stl", "STL"),
    ("pr", "PR"),
    ("pra", "PRA"),
]


def load_predictions():
    if not PREDICTIONS_PATH.exists():
        print("No predictions found. Run predict_props.py first.")
        return None

    df = pd.read_csv(PREDICTIONS_PATH, parse_dates=["date"])
    return df.sort_values(["date", "team_name", "player_name"])


def format_number(value):
    return f"{value:g}" if pd.notna(value) else "-"


def format_percent(value):
    return f"{value:.1%}" if pd.notna(value) else "-"


def display_predictions(df, page):
    start = page * PAGE_SIZE
    page_df = df.iloc[start:start + PAGE_SIZE]

    groups = [
        ("Scoring and combos", [("pts", "PTS"), ("pr", "PR"), ("pra", "PRA")]),
        ("Rebounds, assists, and steals", [("reb", "REB"), ("ast", "AST"), ("stl", "STL")]),
    ]

    def format_number(value):
        return f"{value:g}" if pd.notna(value) else "-"

    def format_percent(value):
        return f"{value:.1%}" if pd.notna(value) else "-"

    print("\nEach prop shows projection / line / over probability")

    for heading, props in groups:
        print(f"\n{heading}")

        for (date, team), players in page_df.groupby(
            ["date", "team_name"], sort=False, dropna=False
        ):
            print(f"\n{date:%m/%d}  {team}")
            table = pd.DataFrame({"Player": players["player_name"]})

            for key, label in props:
                projection = players[f"{key}_projection"].map(format_number)
                line = players[f"{key}_line"].map(format_number)
                over = players[f"{key}_over_prob"].map(format_percent)
                table[label] = projection + " / " + line + " / " + over

            print(table.to_string(index=False))

    total_pages = (len(df) + PAGE_SIZE - 1) // PAGE_SIZE
    print(f"\nPage {page + 1}/{total_pages} | Total predictions: {len(df)}")


def main():
    df = load_predictions()
    if df is None or df.empty:
        return

    page = 0
    total_pages = (len(df) + PAGE_SIZE - 1) // PAGE_SIZE

    while True:
        display_predictions(df, page)
        command = input("\n[N] Next | [P] Previous | [Q] Quit: ").strip().lower()

        if command == "n":
            page = min(page + 1, total_pages - 1)
        elif command == "p":
            page = max(page - 1, 0)
        elif command == "q":
            break
        else:
            print("Invalid command. Use N, P, or Q.")


if __name__ == "__main__":
    main()