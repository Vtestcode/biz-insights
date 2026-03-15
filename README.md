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

## Heroku Deployment

This project needs both the backend and frontend during deployment:

- `Python` buildpack for FastAPI
- `Node.js` buildpack to build the React frontend into `frontend/dist`

If the Node.js build step is missing, Heroku will run the API but the browser will show:

```json
{"message":"BizInsights API is running. Frontend not built yet.","docs":"/docs"}
```

### 1. Create or link the app

```powershell
Set-Location "c:\VS Code\Biz insights"
& "C:\Program Files\Heroku\bin\heroku.cmd" login
& "C:\Program Files\Heroku\bin\heroku.cmd" create biz-insights
```

If the app already exists:

```powershell
& "C:\Program Files\Heroku\bin\heroku.cmd" git:remote -a biz-insights
```

### 2. Set buildpacks

```powershell
& "C:\Program Files\Heroku\bin\heroku.cmd" buildpacks:clear -a biz-insights
& "C:\Program Files\Heroku\bin\heroku.cmd" buildpacks:add -a biz-insights heroku/nodejs
& "C:\Program Files\Heroku\bin\heroku.cmd" buildpacks:add -a biz-insights heroku/python
```

### 3. Set environment variables

```powershell
& "C:\Program Files\Heroku\bin\heroku.cmd" config:set OPENAI_API_KEY="sk-..." -a biz-insights
```

Optional:

```powershell
& "C:\Program Files\Heroku\bin\heroku.cmd" config:set OPENAI_MODEL="gpt-4o-mini" -a biz-insights
& "C:\Program Files\Heroku\bin\heroku.cmd" config:set MAX_SAMPLE_ROWS=50 -a biz-insights
& "C:\Program Files\Heroku\bin\heroku.cmd" config:set MAX_UPLOAD_MB=50 -a biz-insights
```

### 4. Deploy

```powershell
git add .
git commit -m "Prepare Heroku deploy"
git push heroku main
```

If your local branch is `master`, use:

```powershell
git push heroku master
```

### 5. Open and inspect logs

```powershell
& "C:\Program Files\Heroku\bin\heroku.cmd" open -a biz-insights
& "C:\Program Files\Heroku\bin\heroku.cmd" logs --tail -a biz-insights
```

### Why this works

The root `package.json` includes a `heroku-postbuild` script that runs:

```bash
npm install --include=dev --prefix frontend && npm run build --prefix frontend
```

That produces `frontend/dist`, which FastAPI serves in production.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/upload` | Upload CSV/JSON and return dataset profile |
| `POST` | `/api/insights` | Generate AI insights, KPIs, and chart specs |
| `POST` | `/api/query` | Ask a natural-language question about a dataset |
| `GET` | `/api/datasets/{id}/profile` | Re-fetch a dataset profile |

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | Model used for analysis |
| `MAX_SAMPLE_ROWS` | No | `50` | Max sample rows included in prompts and previews |
| `MAX_UPLOAD_MB` | No | `50` | Max upload size in MB |
| `PORT` | No | `8000` | Server port |

---

## License

MIT
