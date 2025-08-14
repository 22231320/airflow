# Ad Performance Analysis (Phase 1)

Run locally (no sudo):

1. Install deps
```
pip3 install --user --break-system-packages -r requirements.txt
```

2. Start server
```
PYTHONPATH=$(pwd) uvicorn app.main:app --app-dir $(pwd) --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/ for UI.

Upload CSV(s), then click Analyze to see executive summary, alerts, positives, and unit recommendations.