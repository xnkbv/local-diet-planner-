from __future__ import annotations

import pandas as pd
import streamlit as st

from diet_engine import (
    build_avoid_and_recommendations,
    build_export_frames,
    build_food_guidance_buckets,
    build_health_notes,
    build_lp_model,
    build_nutrition_summary,
    compute_requirements,
    extract_meal_ingredients,
    filter_available_foods,
    load_food_data,
    map_ingredients_to_dishes,
    recommend_foods,
    save_food_dataset,
    solve_lp,
    summarize_totals,
)
from diet_engine.load_data import DATA_PATH, DEFAULT_SELECTIONS, FOOD_CATEGORY_ORDER
from diet_engine.load_data import build_profile_food_rules

st.set_page_config(page_title="NutriNepal", page_icon="NN", layout="wide")


def normalize_profile(raw: dict) -> dict:
    allergies = [] if "None" in raw["allergies"] else raw["allergies"]
    reproductive_state = "no"
    if raw["pregnancy_or_breastfeeding"]:
        reproductive_state = raw["reproductive_detail"]
    return {
        "age": raw["age"],
        "weight_kg": raw["weight_kg"],
        "height_cm": raw["height_cm"],
        "gender": raw["gender"].lower(),
        "on_cycle": raw["on_cycle"],
        "cycle_phase": raw["cycle_phase"].lower() if raw["on_cycle"] else None,
        "reproductive_state": reproductive_state,
        "blood_sugar": {"Normal": "normal", "Pre-diabetic": "pre_diabetic", "Diabetic": "diabetic"}[raw["blood_sugar"]],
        "blood_pressure": {"Normal": "normal", "Low": "hypotension", "High": "hypertension"}[raw["blood_pressure"]],
        "cholesterol": {"Normal": "normal", "Borderline": "borderline", "High": "high_chol"}[raw["cholesterol"]],
        "thyroid": {"Normal": "normal", "Hypothyroid": "hypothyroid", "Hyperthyroid": "hyperthyroid"}[raw["thyroid"]],
        "activity_level": raw["activity_level"].lower(),
        "mental_state": {"None": None, "Stress": "stress", "Low Energy": "low_energy", "Low Mood": "low_mood"}[raw["mental_state"]],
        "allergies": allergies,
    }


def render_meal_section(meal_name: str, meal_df: pd.DataFrame, ingredient_lines: list[str], time_label: str) -> None:
    st.markdown(f"### {meal_name.upper()} ({time_label})")
    if meal_df.empty:
        st.info(f"No mapped dishes were produced for {meal_name.lower()}.")
        return
    display_df = meal_df.drop(columns=["Ingredients", "ingredient_map"], errors="ignore")
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    if ingredient_lines:
        st.caption("Ingredients: " + " | ".join(ingredient_lines))


def build_active_condition_summary(profile: dict) -> list[str]:
    items = []
    if profile["gender"] == "female":
        items.append("Female profile")
    if profile.get("cycle_phase"):
        items.append(f"Cycle: {profile['cycle_phase'].title()}")
    if profile.get("reproductive_state") == "pregnancy":
        items.append("Pregnancy")
    elif profile.get("reproductive_state") == "breastfeeding":
        items.append("Breastfeeding")
    if profile.get("blood_sugar") != "normal":
        items.append(f"Blood sugar: {profile['blood_sugar'].replace('_', ' ').title()}")
    if profile.get("blood_pressure") != "normal":
        items.append(f"Blood pressure: {profile['blood_pressure'].replace('_', ' ').title()}")
    if profile.get("cholesterol") != "normal":
        items.append(f"Cholesterol: {profile['cholesterol'].replace('_', ' ').title()}")
    if profile.get("thyroid") != "normal":
        items.append(f"Thyroid: {profile['thyroid'].title()}")
    if profile.get("mental_state"):
        items.append(f"Mental state: {profile['mental_state'].replace('_', ' ').title()}")
    if profile.get("allergies"):
        items.append("Allergies: " + ", ".join(profile["allergies"]))
    items.append(f"Activity: {profile['activity_level'].title()}")
    return items


save_food_dataset(DATA_PATH)
food_df = load_food_data()

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #fff9ef 0%, #f4f7ee 100%);
        color: #1f2a1f;
    }
    .hero {
        background: rgba(255,255,255,0.78);
        border: 1px solid rgba(70,95,64,0.12);
        border-radius: 24px;
        padding: 1.4rem 1.6rem;
        box-shadow: 0 18px 44px rgba(69, 56, 29, 0.08);
        margin-bottom: 1rem;
    }
    .hero h1 { margin: 0; color: #213321; }
    .hero p { margin: 0.5rem 0 0; color: #526552; }
    .condition-strip {
        background: #213321;
        color: #f5f7f2;
        border-radius: 18px;
        padding: 0.9rem 1rem;
        margin: 0.6rem 0 1rem;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .condition-strip strong,
    .condition-strip span {
        color: #f5f7f2 !important;
    }
    h1, h2, h3, h4, h5, h6, p, label, div, span {
        color: #1f2a1f;
    }
    .stMarkdown, .stCaption, .stInfo, .stWarning, .stAlert {
        color: #1f2a1f;
    }
    [data-testid="stDataFrame"] * {
        color: #1f2a1f !important;
    }
    [data-testid="stSidebar"] *,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div {
        color: #f5f7f2 !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] *,
    [data-testid="stSidebar"] [data-baseweb="tag"] *,
    [data-testid="stSidebar"] [data-baseweb="input"] *,
    [data-testid="stSidebar"] .stNumberInput *,
    [data-testid="stSidebar"] .stMultiSelect *,
    [data-testid="stSidebar"] .stSelectbox *,
    [data-testid="stSidebar"] .stRadio *,
    [data-testid="stSidebar"] .stCheckbox * {
        color: #f5f7f2 !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="input"] > div,
    [data-testid="stSidebar"] .stNumberInput > div > div,
    [data-testid="stSidebar"] .stMultiSelect > div > div,
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background-color: #0f141c !important;
        border-color: #233323 !important;
    }
    [data-testid="stSidebar"] button[kind="primary"] {
        color: #10131a !important;
        font-weight: 700;
    }
    .stDownloadButton button,
    .stButton button {
        color: #10131a !important;
        font-weight: 700 !important;
    }
    .stDownloadButton button p,
    .stDownloadButton button span,
    .stButton button p,
    .stButton button span {
        color: #10131a !important;
    }
    div[role="listbox"] *,
    ul[role="listbox"] *,
    li[role="option"] *,
    [data-baseweb="menu"] *,
    [data-baseweb="popover"] * {
        color: #f5f7f2 !important;
    }
    div[role="listbox"],
    ul[role="listbox"],
    [data-baseweb="menu"],
    [data-baseweb="popover"] {
        background-color: #0f141c !important;
    }
    </style>
    <div class="hero">
      <h1>NutriNepal</h1>
      <p>Medically-aware Nepali diet planning with ingredient optimization and real dish suggestions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    plan_mode = st.radio("Plan Mode", ["Generate Diet Plan", "Customize Diet Plan"])

    st.markdown("### PERSONAL PROFILE")
    age = st.number_input("Age", min_value=10, max_value=90, value=30)
    weight_kg = st.number_input("Weight (kg)", min_value=25.0, max_value=200.0, value=72.0)
    height_cm = st.number_input("Height (cm)", min_value=120.0, max_value=220.0, value=168.0)
    gender = st.radio("Gender", ["Male", "Female"], horizontal=True)

    on_cycle = False
    cycle_phase = "Follicular"
    pregnancy_or_breastfeeding = False
    reproductive_detail = "pregnancy"
    if gender == "Female":
        on_cycle = st.radio("On menstrual cycle?", ["No", "Yes"], horizontal=True) == "Yes"
        if on_cycle:
            cycle_phase = st.selectbox("Phase", ["Menstruation", "Follicular", "Luteal"])
        pregnancy_or_breastfeeding = st.radio("Pregnant/Breastfeeding?", ["No", "Yes"], horizontal=True) == "Yes"
        if pregnancy_or_breastfeeding:
            reproductive_detail = st.radio("Reproductive state", ["pregnancy", "breastfeeding"], horizontal=True)

    st.markdown("### HEALTH CONDITIONS")
    blood_sugar = st.selectbox("Blood Sugar", ["Normal", "Pre-diabetic", "Diabetic"])
    blood_pressure = st.selectbox("Blood Pressure", ["Normal", "Low", "High"])
    cholesterol = st.selectbox("Cholesterol", ["Normal", "Borderline", "High"])
    thyroid = st.selectbox("Thyroid", ["Normal", "Hypothyroid", "Hyperthyroid"])

    st.markdown("### LIFESTYLE")
    activity_level = st.selectbox("Activity Level", ["Sedentary", "Light", "Active"])
    mental_state = st.selectbox("Mental State", ["None", "Stress", "Low Energy", "Low Mood"])
    allergies = st.multiselect("Allergies", ["Dairy", "Gluten", "Nuts", "Eggs", "None"], default=["None"])
    selections = {category: [] for category in FOOD_CATEGORY_ORDER}
    if plan_mode == "Customize Diet Plan":
        st.markdown("### AVAILABILITY")
        for category in FOOD_CATEGORY_ORDER:
            options = food_df[food_df["Category"] == category]["Food"].tolist()
            selections[category] = st.multiselect(category, options=options, default=DEFAULT_SELECTIONS[category])
    else:
        st.caption("Profile-based mode uses the full dataset and recommends foods automatically.")
    generate = st.button(plan_mode, type="primary", use_container_width=True)

profile = normalize_profile(
    {
        "age": age,
        "weight_kg": weight_kg,
        "height_cm": height_cm,
        "gender": gender,
        "on_cycle": on_cycle,
        "cycle_phase": cycle_phase,
        "pregnancy_or_breastfeeding": pregnancy_or_breastfeeding,
        "reproductive_detail": reproductive_detail,
        "blood_sugar": blood_sugar,
        "blood_pressure": blood_pressure,
        "cholesterol": cholesterol,
        "thyroid": thyroid,
        "activity_level": activity_level,
        "mental_state": mental_state,
        "allergies": allergies,
    }
)

if generate:
    requirements = compute_requirements(profile)
    used_selections = selections
    if plan_mode == "Generate Diet Plan":
        used_selections, available_foods = recommend_foods(food_df, profile["allergies"], profile, requirements)
        missing = []
    else:
        available_foods, missing = filter_available_foods(food_df, selections, profile["allergies"])
    if available_foods.empty:
        st.error("No foods remain after availability and allergy filtering.")
    else:
        try:
            model, variables, per_gram = build_lp_model(available_foods, requirements)
            solution_df = solve_lp(model, variables, per_gram)
            totals = summarize_totals(solution_df)
            meal_plan = map_ingredients_to_dishes(solution_df, available_foods)
            meal_ingredients = extract_meal_ingredients(meal_plan)
            summary_df = build_nutrition_summary(totals, requirements)
            notes = build_health_notes(profile, requirements, solution_df)
            avoid_foods, better_choices = build_avoid_and_recommendations(profile, available_foods)
            guidance_buckets = build_food_guidance_buckets(profile, available_foods)
            profile_rules = build_profile_food_rules(profile)
            ingredient_export, meal_export = build_export_frames(solution_df, meal_plan)
        except RuntimeError as exc:
            st.error(str(exc))
        else:
            st.markdown("## YOUR PERSONALIZED NEPALI DIET PLAN")
            condition_summary = " | ".join(build_active_condition_summary(profile))
            st.markdown(
                f"<div class='condition-strip'><strong>Active Profile Context:</strong> <span>{condition_summary}</span></div>",
                unsafe_allow_html=True,
            )
            st.info(f"{requirements['caution']} Target calories: {requirements['calorie_target']:.0f} kcal")
            if requirements["profile_note"]:
                st.warning(requirements["profile_note"])
            if missing:
                st.warning("These selected items were not found in the dataset: " + ", ".join(missing))
            if plan_mode == "Generate Diet Plan":
                st.markdown("### RECOMMENDED FOODS USED")
                for category in FOOD_CATEGORY_ORDER:
                    chosen = used_selections.get(category, [])
                    if chosen:
                        st.write(f"- {category}: {', '.join(chosen)}")
                bucket_columns = st.columns(3)
                for column, bucket_name in zip(bucket_columns, ["Hard Avoid", "Limit", "Occasionally"]):
                    with column:
                        st.markdown(f"### {bucket_name.upper()}")
                        bucket_lines = guidance_buckets[bucket_name]
                        if bucket_lines:
                            for line in bucket_lines:
                                st.write(f"- {line}")
                        else:
                            st.write(f"- No {bucket_name.lower()} items were triggered for this auto-generated plan.")
            elif profile_rules["exclude"] or profile_rules["deprioritize"]:
                selected_foods = set()
                for items in selections.values():
                    selected_foods.update(items)
                risky_selected = sorted((selected_foods & profile_rules["exclude"]) | (selected_foods & profile_rules["deprioritize"]))
                if risky_selected:
                    st.warning("These selected foods are not ideal for the current condition profile: " + ", ".join(risky_selected))

            render_meal_section("Breakfast", meal_plan["Breakfast"], meal_ingredients["Breakfast"], "7:00 - 8:30 AM")
            render_meal_section("Lunch", meal_plan["Lunch"], meal_ingredients["Lunch"], "12:30 - 1:30 PM")
            render_meal_section("Dinner", meal_plan["Dinner"], meal_ingredients["Dinner"], "7:00 - 8:00 PM")

            st.markdown("### DAILY NUTRITION SUMMARY")
            st.dataframe(summary_df, use_container_width=True, hide_index=True)

            st.markdown("### HEALTH NOTES")
            for note in notes:
                st.write(f"- {note}")

            guidance_columns = st.columns(2)
            with guidance_columns[0]:
                st.markdown("### FOODS TO LIMIT / AVOID")
                if avoid_foods:
                    for line in avoid_foods:
                        st.write(f"- {line}")
                else:
                    st.write("- No major avoid list was triggered by the current profile.")

            with guidance_columns[1]:
                st.markdown("### BETTER CHOICES")
                if better_choices:
                    for line in better_choices:
                        st.write(f"- {line}")
                else:
                    st.write("- No extra recommendation set was triggered by the current profile.")

            dl1, dl2 = st.columns(2)
            dl1.download_button(
                "Download ingredient-level CSV",
                data=ingredient_export.to_csv(index=False).encode("utf-8"),
                file_name="ingredient_solution.csv",
                mime="text/csv",
                use_container_width=True,
            )
            dl2.download_button(
                "Download dish plan CSV",
                data=meal_export.to_csv(index=False).encode("utf-8"),
                file_name="meal_plan.csv",
                mime="text/csv",
                use_container_width=True,
            )
else:
    if plan_mode == "Generate Diet Plan":
        st.info("Enter your health profile and generate the plan. The app will recommend foods automatically.")
    else:
        st.info("Select available foods and your health profile in the sidebar, then generate the plan.")
