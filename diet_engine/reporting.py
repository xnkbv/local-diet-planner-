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


def build_avoid_and_recommendations(profile: dict, available_foods: pd.DataFrame) -> tuple[list[str], list[str]]:
    avoid = []
    recommend = []

    foods = available_foods.set_index("Food") if not available_foods.empty else pd.DataFrame()

    if profile.get("blood_sugar") == "diabetic":
        avoid.extend(_food_reason_lines(foods, ["Potato"], "limit because diabetes needs lower-GI, higher-fiber carbohydrate choices"))
        avoid.append("White Rice and Pumpkin / Farsi are screened out from auto-recommended plans for diabetic profiles.")
        recommend.extend(_food_reason_lines(foods, ["Brown Rice", "Barley", "Green Moong / Moong Dal", "Chickpeas / Chana"], "prefer because they support steadier blood sugar control"))
    elif profile.get("blood_sugar") == "pre_diabetic":
        avoid.extend(_food_reason_lines(foods, ["White Rice", "Beaten Rice / Chiura"], "keep moderate because pre-diabetic settings tighten glycemic load"))
        recommend.extend(_food_reason_lines(foods, ["Brown Rice", "Buckwheat / Fapar", "Red Lentils / Masoor"], "are better carbohydrate picks here"))

    if profile.get("cholesterol") in {"borderline", "high_chol"}:
        avoid.extend(_food_reason_lines(foods, ["Paneer"], "limit because saturated fat is more restricted in this profile"))
        if profile.get("cholesterol") == "high_chol":
            avoid.append("Ghee and Coconut Oil are screened out from auto-recommended plans for high-cholesterol profiles.")
        recommend.extend(_food_reason_lines(foods, ["Walnuts", "Flaxseeds / Aalsi", "Rohu Fish", "Catfish / Mahaseer"], "are better fats for cholesterol-conscious planning"))

    if profile.get("blood_pressure") == "hypertension":
        avoid.extend(_food_reason_lines(foods, ["Ghee"], "keep low because this plan prioritizes heart-friendly choices and sodium control"))
        recommend.extend(_food_reason_lines(foods, ["Spinach / Palungo", "Banana / Kera", "Mustard Greens / Rayo"], "help support potassium intake"))
    elif profile.get("blood_pressure") == "hypotension":
        recommend.extend(_food_reason_lines(foods, ["Curd / Dahi", "Tomato"], "can be paired with adequate fluids and balanced sodium intake"))

    if profile.get("thyroid") == "hypothyroid":
        avoid.extend(_food_reason_lines(foods, ["Cabbage / Bandakopi", "Cauliflower / Cauli", "Mustard Greens / Rayo"], "should not be overused raw in hypothyroid-focused planning"))
        recommend.extend(_food_reason_lines(foods, ["Rohu Fish", "Curd / Dahi", "Egg"], "help with iodine, zinc, or protein support"))
    elif profile.get("thyroid") == "hyperthyroid":
        recommend.extend(_food_reason_lines(foods, ["Whole Milk", "Curd / Dahi", "Paneer"], "can help support calcium and extra energy needs"))

    if profile.get("mental_state") == "stress":
        recommend.extend(_food_reason_lines(foods, ["Spinach / Palungo", "Walnuts", "Amla / Aanwala"], "fit the stress-support focus on magnesium, omega-3, and vitamin C"))
    elif profile.get("mental_state") == "low_energy":
        recommend.extend(_food_reason_lines(foods, ["Red Lentils / Masoor", "Chicken Boneless", "Banana / Kera"], "fit the low-energy focus on iron, protein, and vitamin B6"))
    elif profile.get("mental_state") == "low_mood":
        recommend.extend(_food_reason_lines(foods, ["Walnuts", "Curd / Dahi", "Chickpeas / Chana"], "fit the low-mood focus on omega-3, gut support, and zinc"))

    if profile.get("reproductive_state") == "pregnancy":
        recommend.extend(_food_reason_lines(foods, ["Spinach / Palungo", "Red Lentils / Masoor", "Curd / Dahi"], "fit the pregnancy focus on folate, iron, and calcium"))
    elif profile.get("reproductive_state") == "breastfeeding":
        recommend.extend(_food_reason_lines(foods, ["Whole Milk", "Curd / Dahi", "Chickpeas / Chana"], "fit breastfeeding energy and calcium support"))
    elif profile.get("cycle_phase") == "menstruation":
        recommend.extend(_food_reason_lines(foods, ["Red Lentils / Masoor", "Spinach / Palungo", "Amla / Aanwala"], "fit menstruation-focused iron and vitamin C support"))

    if profile.get("allergies"):
        for allergy in profile["allergies"]:
            avoid.append(f"Avoid foods linked to your {allergy.lower()} allergy setting.")

    avoid = list(dict.fromkeys(avoid))
    recommend = [line for line in list(dict.fromkeys(recommend)) if line not in avoid]
    return avoid, recommend


def build_food_guidance_buckets(profile: dict, available_foods: pd.DataFrame) -> dict[str, list[str]]:
    foods = available_foods.set_index("Food") if not available_foods.empty else pd.DataFrame()
    hard_avoid = []
    limit = []
    occasionally = []

    if profile.get("blood_sugar") == "diabetic":
        hard_avoid.extend(_food_reason_lines(foods, ["White Rice", "Pumpkin / Farsi"], "hard avoid in auto mode because blood sugar control is the priority"))
        hard_avoid.append("White Rice and Pumpkin / Farsi are treated as hard-avoid items for diabetic auto-generated plans.")
        limit.extend(_food_reason_lines(foods, ["Potato", "Beaten Rice / Chiura", "Watermelon / Tarbuja"], "keep limited because they can still push glycemic load up"))
        limit.append("Potato, Beaten Rice / Chiura, and Watermelon / Tarbuja fall into the limit bucket for diabetic planning.")
    elif profile.get("blood_sugar") == "pre_diabetic":
        limit.extend(_food_reason_lines(foods, ["White Rice", "Beaten Rice / Chiura", "Potato"], "keep limited because this profile benefits from steadier glucose control"))
        limit.append("White Rice, Beaten Rice / Chiura, and Potato are kept in the limit bucket for pre-diabetic planning.")

    if profile.get("cholesterol") == "high_chol":
        hard_avoid.extend(_food_reason_lines(foods, ["Ghee", "Coconut Oil"], "hard avoid in auto mode because saturated fat is strongly restricted"))
        hard_avoid.append("Ghee and Coconut Oil are treated as hard-avoid items for high-cholesterol auto-generated plans.")
        limit.extend(_food_reason_lines(foods, ["Paneer", "Buffalo Meat"], "keep limited because they are richer in saturated fat"))
        limit.append("Paneer and Buffalo Meat are kept in the limit bucket for high-cholesterol planning.")
    elif profile.get("cholesterol") == "borderline":
        limit.extend(_food_reason_lines(foods, ["Ghee", "Paneer", "Coconut Oil"], "keep limited because this profile should still be conservative with saturated fat"))
        limit.append("Ghee, Paneer, and Coconut Oil are kept in the limit bucket for borderline cholesterol planning.")

    if profile.get("thyroid") == "hypothyroid":
        occasionally.extend(_food_reason_lines(foods, ["Cabbage / Bandakopi", "Cauliflower / Cauli", "Mustard Greens / Rayo"], "use occasionally and avoid over-relying on them raw"))
        occasionally.append("Raw Cabbage / Bandakopi, Cauliflower / Cauli, and Mustard Greens / Rayo fit the occasionally bucket for hypothyroid planning.")

    if profile.get("cycle_phase") == "menstruation":
        occasionally.extend(_food_reason_lines(foods, ["White Rice"], "use occasionally because iron and magnesium-supporting foods are more useful in this phase"))
        occasionally.append("White Rice fits the occasionally bucket during menstruation because iron-rich choices matter more.")

    if profile.get("reproductive_state") == "pregnancy":
        hard_avoid.extend(_food_reason_lines(foods, ["Coconut Oil"], "hard avoid in auto mode because better fat choices are available"))
        hard_avoid.append("Coconut Oil is treated as a hard-avoid item in pregnancy-focused auto-generated plans.")

    if profile.get("allergies"):
        for allergy in profile["allergies"]:
            hard_avoid.append(f"Foods tied to your {allergy.lower()} allergy setting should be treated as hard avoid items.")

    return {
        "Hard Avoid": list(dict.fromkeys(hard_avoid)),
        "Limit": list(dict.fromkeys(limit)),
        "Occasionally": list(dict.fromkeys(occasionally)),
    }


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


def _food_reason_lines(foods: pd.DataFrame, food_names: list[str], reason: str) -> list[str]:
    if isinstance(foods, pd.DataFrame) and not foods.empty:
        present = [food for food in food_names if food in foods.index]
    else:
        present = []
    return [f"{food}: {reason}." for food in present]
