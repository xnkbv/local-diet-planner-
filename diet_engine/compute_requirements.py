from __future__ import annotations

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "active": 1.55,
}

HEALTH_CONSTRAINTS = {
    "diabetic": {"carb_max_pct": 0.40, "gi_max": 55, "fiber_min": 35},
    "pre_diabetic": {"carb_max_pct": 0.45, "gi_max": 60, "fiber_min": 30},
    "hypertension": {"sodium_max": 1500, "potassium_min": 3500},
    "hypotension": {"sodium_min": 2000, "fluid_note": True},
    "high_chol": {"satfat_max_pct": 0.07, "fiber_min": 35, "omega3_boost": 3.0},
    "hypothyroid": {"iodine_boost": 3.0, "zinc_boost": 2.0, "avoid_raw_goitrogens": True},
    "hyperthyroid": {"calorie_boost": 1.15, "calcium_boost": 2.5},
    "menstruation": {"iron_boost": 3.0, "magnesium_boost": 2.5, "vitc_boost": 2.0},
    "pregnancy": {"folate_boost": 4.0, "iron_boost": 3.5, "calcium_boost": 3.0, "calorie_add": 300},
    "breastfeeding": {"calorie_add": 500, "calcium_boost": 3.0},
}

MENTAL_BOOSTS = {
    "stress": {"Magnesium": 3.0, "VitC": 2.0, "Omega3": 2.0},
    "low_energy": {"Iron": 3.0, "VitB6": 2.5, "Protein": 2.5},
    "low_mood": {"Omega3": 3.0, "VitB6": 2.5, "Zinc": 2.0},
}

NUTRIENT_TARGETS = {
    "Iron": 18.0,
    "Magnesium": 300.0,
    "Calcium": 1000.0,
    "Potassium": 3500.0,
    "Zinc": 11.0,
    "VitC": 90.0,
    "VitB6": 1.3,
    "Omega3": 2.0,
    "Folate": 400.0,
    "Iodine": 150.0,
}


def classify_bmi(weight_kg: float, height_cm: float) -> tuple[float, str]:
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m**2), 1)
    if bmi < 18.5:
        return bmi, "Underweight"
    if bmi < 25:
        return bmi, "Normal weight"
    if bmi < 30:
        return bmi, "Overweight"
    return bmi, "Obese"


def build_health_constraints(profile: dict) -> dict:
    constraints: dict[str, float | bool] = {"fiber_min": 30}
    for key in _profile_condition_keys(profile):
        constraint = HEALTH_CONSTRAINTS.get(key, {})
        for name, value in constraint.items():
            if name.endswith("_boost"):
                constraints[name] = max(float(value), float(constraints.get(name, 0)))
            elif name in {"fiber_min", "potassium_min", "sodium_min"}:
                constraints[name] = max(float(value), float(constraints.get(name, 0)))
            elif name in {"sodium_max", "satfat_max_pct", "carb_max_pct", "gi_max", "calorie_boost"}:
                if name not in constraints:
                    constraints[name] = value
                else:
                    constraints[name] = min(float(value), float(constraints[name]))
            elif name == "calorie_add":
                constraints[name] = float(constraints.get(name, 0)) + float(value)
            else:
                constraints[name] = value

    if profile.get("cholesterol") == "borderline":
        constraints["satfat_max_pct"] = min(0.09, float(constraints.get("satfat_max_pct", 0.09)))
        constraints["fiber_min"] = max(float(constraints.get("fiber_min", 30)), 30.0)
    return constraints


def build_objective_weights(profile: dict) -> dict[str, float]:
    weights = {
        "Protein": 2.0,
        "Fiber": 1.5,
        "Iron": 1.5,
        "Magnesium": 1.0,
        "Calcium": 1.0,
        "Potassium": 1.0,
        "Zinc": 1.0,
        "VitC": 1.0,
        "VitB6": 1.0,
        "Omega3": 1.0,
        "Folate": 1.0,
        "Iodine": 1.0,
    }
    mental_state = profile.get("mental_state")
    if mental_state in MENTAL_BOOSTS:
        weights.update(MENTAL_BOOSTS[mental_state])

    for key, value in build_health_constraints(profile).items():
        if key.endswith("_boost"):
            nutrient = {
                "omega3_boost": "Omega3",
                "iodine_boost": "Iodine",
                "zinc_boost": "Zinc",
                "iron_boost": "Iron",
                "magnesium_boost": "Magnesium",
                "vitc_boost": "VitC",
                "folate_boost": "Folate",
                "calcium_boost": "Calcium",
            }.get(key)
            if nutrient:
                weights[nutrient] = max(weights[nutrient], float(value))
    return weights


def compute_requirements(profile: dict) -> dict:
    gender = profile["gender"].lower()
    age = profile["age"]
    weight = profile["weight_kg"]
    height = profile["height_cm"]
    activity = profile["activity_level"].lower()
    bmi, bmi_category = classify_bmi(weight, height)

    if gender == "male":
        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
    else:
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161
    tdee = round(bmr * ACTIVITY_MULTIPLIERS[activity], 1)
    health_constraints = build_health_constraints(profile)

    calorie_target = tdee + _bmi_calorie_adjustment(bmi_category)
    calorie_target *= float(health_constraints.get("calorie_boost", 1.0))
    calorie_target += float(health_constraints.get("calorie_add", 0))
    calorie_target = max(round(calorie_target, 1), 1200)

    protein_min = round((1.8 if bmi_category in {"Underweight", "Obese"} else 1.6) * weight, 1)
    fat_min = round((0.25 * calorie_target) / 9, 1)
    carb_max_pct = float(health_constraints.get("carb_max_pct", 0.55))
    carb_max = round((carb_max_pct * calorie_target) / 4, 1)

    caution = _build_caution(bmi_category, bmi)
    note = _build_profile_note(profile)
    return {
        "bmi": bmi,
        "bmi_category": bmi_category,
        "bmr": round(bmr, 1),
        "tdee": tdee,
        "calorie_target": calorie_target,
        "protein_min": protein_min,
        "fat_min": fat_min,
        "carb_max": carb_max,
        "fiber_min": float(health_constraints.get("fiber_min", 30)),
        "gi_max": health_constraints.get("gi_max"),
        "sodium_max": health_constraints.get("sodium_max"),
        "sodium_min": health_constraints.get("sodium_min"),
        "potassium_min": health_constraints.get("potassium_min"),
        "satfat_max_pct": health_constraints.get("satfat_max_pct"),
        "avoid_raw_goitrogens": bool(health_constraints.get("avoid_raw_goitrogens", False)),
        "fluid_note": bool(health_constraints.get("fluid_note", False)),
        "weights": build_objective_weights(profile),
        "nutrient_targets": NUTRIENT_TARGETS,
        "caution": caution,
        "profile_note": note,
    }


def _profile_condition_keys(profile: dict) -> list[str]:
    keys = []
    if profile.get("blood_sugar") in {"diabetic", "pre_diabetic"}:
        keys.append(profile["blood_sugar"])
    if profile.get("blood_pressure") in {"hypertension", "hypotension"}:
        keys.append(profile["blood_pressure"])
    if profile.get("cholesterol") == "high_chol":
        keys.append("high_chol")
    if profile.get("thyroid") in {"hypothyroid", "hyperthyroid"}:
        keys.append(profile["thyroid"])
    reproductive_state = profile.get("reproductive_state", "no")
    if reproductive_state in {"pregnancy", "breastfeeding"}:
        keys.append(reproductive_state)
    elif profile.get("gender") == "female" and profile.get("cycle_phase") == "menstruation":
        keys.append("menstruation")
    return keys


def _build_caution(bmi_category: str, bmi: float) -> str:
    opening = f"BMI: {bmi} ({bmi_category})."
    if bmi_category == "Underweight":
        return f"{opening} The plan gently supports healthier weight restoration and overall wellbeing."
    if bmi_category == "Overweight":
        return f"{opening} The plan gently moderates calories to support BMI stability and overall wellbeing."
    if bmi_category == "Obese":
        return f"{opening} The plan supports safer intake quality, but clinical supervision is still worth considering."
    return f"{opening} Weight is in the normal range, so the plan focuses on maintenance and wellbeing."


def _bmi_calorie_adjustment(bmi_category: str) -> int:
    if bmi_category == "Underweight":
        return 250
    if bmi_category == "Overweight":
        return -200
    if bmi_category == "Obese":
        return -300
    return 0


def _build_profile_note(profile: dict) -> str:
    reproductive_state = profile.get("reproductive_state", "no")
    on_cycle = profile.get("on_cycle", False)
    if reproductive_state in {"pregnancy", "breastfeeding"} and on_cycle:
        return "Pregnancy or breastfeeding overrides menstrual-cycle nutrient adjustments."
    return ""
