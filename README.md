# BizInsights - AI-Powered Business Data Analyzer

BizInsights is a web app for exploring business datasets with AI. Upload a CSV or JSON file, get an instant profile of the data, generate KPI ideas and chart suggestions, and ask natural-language questions about the dataset from the browser.

---

## What It Can Do

- Upload `.csv` and `.json` files from the UI.
- Profile datasets automatically with row count, column count, sample rows, and per-column stats.
- Detect common column types such as numeric, categorical, and datetime.
- Show useful column-level details such as null counts, distinct counts, top values, and numeric ranges.
- Generate AI-written business insights from the uploaded dataset.
- Suggest business KPIs with names, formulas, and short descriptions.
- Recommend dashboard charts based on the dataset structure.
- Render chart suggestions in the frontend as bar, line, pie, scatter, area, and histogram-style visuals.
- Answer natural-language questions about the uploaded data.
- Return structured query results as both a text answer and a result table.
- Suggest a chart for a question when a visualization would help.
- Serve the React frontend directly from the FastAPI backend after the frontend is built.

---

## Typical Workflow

1. Upload a CSV or JSON dataset.
2. Review the dataset summary and column profile.
3. Open the `Insights` tab to generate AI findings and KPI suggestions.
4. Open the `Dashboard` tab to view suggested charts.
5. Open the `Ask` tab to query the data in plain English.


---

## Important Limitations

- Uploaded data is stored only in server memory using a `dataset_id`.
- If the server restarts, redeploys, or the hosting dyno resets, uploaded datasets are lost.
- The app is designed for short-lived analysis sessions, not long-term storage.
- Question answering uses a constrained set of safe pandas-style operations rather than arbitrary code execution.
- Supported upload formats are currently limited to `.csv` and `.json`.

---

## Quick Start (Local Development)

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm if you want to rebuild the frontend
- An OpenAI API key

### 1. Install Python dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set environment variables

```bash
export OPENAI_API_KEY="sk-..."   # Windows: set OPENAI_API_KEY=sk-...
```

### 3. Run the backend

```bash
uvicorn backend.main:app --reload --port 8000
```

Open <http://localhost:8000> in your browser.

### 4. Optional: rebuild the frontend

Only needed if you modify files in `frontend/src`:

```bash
cd frontend
npm install
npm run build
cd ..
```

The FastAPI app serves the built files from `frontend/dist`.

---
