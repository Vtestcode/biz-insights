"""
Natural-language question answering over uploaded data.

The LLM decides which pandas operations to run.  We execute only a
constrained set of safe aggregations — we do NOT eval() arbitrary code.
"""

from __future__ import annotations

import json
import logging
from typing import Any

import numpy as np
import pandas as pd

from backend.config import settings
from backend.models.schemas import ChartSpec, DatasetProfile, QueryResponse
from backend.services.llm_client import chat_json

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a data analyst AI.  The user asks a natural-language question about a
dataset.  You must decide how to answer it using pandas-style operations and
return structured JSON.

Available operations (you specify these; the backend executes them safely):
  - filter: {"column": "...", "op": "==|!=|>|<|>=|<=|contains|isin",
             "value": ... }
  - groupby: {"columns": ["..."], "agg": {"col": "sum|mean|count|min|max|median"}}
  - sort: {"column": "...", "ascending": true|false}
  - head: N  (limit rows)

Return this JSON structure:
{
  "operations": [ ... list of operations to apply in order ... ],
  "answer_text": "A concise 1-3 sentence answer to the question.",
  "chart": {
    "chart_type": "bar|line|pie|scatter|area|histogram",
    "title": "...",
    "x": "<column>",
    "y": "<column>",
    "aggregation": "sum|mean|count|min|max|median",
    "description": "..."
  }
}

- "chart" is optional — only include it if a visualization would help.
- "operations" should reference actual column names from the schema.
- If the question can't be answered from the data, set "operations" to []
  and explain in "answer_text".
- Return ONLY valid JSON.
"""


def _build_user_prompt(profile: DatasetProfile, question: str) -> str:
    col_info = []
    for c in profile.columns:
        entry = f"- {c.name} ({c.dtype}): distinct={c.distinct_count}"
        if c.dtype == "numeric":
            entry += f", min={c.min}, max={c.max}, mean={c.mean}"
        elif c.top_values:
            entry += f", top_values={c.top_values[:5]}"
        col_info.append(entry)

    sample = json.dumps(profile.sample_rows[:5], default=str)

    return (
        f"Dataset: {profile.filename} ({profile.row_count} rows)\n\n"
        f"Columns:\n" + "\n".join(col_info) + "\n\n"
        f"Sample (5 rows):\n{sample}\n\n"
        f"Question: {question}"
    )


# ── Safe operation execution ─────────────────────────────────────────────────

def _safe_value(val: Any) -> Any:
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        return round(float(val), 4)
    if isinstance(val, pd.Timestamp):
        return val.isoformat()
    return val


def _apply_filter(df: pd.DataFrame, op: dict) -> pd.DataFrame:
    col = op.get("column", "")
    if col not in df.columns:
        return df
    operator = op.get("op", "==")
    value = op.get("value")

    if operator == "==":
        return df[df[col] == value]
    if operator == "!=":
        return df[df[col] != value]
    if operator == ">":
        return df[df[col] > value]
    if operator == "<":
        return df[df[col] < value]
    if operator == ">=":
        return df[df[col] >= value]
    if operator == "<=":
        return df[df[col] <= value]
    if operator == "contains":
        return df[df[col].astype(str).str.contains(str(value), case=False, na=False)]
    if operator == "isin":
        if isinstance(value, list):
            return df[df[col].isin(value)]
    return df


def _apply_groupby(df: pd.DataFrame, op: dict) -> pd.DataFrame:
    cols = op.get("columns", [])
    agg_spec = op.get("agg", {})
    if not cols or not agg_spec:
        return df
    # Only use columns that exist
    cols = [c for c in cols if c in df.columns]
    agg_spec = {k: v for k, v in agg_spec.items() if k in df.columns}
    if not cols or not agg_spec:
        return df
    try:
        result = df.groupby(cols, as_index=False).agg(agg_spec)
        return result
    except Exception as e:
        logger.warning("groupby failed: %s", e)
        return df


def _apply_sort(df: pd.DataFrame, op: dict) -> pd.DataFrame:
    col = op.get("column", "")
    if col not in df.columns:
        return df
    ascending = op.get("ascending", True)
    return df.sort_values(col, ascending=ascending)


def _execute_operations(df: pd.DataFrame, operations: list[dict]) -> pd.DataFrame:
    """Apply a sequence of safe operations to the DataFrame."""
    result = df.copy()
    for op in operations:
        if "filter" in op or "column" in op and "op" in op:
            result = _apply_filter(result, op if "column" in op else op.get("filter", {}))
        elif "groupby" in op or "columns" in op:
            inner = op if "columns" in op else op.get("groupby", {})
            result = _apply_groupby(result, inner)
        elif "sort" in op or ("column" in op and "ascending" in op):
            inner = op if "column" in op else op.get("sort", {})
            result = _apply_sort(result, inner)
        elif "head" in op:
            n = op.get("head", 20)
            result = result.head(int(n))
        # Ignore unknown operations for safety
    return result.head(100)  # hard cap for response size


def answer_question(
    df: pd.DataFrame, profile: DatasetProfile, question: str
) -> QueryResponse:
    """Use the LLM to interpret a question, execute safe ops, return results."""
    user_prompt = _build_user_prompt(profile, question)
    raw = chat_json(SYSTEM_PROMPT, user_prompt)

    answer_text = raw.get("answer_text", "I could not determine an answer.")
    operations = raw.get("operations", [])

    # Execute operations on the DataFrame
    if operations:
        try:
            result_df = _execute_operations(df, operations)
        except Exception as e:
            logger.error("Operation execution failed: %s", e)
            result_df = df.head(10)
            answer_text += f" (Note: data operation failed — showing raw sample.)"
    else:
        result_df = df.head(10)

    # Convert result to JSON-safe dicts
    result_rows = result_df.where(pd.notna(result_df), None).to_dict(orient="records")
    clean_rows = [
        {k: _safe_value(v) for k, v in row.items()} for row in result_rows
    ]

    # Parse optional chart spec
    chart = None
    if "chart" in raw and raw["chart"]:
        try:
            chart = ChartSpec(**raw["chart"])
        except Exception:
            logger.warning("Invalid chart spec from LLM: %s", raw.get("chart"))

    return QueryResponse(
        dataset_id=profile.dataset_id,
        question=question,
        answer=answer_text,
        result_table=clean_rows,
        chart=chart,
    )
