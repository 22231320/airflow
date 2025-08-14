# Ad Performance Analysis System (MVP)

A Streamlit-based system to upload Google Ad Manager CSV exports, validate and analyze performance, detect drops/increases/anomalies, and present an executive dashboard with downloads.

## Quick start

1. Create a virtual environment (optional) and install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the app:

```bash
streamlit run app/main.py
```

3. Open the provided local URL and upload your CSV.

## Features

- CSV upload with column mapping and validation
- Day-over-day drop/increase detection with severity levels
- Time-series anomaly detection (IsolationForest)
- Executive summary dashboard and trend charts
- Top gainers/losers by revenue
- 7-day simple revenue forecast (Holt-Winters)
- Recommendations based on detected signals
- Export alerts CSV and Excel report

## Notes

- Large files (up to ~100MB) are supported; ensure sufficient memory.
- Column names are auto-mapped using common Google Ad Manager aliases.
- For PDF exports and advanced integrations, extend in future phases.
