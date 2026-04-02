import pandas as pd

from .constants import WELLNESS_TIPS


def wellness_tip(mental_condition: str | None) -> list[str]:
    if not mental_condition:
        return []
    return WELLNESS_TIPS.get(mental_condition, [])


def build_export_frames(solution: pd.DataFrame, meals: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    meal_rows = []
    for meal_name, meal_df in meals.items():
        export_df = meal_df.copy()
        export_df.insert(0, "Meal", meal_name)
        meal_rows.append(export_df)

    meal_plan = pd.concat(meal_rows, ignore_index=True) if meal_rows else pd.DataFrame()
    return solution.copy(), meal_plan
