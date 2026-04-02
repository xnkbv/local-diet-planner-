from __future__ import annotations

import pandas as pd


def build_nutrition_summary(totals: pd.Series, requirements: dict) -> pd.DataFrame:
    rows = [
        ("Calories", totals["Calories"], requirements["calorie_target"], "target"),
        ("Protein", totals["Protein"], requirements["protein_min"], "minimum"),
        ("Carbs", totals["Carbs"], requirements["carb_max"], "maximum"),
        ("Fiber", totals["Fiber"], requirements["fiber_min"], "minimum"),
        ("Iron", totals["Iron"], requirements["nutrient_targets"]["Iron"], "minimum"),
        ("Magnesium", totals["Magnesium"], requirements["nutrient_targets"]["Magnesium"], "minimum"),
        ("Calcium", totals["Calcium"], requirements["nutrient_targets"]["Calcium"], "minimum"),
        ("Potassium", totals["Potassium"], requirements["nutrient_targets"]["Potassium"], "minimum"),
        ("Omega3", totals["Omega3"], requirements["nutrient_targets"]["Omega3"], "minimum"),
    ]
    summary = pd.DataFrame(rows, columns=["Nutrient", "Achieved", "Target", "Type"])
    summary["Status"] = summary.apply(_status_flag, axis=1)
    return summary


def build_health_notes(profile: dict, requirements: dict, solution_df: pd.DataFrame) -> list[str]:
    notes = [requirements["caution"]]
    if requirements["profile_note"]:
        notes.append(requirements["profile_note"])
    if profile.get("blood_sugar") == "diabetic":
        notes.append("Diabetic: lower-GI and higher-fiber foods were prioritized to support steadier glucose response.")
    elif profile.get("blood_sugar") == "pre_diabetic":
        notes.append("Pre-diabetic: carb exposure and glycemic load were tightened compared with the default plan.")
    if profile.get("blood_pressure") == "hypertension":
        notes.append("High blood pressure: the model limited sodium and encouraged potassium-rich foods.")
    elif profile.get("blood_pressure") == "hypotension":
        notes.append("Low blood pressure: the plan carries a higher sodium floor and a hydration reminder.")
    if profile.get("cholesterol") in {"borderline", "high_chol"}:
        notes.append("Cholesterol: saturated fat was constrained and fiber-supportive foods were pushed higher.")
    if profile.get("thyroid") == "hypothyroid":
        notes.append("Hypothyroid: iodine and zinc were boosted, while raw goitrogen-heavy vegetables were capped.")
    elif profile.get("thyroid") == "hyperthyroid":
        notes.append("Hyperthyroid: calories and calcium support were increased.")
    if profile.get("mental_state") == "stress":
        notes.append("Stress: magnesium, vitamin C, and omega-3 rich selections were weighted more strongly.")
    elif profile.get("mental_state") == "low_energy":
        notes.append("Low energy: iron, protein, and vitamin B6 were emphasized.")
    elif profile.get("mental_state") == "low_mood":
        notes.append("Low mood: omega-3, zinc, and vitamin B6 were emphasized.")
    if profile.get("reproductive_state") == "pregnancy":
        notes.append("Pregnancy: folate, iron, calcium, and extra calories were added into the target profile.")
    elif profile.get("reproductive_state") == "breastfeeding":
        notes.append("Breastfeeding: calorie and calcium needs were increased.")
    elif profile.get("cycle_phase") == "menstruation":
        notes.append("Menstruation: iron, magnesium, and vitamin C received higher emphasis.")
    if requirements["fluid_note"]:
        notes.append("Low blood pressure note: keep fluids adequate through the day.")
    return notes


def build_export_frames(solution_df: pd.DataFrame, meal_plan: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    meal_rows = []
    for meal_name, meal_df in meal_plan.items():
        export = meal_df.copy().drop(columns=["ingredient_map"], errors="ignore")
        export.insert(0, "Meal", meal_name)
        meal_rows.append(export)
    return solution_df.copy(), pd.concat(meal_rows, ignore_index=True) if meal_rows else pd.DataFrame()


def _status_flag(row: pd.Series) -> str:
    if row["Type"] == "maximum":
        return "OK" if row["Achieved"] <= row["Target"] else "High"
    if row["Type"] == "target":
        return "OK" if abs(row["Achieved"] - row["Target"]) <= 0.1 * row["Target"] else "Off"
    return "OK" if row["Achieved"] >= row["Target"] else "Low"
