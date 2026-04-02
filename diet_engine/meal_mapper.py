from __future__ import annotations

import pandas as pd

from dishes import DISHES, build_dynamic_seasonal_snack

MEAL_ORDER = ["breakfast", "lunch", "dinner"]
MEAL_LABELS = {"breakfast": "Breakfast", "lunch": "Lunch", "dinner": "Dinner"}


def map_ingredients_to_dishes(solution_df: pd.DataFrame, available_foods: pd.DataFrame) -> dict[str, pd.DataFrame]:
    dishes = dict(DISHES)
    dishes["Seasonal Fruit Snack"] = build_dynamic_seasonal_snack(available_foods)
    nutrient_map = solution_df.set_index("Food")[["Calories", "Protein", "Grams"]]
    meal_buckets = _build_meal_buckets(solution_df)

    results = {}
    for meal in MEAL_ORDER:
        remaining = dict(meal_buckets[meal])
        rows = []
        candidates = _candidate_dishes_for_meal(dishes, meal)
        while True:
            scored = [_score_dish(name, spec, remaining, nutrient_map) for name, spec in candidates]
            scored = [item for item in scored if item is not None]
            if not scored:
                break
            scored.sort(key=lambda item: (item["coverage"], item["captured_calories"]), reverse=True)
            chosen = scored[0]
            rows.append(_build_dish_row(chosen["name"], chosen["ingredients"], chosen["scale"], nutrient_map))
            for food, grams in chosen["used_grams"].items():
                remaining[food] = max(0.0, remaining[food] - grams)

        leftover = _leftover_rows(meal, remaining, solution_df)
        if leftover:
            rows.append(leftover)
            for food in leftover["ingredient_map"]:
                remaining[food] = 0.0

        meal_df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["Dish", "Grams", "kcal", "Protein", "Ingredients", "ingredient_map"])
        if not meal_df.empty:
            total_row = pd.DataFrame([{
                "Dish": "TOTAL",
                "Grams": round(meal_df["Grams"].sum(), 1),
                "kcal": round(meal_df["kcal"].sum(), 1),
                "Protein": round(meal_df["Protein"].sum(), 1),
                "Ingredients": "",
                "ingredient_map": {},
            }])
            meal_df = pd.concat([meal_df, total_row], ignore_index=True)
        results[MEAL_LABELS[meal]] = meal_df
    return results


def extract_meal_ingredients(meal_plan: dict[str, pd.DataFrame]) -> dict[str, list[str]]:
    extracted = {}
    for meal_name, meal_df in meal_plan.items():
        ingredient_lines = []
        for _, row in meal_df.iterrows():
            if row["Dish"] == "TOTAL" or not row["Ingredients"]:
                continue
            ingredient_lines.append(f"{row['Dish']}: {row['Ingredients']}")
        extracted[meal_name] = ingredient_lines
    return extracted


def _candidate_dishes_for_meal(dishes: dict, meal: str) -> list[tuple[str, dict]]:
    candidates = []
    for name, spec in dishes.items():
        tag = spec["meal_tag"]
        if tag == meal or tag == "any" or (meal in {"breakfast", "dinner"} and tag == "snack"):
            candidates.append((name, spec))
    return candidates


def _score_dish(name: str, spec: dict, remaining: dict, nutrient_map: pd.DataFrame) -> dict | None:
    ingredients = spec["ingredients"]
    if not ingredients:
        return None
    present = [food for food in ingredients if remaining.get(food, 0) > 0]
    coverage = len(present) / len(ingredients)
    if coverage < 0.7:
        return None
    scale = min(remaining.get(food, 0) / grams for food, grams in ingredients.items() if remaining.get(food, 0) > 0)
    if scale < 0.5:
        return None
    used_grams = {food: grams * scale for food, grams in ingredients.items() if food in nutrient_map.index}
    captured_calories = sum((nutrient_map.loc[food, "Calories"] / nutrient_map.loc[food, "Grams"]) * grams for food, grams in used_grams.items())
    return {
        "name": name,
        "coverage": coverage,
        "scale": scale,
        "captured_calories": captured_calories,
        "used_grams": used_grams,
        "ingredients": ingredients,
    }


def _build_dish_row(name: str, ingredients: dict, scale: float, nutrient_map: pd.DataFrame) -> dict:
    grams = 0.0
    calories = 0.0
    protein = 0.0
    parts = []
    ingredient_map = {}
    for food, base_grams in ingredients.items():
        scaled = round(base_grams * scale, 1)
        ingredient_map[food] = scaled
        grams += scaled
        parts.append(f"{food} {scaled}g")
        if food in nutrient_map.index:
            calories += (float(nutrient_map.loc[food, "Calories"]) / float(nutrient_map.loc[food, "Grams"])) * scaled
            protein += (float(nutrient_map.loc[food, "Protein"]) / float(nutrient_map.loc[food, "Grams"])) * scaled
    return {
        "Dish": name,
        "Grams": round(grams, 1),
        "kcal": round(calories, 1),
        "Protein": round(protein, 1),
        "Ingredients": ", ".join(parts),
        "ingredient_map": ingredient_map,
    }


def _leftover_rows(meal: str, remaining: dict, solution_df: pd.DataFrame) -> dict | None:
    leftover_foods = []
    calories = 0.0
    protein = 0.0
    grams = 0.0
    ingredient_map = {}
    for _, row in solution_df.iterrows():
        remaining_grams = round(remaining.get(row["Food"], 0), 1)
        if remaining_grams <= 1:
            continue
        ratio = remaining_grams / row["Grams"]
        calories += row["Calories"] * ratio
        protein += row["Protein"] * ratio
        grams += remaining_grams
        leftover_foods.append(f"{row['Food']} {remaining_grams}g")
        ingredient_map[row["Food"]] = remaining_grams
    if not leftover_foods:
        return None
    return {
        "Dish": f"Custom {MEAL_LABELS[meal]} Plate",
        "Grams": round(grams, 1),
        "kcal": round(calories, 1),
        "Protein": round(protein, 1),
        "Ingredients": ", ".join(leftover_foods),
        "ingredient_map": ingredient_map,
    }


def _build_meal_buckets(solution_df: pd.DataFrame) -> dict[str, dict[str, float]]:
    buckets = {meal: {} for meal in MEAL_ORDER}
    for _, row in solution_df.iterrows():
        grams = float(row["Grams"])
        tag = row["MealTag"]
        if tag == "breakfast":
            buckets["breakfast"][row["Food"]] = grams
        elif tag == "lunch":
            buckets["lunch"][row["Food"]] = grams
        elif tag == "dinner":
            buckets["dinner"][row["Food"]] = grams
        elif tag == "snack":
            buckets["breakfast"][row["Food"]] = grams * 0.5
            buckets["dinner"][row["Food"]] = grams * 0.5
        else:
            buckets["breakfast"][row["Food"]] = grams * 0.25
            buckets["lunch"][row["Food"]] = grams * 0.5
            buckets["dinner"][row["Food"]] = grams * 0.25
    return buckets
