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

RECOMMENDED_COUNTS = {
    "Staple": 2,
    "Legume": 2,
    "Vegetable": 4,
    "Protein": 3,
    "Healthy Fat": 2,
    "Fruit": 3,
    "Spice": 2,
}

CONDITION_FOOD_RULES = {
    "diabetic": {
        "exclude": {"White Rice", "Pumpkin / Farsi"},
        "deprioritize": {"Potato", "Beaten Rice / Chiura", "Watermelon / Tarbuja"},
    },
    "pre_diabetic": {
        "deprioritize": {"White Rice", "Beaten Rice / Chiura", "Potato"},
    },
    "high_chol": {
        "exclude": {"Ghee", "Coconut Oil"},
        "deprioritize": {"Paneer", "Buffalo Meat"},
    },
    "borderline": {
        "deprioritize": {"Ghee", "Paneer", "Coconut Oil"},
    },
    "hypertension": {
        "deprioritize": {"Ghee"},
    },
    "hypothyroid": {
        "deprioritize": {"Cabbage / Bandakopi", "Cauliflower / Cauli", "Mustard Greens / Rayo"},
    },
    "menstruation": {
        "deprioritize": {"White Rice"},
    },
    "pregnancy": {
        "exclude": {"Coconut Oil"},
    },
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


def recommend_foods(
    df: pd.DataFrame,
    allergies: list[str],
    profile: dict,
    requirements: dict,
) -> tuple[dict[str, list[str]], pd.DataFrame]:
    effective_allergies = [] if "None" in allergies else allergies
    excluded_foods = set()
    for allergy in effective_allergies:
        excluded_foods.update(ALLERGY_EXCLUSIONS.get(allergy, set()))

    profile_rules = build_profile_food_rules(profile)
    excluded_foods.update(profile_rules["exclude"])

    candidate_df = df[~df["Food"].isin(excluded_foods)].copy()
    candidate_df["RecommendationScore"] = candidate_df.apply(
        lambda row: _recommendation_score(row, requirements, profile_rules["deprioritize"]),
        axis=1,
    )

    selections: dict[str, list[str]] = {}
    for category in FOOD_CATEGORY_ORDER:
        ranked = candidate_df[candidate_df["Category"] == category].sort_values("RecommendationScore", ascending=False)
        selections[category] = ranked.head(RECOMMENDED_COUNTS[category])["Food"].tolist()

    recommended_foods = []
    for category in FOOD_CATEGORY_ORDER:
        recommended_foods.extend(selections[category])
    recommended_df = candidate_df[candidate_df["Food"].isin(recommended_foods)].copy().reset_index(drop=True)
    return selections, recommended_df


def build_profile_food_rules(profile: dict) -> dict[str, set[str]]:
    rules = {"exclude": set(), "deprioritize": set()}
    if profile.get("blood_sugar") == "diabetic":
        _merge_rules(rules, CONDITION_FOOD_RULES["diabetic"])
    elif profile.get("blood_sugar") == "pre_diabetic":
        _merge_rules(rules, CONDITION_FOOD_RULES["pre_diabetic"])

    if profile.get("cholesterol") == "high_chol":
        _merge_rules(rules, CONDITION_FOOD_RULES["high_chol"])
    elif profile.get("cholesterol") == "borderline":
        _merge_rules(rules, CONDITION_FOOD_RULES["borderline"])

    if profile.get("blood_pressure") == "hypertension":
        _merge_rules(rules, CONDITION_FOOD_RULES["hypertension"])
    if profile.get("thyroid") == "hypothyroid":
        _merge_rules(rules, CONDITION_FOOD_RULES["hypothyroid"])
    if profile.get("cycle_phase") == "menstruation":
        _merge_rules(rules, CONDITION_FOOD_RULES["menstruation"])
    if profile.get("reproductive_state") == "pregnancy":
        _merge_rules(rules, CONDITION_FOOD_RULES["pregnancy"])
    return rules


def _recommendation_score(row: pd.Series, requirements: dict, deprioritized_foods: set[str]) -> float:
    weights = requirements["weights"]
    targets = requirements["nutrient_targets"]
    score = 0.0
    score += weights["Protein"] * float(row["Protein"]) / max(requirements["protein_min"], 1)
    score += weights["Fiber"] * float(row["Fiber"]) / max(requirements["fiber_min"], 1)
    score += weights["Iron"] * float(row["Iron"]) / max(targets["Iron"], 1)
    score += weights["Magnesium"] * float(row["Magnesium"]) / max(targets["Magnesium"], 1)
    score += weights["Calcium"] * float(row["Calcium"]) / max(targets["Calcium"], 1)
    score += weights["Potassium"] * float(row["Potassium"]) / max(targets["Potassium"], 1)
    score += weights["Zinc"] * float(row["Zinc"]) / max(targets["Zinc"], 1)
    score += weights["VitC"] * float(row["VitC"]) / max(targets["VitC"], 1)
    score += weights["VitB6"] * float(row["VitB6"]) / max(targets["VitB6"], 1)
    score += weights["Omega3"] * float(row["Omega3"]) / max(targets["Omega3"], 1)
    score += weights["Folate"] * float(row["Folate"]) / max(targets["Folate"], 1)
    score += weights["Iodine"] * float(row["Iodine"]) / max(targets["Iodine"], 1)

    if requirements.get("gi_max") is not None and float(row["GlycemicIndex"]) > float(requirements["gi_max"]):
        score -= (float(row["GlycemicIndex"]) - float(requirements["gi_max"])) / 10
    if requirements.get("satfat_max_pct") is not None:
        satfat_limit_g = (float(requirements["satfat_max_pct"]) * float(requirements["calorie_target"])) / 9
        if float(row["SaturatedFat"]) > satfat_limit_g / 10:
            score -= float(row["SaturatedFat"])
    if requirements.get("sodium_max") is not None and float(row["Sodium"]) > float(requirements["sodium_max"]) / 4:
        score -= float(row["Sodium"]) / 200
    if row["Food"] in deprioritized_foods:
        score -= 3.0
    return score


def _merge_rules(target: dict[str, set[str]], source: dict[str, set[str]]) -> None:
    target["exclude"].update(source.get("exclude", set()))
    target["deprioritize"].update(source.get("deprioritize", set()))
