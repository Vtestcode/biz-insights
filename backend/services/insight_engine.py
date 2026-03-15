"""
Insight generation via OpenAI.

Takes a dataset profile + sample rows and asks the LLM to return structured
insights, KPI suggestions, and chart specifications.
"""

from __future__ import annotations

import json
import logging

from backend.models.schemas import (
    ChartSpec,
    DatasetProfile,
    InsightItem,
    InsightsResponse,
    KPISuggestion,
)
from backend.services.llm_client import chat_json

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a senior business analyst AI.  You receive a dataset schema, column
statistics, and sample rows.  Your job is to produce structured JSON output
with the following keys:

{
  "insights": [
    {"title": "...", "description": "..."}
  ],
  "kpis": [
    {"name": "...", "formula": "...", "description": "..."}
  ],
  "suggested_charts": [
    {
      "chart_type": "bar|line|pie|scatter|area|histogram",
      "title": "...",
      "x": "<column name for x-axis / dimension>",
      "y": "<column name for y-axis / metric>",
      "aggregation": "sum|mean|count|min|max|median",
      "description": "..."
    }
  ]
}

Rules:
- Provide 3-6 narrative insight items that highlight trends, anomalies,
  distributions, or notable patterns in the data.
- Suggest 3-5 KPIs that a business user would find actionable.
- Suggest 3-6 chart specifications.  Each chart must reference actual column
  names from the schema.  Pick chart types that best suit the data types
  (e.g., bar for categorical×numeric, line for time-series, pie for
  proportions, scatter for correlations).
- Keep descriptions concise (1-2 sentences).
- Return ONLY valid JSON, no markdown or explanations outside the JSON.
"""


def _build_user_prompt(profile: DatasetProfile) -> str:
    """Build the user-side prompt with schema, stats, and sample rows."""
    col_info = []
    for c in profile.columns:
        entry = f"- {c.name} ({c.dtype}): nulls={c.null_count}, distinct={c.distinct_count}"
        if c.dtype == "numeric":
            entry += f", min={c.min}, max={c.max}, mean={c.mean}, median={c.median}"
        elif c.dtype == "datetime":
            entry += f", min={c.min}, max={c.max}"
        elif c.top_values:
            entry += f", top_values={c.top_values[:5]}"
        col_info.append(entry)

    sample_json = json.dumps(profile.sample_rows[:10], default=str, indent=2)

    return (
        f"Dataset: {profile.filename}\n"
        f"Rows: {profile.row_count}, Columns: {profile.column_count}\n\n"
        f"Column profiles:\n" + "\n".join(col_info) + "\n\n"
        f"Sample rows (first 10):\n{sample_json}"
    )


def generate_insights(profile: DatasetProfile) -> InsightsResponse:
    """Call the LLM and parse the structured insight response."""
    user_prompt = _build_user_prompt(profile)
    raw = chat_json(SYSTEM_PROMPT, user_prompt)

    # Parse with safe defaults if keys are missing
    insights = [
        InsightItem(**item) for item in raw.get("insights", [])
    ]
    kpis = [
        KPISuggestion(**item) for item in raw.get("kpis", [])
    ]
    charts = []
    for spec in raw.get("suggested_charts", []):
        try:
            charts.append(ChartSpec(**spec))
        except Exception:
            logger.warning("Skipping invalid chart spec: %s", spec)

    return InsightsResponse(
        dataset_id=profile.dataset_id,
        insights=insights,
        kpis=kpis,
        suggested_charts=charts,
    )
