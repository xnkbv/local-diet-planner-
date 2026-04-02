import pandas as pd

from .constants import NUMERIC_COLUMNS


def dataset_overview(df: pd.DataFrame) -> dict[str, float]:
    return {
        "foods": int(len(df)),
        "meal_tags": int(df["MealTag"].nunique()),
        "avg_calories": float(df["Calories"].mean()),
        "avg_protein": float(df["Protein"].mean()),
        "avg_fiber": float(df["Fiber"].mean()),
    }


def meal_tag_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    counts = df.groupby("MealTag").size().reset_index(name="Foods")
    return counts.sort_values("Foods", ascending=False).reset_index(drop=True)


def top_foods_by_nutrient(df: pd.DataFrame, nutrient: str, limit: int = 5) -> pd.DataFrame:
    if nutrient not in NUMERIC_COLUMNS:
        raise ValueError(f"Unsupported nutrient: {nutrient}")
    cols = ["Food", nutrient, "MealTag", "MaxServing"]
    return df[cols].sort_values(nutrient, ascending=False).head(limit).reset_index(drop=True)
