from __future__ import annotations

from datetime import datetime

import pandas as pd

DISHES = {
    "Dahi Chiura": {"ingredients": {"Beaten Rice / Chiura": 80, "Curd / Dahi": 100, "Banana / Kera": 60}, "meal_tag": "breakfast"},
    "Dal Bhat Tarkari": {"ingredients": {"White Rice": 150, "Red Lentils / Masoor": 80, "Potato": 100, "Mustard Oil": 10, "Turmeric / Besar": 2}, "meal_tag": "lunch"},
    "Aloo Ko Tarkari": {"ingredients": {"Potato": 150, "Tomato": 50, "Mustard Oil": 10, "Turmeric / Besar": 2, "Cumin / Jeera": 2}, "meal_tag": "any"},
    "Aloo Wedges (Baked)": {"ingredients": {"Potato": 200, "Mustard Oil": 8, "Turmeric / Besar": 2}, "meal_tag": "snack"},
    "Saag": {"ingredients": {"Spinach / Palungo": 150, "Ghee": 5, "Garlic / Lasun": 5}, "meal_tag": "any"},
    "Egg Bhurji": {"ingredients": {"Egg": 110, "Tomato": 50, "Mustard Oil": 8}, "meal_tag": "breakfast"},
    "Roti with Paneer Curry": {"ingredients": {"Whole Wheat Flour": 100, "Paneer": 80, "Tomato": 60, "Mustard Oil": 8}, "meal_tag": "dinner"},
    "Kwati Soup": {"ingredients": {"Mixed Sprouted Beans / Kwati": 150, "Tomato": 50, "Ginger / Aduwa": 5, "Mustard Oil": 8}, "meal_tag": "lunch"},
    "Chiura Munta": {"ingredients": {"Beaten Rice / Chiura": 80, "Egg": 110, "Tomato": 50, "Mustard Oil": 8}, "meal_tag": "breakfast"},
    "Tarkari Bhat": {"ingredients": {"Brown Rice": 150, "Cauliflower / Cauli": 100, "Potato": 80, "Mustard Oil": 10, "Turmeric / Besar": 2}, "meal_tag": "lunch"},
    "Makai Ko Dhido": {"ingredients": {"Maize Flour": 120, "Ghee": 8}, "meal_tag": "dinner"},
    "Kodo Ko Dhido": {"ingredients": {"Millet / Kodo": 120, "Ghee": 8}, "meal_tag": "dinner"},
    "Phaper Ko Roti": {"ingredients": {"Buckwheat / Fapar": 100, "Mustard Oil": 5}, "meal_tag": "breakfast"},
    "Fruit Bowl": {"ingredients": {"Banana / Kera": 80, "Papaya / Mewa": 80, "Guava / Amba": 60}, "meal_tag": "breakfast"},
    "Seasonal Fruit Snack": {"ingredients": {}, "meal_tag": "snack"},
    "Masoor Dal": {"ingredients": {"Red Lentils / Masoor": 100, "Turmeric / Besar": 2, "Ginger / Aduwa": 5}, "meal_tag": "lunch"},
    "Chana Tarkari": {"ingredients": {"Chickpeas / Chana": 120, "Tomato": 60, "Mustard Oil": 8, "Turmeric / Besar": 2}, "meal_tag": "lunch"},
    "Saag Tarkari": {"ingredients": {"Mustard Greens / Rayo": 150, "Garlic / Lasun": 5, "Mustard Oil": 8}, "meal_tag": "dinner"},
    "Chicken Curry": {"ingredients": {"Chicken Boneless": 140, "Tomato": 60, "Mustard Oil": 8, "Turmeric / Besar": 2}, "meal_tag": "dinner"},
    "Dahi": {"ingredients": {"Curd / Dahi": 150}, "meal_tag": "breakfast"},
    "Milk with Fruit": {"ingredients": {"Whole Milk": 180, "Banana / Kera": 80}, "meal_tag": "breakfast"},
    "Paneer Tarkari": {"ingredients": {"Paneer": 100, "Tomato": 60, "Mustard Oil": 8, "Turmeric / Besar": 2}, "meal_tag": "dinner"},
    "Roti": {"ingredients": {"Whole Wheat Flour": 100}, "meal_tag": "dinner"},
    "Bhat": {"ingredients": {"White Rice": 180}, "meal_tag": "lunch"},
    "Fish Curry": {"ingredients": {"Rohu Fish": 140, "Tomato": 60, "Mustard Oil": 8, "Turmeric / Besar": 2}, "meal_tag": "dinner"},
}

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}


def build_dynamic_seasonal_snack(available_foods: pd.DataFrame, current_month: int | None = None) -> dict:
    month = current_month or datetime.now().month
    fruits = available_foods[available_foods["Category"] == "Fruit"].copy()
    seasonal = fruits[fruits["Season"].apply(lambda value: _is_in_season(str(value), month))]
    if seasonal.empty:
        seasonal = fruits.sort_values("VitC", ascending=False).head(3)
    else:
        seasonal = seasonal.sort_values("VitC", ascending=False).head(3)

    ingredients = {}
    for _, row in seasonal.iterrows():
        ingredients[row["Food"]] = 80 if len(ingredients) < 2 else 60
    return {"ingredients": ingredients, "meal_tag": "snack"}


def _is_in_season(season: str, month: int) -> bool:
    if season == "Year-round":
        return True
    cleaned = season.lower().replace("–", "-")
    if "-" not in cleaned:
        return True
    start, end = [part.strip()[:3] for part in cleaned.split("-")]
    start_month = MONTHS[start]
    end_month = MONTHS[end]
    if start_month <= end_month:
        return start_month <= month <= end_month
    return month >= start_month or month <= end_month
