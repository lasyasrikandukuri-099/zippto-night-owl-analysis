# Streamlit dashboard

From the repository root:

```bash
python src/analyze.py
streamlit run dashboard/app.py
```

The app needs the locally generated `outputs/cleaned_delivered_orders_since_launch.csv` and `data/raw/experiment_assignment.csv`. These row-level files are intentionally excluded from Git. The dashboard includes city, hour-band, week, and experiment-group filters; KPI cards; charts; order drill-down; and a deterministic Ask the Data panel.
