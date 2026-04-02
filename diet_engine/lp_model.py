from __future__ import annotations

import pandas as pd
import pulp

GOITROGEN_FOODS = {"Cabbage / Bandakopi", "Cauliflower / Cauli", "Mustard Greens / Rayo"}


def build_lp_model(available_foods: pd.DataFrame, requirements: dict) -> tuple[pulp.LpProblem, dict, pd.DataFrame]:
    per_gram = available_foods.copy()
    nutrient_cols = [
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
        "SaturatedFat",
    ]
    for col in nutrient_cols:
        per_gram[col] = per_gram[col] / 100.0

    per_gram_index = per_gram.set_index("Food")
    model = pulp.LpProblem("NutriNepalDietOptimiser", pulp.LpMaximize)
    variables = {}
    for _, row in per_gram.iterrows():
        upper = row["MaxServing_g"]
        if requirements["avoid_raw_goitrogens"] and row["Food"] in GOITROGEN_FOODS:
            upper = min(upper, 100)
        variables[row["Food"]] = pulp.LpVariable(
            name=row["Food"].replace(" ", "_").replace("/", "_").replace("(", "").replace(")", ""),
            lowBound=0,
            upBound=upper,
            cat="Continuous",
        )

    references = {"Protein": max(requirements["protein_min"], 1), "Fiber": max(requirements["fiber_min"], 1)}
    references.update(requirements["nutrient_targets"])
    objective = pulp.lpSum(
        requirements["weights"][nutrient] / references[nutrient] * per_gram_index.loc[food, nutrient] * variables[food]
        for food in variables
        for nutrient in requirements["weights"]
    )
    model += objective, "MaxWeightedNutrition"

    foods = list(variables)
    model += pulp.lpSum(per_gram_index.loc[f, "Calories"] * variables[f] for f in foods) <= requirements["calorie_target"]
    model += pulp.lpSum(per_gram_index.loc[f, "Calories"] * variables[f] for f in foods) >= 0.9 * requirements["calorie_target"]
    model += pulp.lpSum(per_gram_index.loc[f, "Protein"] * variables[f] for f in foods) >= requirements["protein_min"]
    model += pulp.lpSum(per_gram_index.loc[f, "Fat"] * variables[f] for f in foods) >= requirements["fat_min"]
    model += pulp.lpSum(per_gram_index.loc[f, "Carbs"] * variables[f] for f in foods) <= requirements["carb_max"]
    model += pulp.lpSum(per_gram_index.loc[f, "Fiber"] * variables[f] for f in foods) >= requirements["fiber_min"]

    for nutrient, target in requirements["nutrient_targets"].items():
        if nutrient in {"Potassium", "Iron", "Magnesium", "Calcium", "Zinc", "VitC", "VitB6", "Omega3", "Folate", "Iodine"}:
            model += pulp.lpSum(per_gram_index.loc[f, nutrient] * variables[f] for f in foods) >= 0.5 * target

    if requirements["gi_max"] is not None:
        model += pulp.lpSum(
            (per_gram_index.loc[f, "GlycemicIndex"] - requirements["gi_max"]) * per_gram_index.loc[f, "Carbs"] * variables[f]
            for f in foods
        ) <= 0
    if requirements["sodium_max"] is not None:
        model += pulp.lpSum(per_gram_index.loc[f, "Sodium"] * variables[f] for f in foods) <= requirements["sodium_max"]
    if requirements["sodium_min"] is not None:
        model += pulp.lpSum(per_gram_index.loc[f, "Sodium"] * variables[f] for f in foods) >= requirements["sodium_min"]
    if requirements["potassium_min"] is not None:
        model += pulp.lpSum(per_gram_index.loc[f, "Potassium"] * variables[f] for f in foods) >= requirements["potassium_min"]
    if requirements["satfat_max_pct"] is not None:
        satfat_max_g = (requirements["satfat_max_pct"] * requirements["calorie_target"]) / 9
        model += pulp.lpSum(per_gram_index.loc[f, "SaturatedFat"] * variables[f] for f in foods) <= satfat_max_g

    return model, variables, per_gram
