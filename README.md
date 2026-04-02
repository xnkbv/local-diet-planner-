# NutriNepal

NutriNepal is a medically-aware Nepali diet planner built with Streamlit, Pandas, and PuLP. It optimizes ingredient grams first and then maps the results into real Nepali dishes for breakfast, lunch, and dinner.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app also works with:

```bash
python launch_webapp.py
```

## Structure

- `app.py` contains the Streamlit UI.
- `data/nepali_foods.csv` contains the nutrition dataset with the required schema.
- `diet_engine/` contains dataset loading, requirement calculation, LP model construction, solving, meal mapping, and reporting.
- `dishes.py` contains the Nepali dish library used after optimization.
- `diet_planner.ipynb` mirrors the engine flow in notebook form.

## Notes

- Solver: PuLP CBC bundled with `pulp`
- Runtime dependencies: `pandas`, `numpy`, `pulp`, `streamlit`
- The app is a planning tool, not a diagnostic system
