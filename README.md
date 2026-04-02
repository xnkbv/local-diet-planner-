# Personalized Nepali Diet Planner

This project has been converted from a single notebook into a small app with separate files for the CSV dataset, diet optimization logic, and CSV analysis.

## Structure

- `app.py` runs the Streamlit interface.
- `diet_planner/` contains data loading, analysis, optimization, and export helpers.
- `data/nepali_foods.csv` stores the nutrition dataset.
- `FYP - Local.ipynb` is left in place as the original source notebook.

## Run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the app:

```bash
streamlit run app.py
```

Or on Windows, just double-click:

```bash
run_webapp.bat
```

The app opens in your browser as a local web app at `http://127.0.0.1:8501`.

If double-clicking the batch file opens a VS Code preview instead of a real browser, run this from a terminal:

```bash
python launch_webapp.py
```

## What changed

- The nutrition data now lives in a real CSV file.
- The optimization logic is split into Python modules instead of notebook cells.
- The UI has two clear sections:
  - `Meal Planner` for profile-based plan generation
  - `CSV Analysis` for exploring the dataset

## Notes

- The optimizer uses PuLP and the bundled CBC solver.
- If the plan is infeasible, add more groceries or choose a less restrictive goal.
