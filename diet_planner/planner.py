from __future__ import annotations

import pandas as pd
import pulp

from .constants import NUMERIC_COLUMNS, STRESS_BOOSTS
from .data import filter_available_foods


def compute_requirements(profile: dict) -> dict:
    weight = profile["weight_kg"]
    height = profile["height_cm"]
    age = profile["age"]
    gender = profile["gender"].lower()
    goal = profile["goal"].lower()
    stress_level = profile.get("stress_level", "medium")

    height_m = height / 100
    bmi = round(weight / (height_m**2), 1)
    if bmi < 18.5:
        bmi_category = "Underweight"
    elif bmi < 25:
        bmi_category = "Normal weight"
    elif bmi < 30:
        bmi_category = "Overweight"
    else:
        bmi_category = "Obese"

    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
    bmr = round(bmr, 1)

    tdee = round(bmr * 1.375, 1)
    if goal == "lose":
        cal_target = tdee - 500
    elif goal == "gain":
        cal_target = tdee + 400
    else:
        cal_target = tdee
    cal_target = max(cal_target, 1200)

    protein_min = round((1.6 if goal == "maintain" else 2.0) * weight, 1)
    fat_min = round(0.25 * cal_target / 9, 1)
    carb_max = round(0.55 * cal_target / 4, 1)

    weights = {
        "Protein": 2.0,
        "Fiber": 1.5,
        "Iron": 1.5,
        "Magnesium": 1.0,
        "Omega3": 1.0,
        "VitB6": 1.0,
        "VitC": 1.0,
        "Zinc": 1.0,
    }
    if stress_level in STRESS_BOOSTS:
        weights.update(STRESS_BOOSTS[stress_level])

    caution = _build_caution_message(bmi_category, bmi, goal, stress_level)

    return {
        "bmi": bmi,
        "bmi_category": bmi_category,
        "bmr": bmr,
        "tdee": tdee,
        "cal_target": cal_target,
        "protein_min": protein_min,
        "fat_min": fat_min,
        "carb_max": carb_max,
        "weights": weights,
        "stress_level": stress_level,
        "caution": caution,
    }


def _build_caution_message(bmi_category: str, bmi: float, goal: str, stress_level: str) -> str:
    status_line = f"You are currently {bmi_category.lower()} with a BMI of {bmi}."
    if bmi_category == "Underweight":
        goal_line = "A more aggressive weight-loss approach would be a poor fit."
    elif bmi_category == "Overweight":
        goal_line = "A balanced calorie deficit and higher-protein meals may be appropriate."
    elif bmi_category == "Obese":
        goal_line = "A clinically supervised weight-management plan may be worth considering."
    else:
        goal_line = "Your current BMI sits in the normal range, so the goal should stay moderate."

    stress_line = f"Reported stress level is {stress_level}, so the plan gives extra priority to stress-supporting nutrients."
    return " ".join([status_line, goal_line, stress_line])


def build_lp_model(available_foods: pd.DataFrame, requirements: dict):
    per_gram = available_foods.copy()
    for column in NUMERIC_COLUMNS:
        per_gram[column] = per_gram[column] / 100.0

    foods = per_gram["Food"].tolist()
    per_gram_index = per_gram.set_index("Food")
    model = pulp.LpProblem("DietOptimiser", pulp.LpMaximize)
    variables = {
        row["Food"]: pulp.LpVariable(
            name=row["Food"].replace(" ", "_").replace("(", "").replace(")", ""),
            lowBound=0,
            upBound=row["MaxServing"],
            cat="Continuous",
        )
        for _, row in per_gram.iterrows()
    }

    norms = {
        "Protein": max(requirements["protein_min"], 1),
        "Fiber": 30,
        "Iron": 18,
        "Magnesium": 400,
        "Omega3": 2,
        "VitB6": 1.3,
        "VitC": 90,
        "Zinc": 11,
    }
    objective = pulp.lpSum(
        requirements["weights"][nutrient] / norms[nutrient] * per_gram_index.loc[food, nutrient] * variables[food]
        for food in foods
        for nutrient in requirements["weights"]
    )
    model += objective, "MaxNutritionScore"

    model += pulp.lpSum(per_gram_index.loc[food, "Calories"] * variables[food] for food in foods) <= requirements["cal_target"]
    model += pulp.lpSum(per_gram_index.loc[food, "Calories"] * variables[food] for food in foods) >= 0.90 * requirements["cal_target"]
    model += pulp.lpSum(per_gram_index.loc[food, "Protein"] * variables[food] for food in foods) >= requirements["protein_min"]
    model += pulp.lpSum(per_gram_index.loc[food, "Fat"] * variables[food] for food in foods) >= requirements["fat_min"]
    model += pulp.lpSum(per_gram_index.loc[food, "Carbs"] * variables[food] for food in foods) <= requirements["carb_max"]

    return model, variables, per_gram


def solve_lp(model, variables: dict, per_gram: pd.DataFrame) -> pd.DataFrame:
    solver = pulp.PULP_CBC_CMD(msg=False)
    model.solve(solver)

    if model.status != pulp.LpStatusOptimal:
        raise RuntimeError("The optimizer could not find a valid meal plan. Try adding more foods or relaxing the goal.")

    food_index = per_gram.set_index("Food")
    rows = []
    for food, variable in variables.items():
        grams = pulp.value(variable)
        if grams is None or grams <= 1:
            continue
        row = {"Food": food, "Grams": round(grams, 1)}
        per_gram_row = food_index.loc[food]
        for nutrient in NUMERIC_COLUMNS:
            row[nutrient] = round(per_gram_row[nutrient] * grams, 2)
        row["MealTag"] = per_gram_row["MealTag"]
        rows.append(row)

    if not rows:
        raise RuntimeError("The optimizer returned an empty plan.")

    return pd.DataFrame(rows).sort_values("Calories", ascending=False).reset_index(drop=True)


def summarize_totals(solution: pd.DataFrame) -> pd.Series:
    return solution[NUMERIC_COLUMNS].sum().round(1)


def generate_meal_plan(solution: pd.DataFrame) -> dict[str, pd.DataFrame]:
    meals = {"Breakfast": [], "Lunch": [], "Dinner": []}

    for _, row in solution.iterrows():
        total_grams = row["Grams"]

        def build_entry(portion_grams: float) -> dict:
            fraction = portion_grams / total_grams if total_grams else 0
            return {
                "Food": row["Food"],
                "Grams": round(portion_grams, 1),
                "Calories": round(row["Calories"] * fraction, 1),
                "Protein": round(row["Protein"] * fraction, 1),
            }

        if row["MealTag"] == "breakfast":
            meals["Breakfast"].append(build_entry(total_grams))
        elif row["MealTag"] == "lunch":
            meals["Lunch"].append(build_entry(total_grams))
        elif row["MealTag"] == "dinner":
            meals["Dinner"].append(build_entry(total_grams))
        elif row["MealTag"] == "snack":
            meals["Breakfast"].append(build_entry(total_grams * 0.5))
            meals["Dinner"].append(build_entry(total_grams * 0.5))
        else:
            meals["Breakfast"].append(build_entry(total_grams * 0.25))
            meals["Lunch"].append(build_entry(total_grams * 0.50))
            meals["Dinner"].append(build_entry(total_grams * 0.25))

    meal_frames = {}
    for meal_name, items in meals.items():
        if not items:
            continue
        meal_df = pd.DataFrame(items)
        meal_df = meal_df[meal_df["Grams"] > 0].copy()
        if meal_df.empty:
            continue
        total_row = pd.DataFrame(
            [{"Food": "TOTAL", "Grams": meal_df["Grams"].sum(), "Calories": meal_df["Calories"].sum(), "Protein": meal_df["Protein"].sum()}]
        )
        meal_frames[meal_name] = pd.concat([meal_df, total_row], ignore_index=True)
    return meal_frames


def build_diet_plan(food_df: pd.DataFrame, profile: dict) -> dict:
    available_foods, missing = filter_available_foods(food_df, profile["groceries"])
    if available_foods.empty:
        raise RuntimeError("No selected groceries matched the nutrition CSV.")

    requirements = compute_requirements(profile)
    model, variables, per_gram = build_lp_model(available_foods, requirements)
    solution = solve_lp(model, variables, per_gram)
    meals = generate_meal_plan(solution)

    return {
        "requirements": requirements,
        "available_foods": available_foods,
        "missing_foods": missing,
        "solution": solution,
        "meals": meals,
        "totals": summarize_totals(solution),
    }
