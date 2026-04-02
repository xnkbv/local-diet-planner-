from pathlib import Path

import pandas as pd

from .constants import DATA_PATH


def load_food_data(csv_path: str | Path | None = None) -> pd.DataFrame:
    path = Path(csv_path) if csv_path else DATA_PATH
    return pd.read_csv(path)


def filter_available_foods(df: pd.DataFrame, groceries: list[str]) -> tuple[pd.DataFrame, list[str]]:
    grocery_map = {item.lower(): item for item in groceries}
    indexed = df.assign(_key=df["Food"].str.lower())
    available = indexed[indexed["_key"].isin(grocery_map)].drop(columns="_key").reset_index(drop=True)

    found = set(available["Food"].str.lower())
    missing = [original for key, original in grocery_map.items() if key not in found]
    return available, missing
