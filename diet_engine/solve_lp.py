from __future__ import annotations

import pandas as pd
import pulp


def solve_lp(model, variables: dict, per_gram_df: pd.DataFrame) -> pd.DataFrame:
    solver = pulp.PULP_CBC_CMD(msg=False)
    model.solve(solver)
    if model.status != pulp.LpStatusOptimal:
        raise RuntimeError(
            "The optimizer could not find a valid meal plan. Common causes are too few selected foods, allergy exclusions, or health constraints that are too restrictive for the available ingredients."
        )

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
        "GlycemicIndex",
    ]
    idx = per_gram_df.set_index("Food")
    rows = []
    for food, variable in variables.items():
        grams = pulp.value(variable)
        if grams is None or grams <= 1:
            continue
        row = {
            "Food": food,
            "Category": idx.loc[food, "Category"],
            "MealTag": idx.loc[food, "MealTag"],
            "Grams": round(grams, 1),
        }
        for nutrient in nutrient_cols:
            if nutrient == "GlycemicIndex":
                row[nutrient] = float(idx.loc[food, nutrient])
            else:
                row[nutrient] = round(float(idx.loc[food, nutrient]) * grams, 2)
        rows.append(row)

    if not rows:
        raise RuntimeError("The optimizer returned an empty plan.")
    return pd.DataFrame(rows).sort_values("Calories", ascending=False).reset_index(drop=True)


def summarize_totals(solution_df: pd.DataFrame) -> pd.Series:
    columns = [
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
    return solution_df[columns].sum().round(1)
