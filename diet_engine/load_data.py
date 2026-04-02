from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "nepali_foods.csv"

DATA_COLUMNS = [
    "Food",
    "Category",
    "Season",
    "Calories",
    "Protein",
    "Carbs",
    "Fat",
    "Fiber",
    "Iron",
    "Magnesium",
    "Calcium",
    "Potassium",
    "Sodium",
    "Zinc",
    "VitC",
    "VitB6",
    "Omega3",
    "Folate",
    "Iodine",
    "GlycemicIndex",
    "SaturatedFat",
    "MealTag",
    "MaxServing_g",
]

FOOD_CATEGORY_ORDER = ["Staple", "Legume", "Vegetable", "Protein", "Healthy Fat", "Fruit", "Spice"]

DEFAULT_SELECTIONS = {
    "Staple": ["White Rice", "Whole Wheat Flour", "Beaten Rice / Chiura"],
    "Legume": ["Red Lentils / Masoor", "Chickpeas / Chana"],
    "Vegetable": ["Spinach / Palungo", "Mustard Greens / Rayo", "Potato", "Tomato"],
    "Protein": ["Egg", "Chicken Boneless", "Curd / Dahi"],
    "Healthy Fat": ["Mustard Oil", "Walnuts"],
    "Fruit": ["Banana / Kera", "Papaya / Mewa", "Guava / Amba"],
    "Spice": ["Turmeric / Besar", "Ginger / Aduwa"],
}

ALLERGY_EXCLUSIONS = {
    "Dairy": {"Paneer", "Whole Milk", "Curd / Dahi"},
    "Gluten": {"Whole Wheat Flour", "Barley"},
    "Nuts": {"Peanuts", "Walnuts"},
    "Eggs": {"Egg"},
}


def build_default_food_dataset() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    validate_dataset(df)
    return df


def validate_dataset(df: pd.DataFrame) -> None:
    if list(df.columns) != DATA_COLUMNS:
        raise ValueError("Nutrition dataset schema does not match the required column order.")


def save_food_dataset(csv_path: str | Path) -> Path:
    target = Path(csv_path)
    df = build_default_food_dataset()
    target.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(target, index=False)
    return target


def load_food_data(csv_path: str | Path | None = None) -> pd.DataFrame:
    path = Path(csv_path) if csv_path else DATA_PATH
    df = pd.read_csv(path)
    validate_dataset(df)
    return df


def filter_available_foods(
    df: pd.DataFrame,
    selections: dict[str, list[str]],
    allergies: list[str],
) -> tuple[pd.DataFrame, list[str]]:
    effective_allergies = [] if "None" in allergies else allergies
    excluded_foods = set()
    for allergy in effective_allergies:
        excluded_foods.update(ALLERGY_EXCLUSIONS.get(allergy, set()))

    selected_foods = []
    for category in FOOD_CATEGORY_ORDER:
        selected_foods.extend(selections.get(category, []))

    selected_foods = list(dict.fromkeys(selected_foods))
    available = df[df["Food"].isin(selected_foods)].copy()
    missing = [food for food in selected_foods if food not in set(df["Food"])]
    available = available[~available["Food"].isin(excluded_foods)].reset_index(drop=True)
    return available, missing
