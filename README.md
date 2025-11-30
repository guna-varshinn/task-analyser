# Task Analyzer — Smart Task Prioritization

## Quick start

1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # on Windows use .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

2. Frontend

Open `frontend/index.html` in your browser. For the frontend to call the backend without CORS issues, run the frontend from the same origin (e.g., serve static files using `python -m http.server` in the `frontend` folder and enable a proxy, or place files into Django static).

## Scoring algorithm (summary)

The scoring algorithm computes a weighted priority score combining urgency, importance, effort (quick-win), and dependency impact. Each factor is normalized to a 0–1 scale, then combined using configurable weights. Strategies (Smart, Fastest, High Impact, Deadline Driven) are implemented as presets with different weightings so users can change the behavior without altering core code.

## Tests

Run tests:

```bash
cd backend
pytest
```
