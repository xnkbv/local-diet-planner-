from __future__ import annotations

import pandas as pd
import streamlit as st

from diet_planner import (
    build_diet_plan,
    build_export_frames,
    dataset_overview,
    load_food_data,
    meal_tag_breakdown,
    top_foods_by_nutrient,
    wellness_tip,
)
from diet_planner.constants import CATEGORY_SUGGESTIONS, DEFAULT_PROFILE, FOOD_CATEGORIES, NUMERIC_COLUMNS

st.set_page_config(page_title="Diet Planner", page_icon="DP", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(210, 244, 221, 0.9), transparent 28%),
            radial-gradient(circle at top right, rgba(255, 223, 186, 0.8), transparent 24%),
            linear-gradient(180deg, #f6f1e8 0%, #fffdf8 52%, #eef4ea 100%);
        color: #1f2a1f;
    }
    .hero {
        padding: 1.6rem 1.8rem;
        border-radius: 24px;
        background: rgba(255, 255, 255, 0.72);
        border: 1px solid rgba(58, 91, 60, 0.12);
        box-shadow: 0 18px 50px rgba(77, 61, 33, 0.08);
        margin-bottom: 1rem;
    }
    .hero h1 {
        margin: 0;
        font-size: 2.5rem;
        letter-spacing: -0.03em;
    }
    .hero p {
        margin: 0.6rem 0 0;
        max-width: 56rem;
        color: #4a5a49;
        font-size: 1rem;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.76);
        border: 1px solid rgba(58, 91, 60, 0.1);
        border-radius: 18px;
        padding: 0.9rem 1rem;
        box-shadow: 0 12px 28px rgba(77, 61, 33, 0.06);
    }
    .metric-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        color: #6c7d67;
        letter-spacing: 0.08em;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #233323;
    }
    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        margin: 0.4rem 0 0.8rem;
        color: #233323;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

food_df = load_food_data()


def build_category_selections() -> tuple[list[str], list[str]]:
    selected_foods = []
    suggestion_lines = []
    for category, foods in FOOD_CATEGORIES.items():
        available_options = [food for food in foods if food in food_df["Food"].tolist()]
        default_values = [food for food in DEFAULT_PROFILE["groceries"] if food in available_options]
        chosen_items = st.multiselect(f"{category}", available_options, default=default_values)
        selected_foods.extend(chosen_items)

        suggestion_map = CATEGORY_SUGGESTIONS.get(category, {})
        for chosen in chosen_items:
            if chosen in suggestion_map:
                suggestion_lines.append(f"{category} - {chosen}: {suggestion_map[chosen]}")
    return selected_foods, suggestion_lines

st.markdown(
    """
    <div class="hero">
        <h1>Personalized Nepali Diet Planner</h1>
        <p>
            A cleaner version of the notebook: profile inputs on the left, optimized meal plan in the center,
            and a separate CSV analysis tab for exploring the nutrition dataset.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Profile")
    weight = st.number_input("Weight (kg)", min_value=30, max_value=200, value=DEFAULT_PROFILE["weight_kg"])
    height = st.number_input("Height (cm)", min_value=120, max_value=230, value=DEFAULT_PROFILE["height_cm"])
    age = st.number_input("Age", min_value=10, max_value=100, value=DEFAULT_PROFILE["age"])
    gender = st.selectbox("Gender", ["male", "female"], index=0)
    goal = st.selectbox("Goal", ["maintain", "lose", "gain"], index=0)
    stress_level = st.select_slider("Stress level", options=["low", "medium", "high"], value=DEFAULT_PROFILE["stress_level"])
    st.subheader("Availability")
    groceries, category_suggestions = build_category_selections()
    extra_groceries = st.multiselect("Optional extra items", options=food_df["Food"].tolist())
    groceries = list(dict.fromkeys(groceries + extra_groceries))
    generate = st.button("Generate plan", type="primary", use_container_width=True)

profile = {
    "weight_kg": weight,
    "height_cm": height,
    "age": age,
    "gender": gender,
    "goal": goal,
    "stress_level": stress_level,
    "groceries": groceries,
}

plan_tab, data_tab = st.tabs(["Meal Planner", "CSV Analysis"])

with plan_tab:
    if generate:
        try:
            result = build_diet_plan(food_df, profile)
        except RuntimeError as exc:
            st.error(str(exc))
        else:
            requirements = result["requirements"]
            solution_df = result["solution"]
            totals = result["totals"]
            solution_export, meals_export = build_export_frames(solution_df, result["meals"])

            top_metrics = st.columns(4)
            metric_values = [
                ("BMI", f"{requirements['bmi']}"),
                ("Calorie Target", f"{requirements['cal_target']:.0f} kcal"),
                ("Protein Minimum", f"{requirements['protein_min']:.1f} g"),
                ("Selected Foods", f"{len(solution_df)}"),
            ]
            for column, (label, value) in zip(top_metrics, metric_values):
                column.markdown(
                    f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div>",
                    unsafe_allow_html=True,
                )

            if requirements["bmi_category"] in {"Underweight", "Overweight", "Obese"}:
                st.warning(requirements["caution"])
            else:
                st.info(requirements["caution"])

            if category_suggestions:
                st.markdown("<div class='section-title'>Dish Ideas From Your Selections</div>", unsafe_allow_html=True)
                for line in category_suggestions:
                    st.write(f"- {line}")

            st.markdown("<div class='section-title'>Nutrition Summary</div>", unsafe_allow_html=True)
            summary_df = pd.DataFrame(
                [
                    ("Calories", totals["Calories"], requirements["cal_target"], "Target"),
                    ("Protein", totals["Protein"], requirements["protein_min"], "Minimum"),
                    ("Carbs", totals["Carbs"], requirements["carb_max"], "Maximum"),
                    ("Fat", totals["Fat"], requirements["fat_min"], "Minimum"),
                    ("Fiber", totals["Fiber"], 30, "Minimum"),
                    ("Iron", totals["Iron"], 18, "Minimum"),
                    ("Magnesium", totals["Magnesium"], 400, "Minimum"),
                    ("Omega3", totals["Omega3"], 2, "Minimum"),
                ],
                columns=["Nutrient", "Achieved", "Reference", "Reference Type"],
            )
            st.dataframe(summary_df, use_container_width=True, hide_index=True)

            meal_columns = st.columns(max(len(result["meals"]), 1))
            for column, (meal_name, meal_df) in zip(meal_columns, result["meals"].items()):
                column.markdown(f"<div class='section-title'>{meal_name}</div>", unsafe_allow_html=True)
                column.dataframe(meal_df, use_container_width=True, hide_index=True)

            st.markdown("<div class='section-title'>Optimized Food Selection</div>", unsafe_allow_html=True)
            st.dataframe(solution_df, use_container_width=True, hide_index=True)

            missing_foods = result["missing_foods"]
            if missing_foods:
                st.warning("These foods were not found in the CSV: " + ", ".join(missing_foods))

            tips = wellness_tip(profile["stress_level"])
            if tips:
                st.markdown("<div class='section-title'>Wellness Notes</div>", unsafe_allow_html=True)
                for tip in tips:
                    st.write(f"- {tip}")

            download_columns = st.columns(2)
            download_columns[0].download_button(
                "Download optimized plan CSV",
                data=solution_export.to_csv(index=False).encode("utf-8"),
                file_name="optimized_diet_solution.csv",
                mime="text/csv",
                use_container_width=True,
            )
            download_columns[1].download_button(
                "Download meal plan CSV",
                data=meals_export.to_csv(index=False).encode("utf-8"),
                file_name="meal_plan.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        st.info("Choose your profile and groceries in the sidebar, then generate a plan.")

with data_tab:
    overview = dataset_overview(food_df)
    overview_columns = st.columns(5)
    overview_values = [
        ("Foods", overview["foods"]),
        ("Meal Tags", overview["meal_tags"]),
        ("Avg Calories", f"{overview['avg_calories']:.1f}"),
        ("Avg Protein", f"{overview['avg_protein']:.1f} g"),
        ("Avg Fiber", f"{overview['avg_fiber']:.1f} g"),
    ]
    for column, (label, value) in zip(overview_columns, overview_values):
        column.markdown(
            f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div></div>",
            unsafe_allow_html=True,
        )

    breakdown_col, ranking_col = st.columns([1, 2])
    breakdown_col.markdown("<div class='section-title'>Foods by Meal Tag</div>", unsafe_allow_html=True)
    breakdown_col.dataframe(meal_tag_breakdown(food_df), use_container_width=True, hide_index=True)

    ranking_col.markdown("<div class='section-title'>Top Foods by Nutrient</div>", unsafe_allow_html=True)
    nutrient = ranking_col.selectbox("Nutrient", NUMERIC_COLUMNS, index=0)
    ranking_col.dataframe(top_foods_by_nutrient(food_df, nutrient), use_container_width=True, hide_index=True)

    st.markdown("<div class='section-title'>Nutrition CSV</div>", unsafe_allow_html=True)
    st.dataframe(food_df, use_container_width=True, hide_index=True)
