"""
Pandas-based data profiling utilities.

Computes per-column statistics and returns structured profile data that
feeds both the frontend summary and the LLM prompts.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from backend.config import settings
from backend.models.schemas import ColumnProfile, DatasetProfile


def _classify_dtype(series: pd.Series) -> str:
    """Map a pandas dtype to a human-friendly category."""
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    return "categorical"


def _safe_value(val: Any) -> Any:
    """Convert numpy types to native Python for JSON serialization."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        return round(float(val), 4)
    if isinstance(val, (np.bool_,)):
        return bool(val)
    if isinstance(val, pd.Timestamp):
        return val.isoformat()
    return val


def profile_dataframe(df: pd.DataFrame, dataset_id: str, filename: str) -> DatasetProfile:
    """Compute descriptive statistics for every column in *df*."""
    columns: list[ColumnProfile] = []

    for col in df.columns:
        series = df[col]
        dtype = _classify_dtype(series)

        cp = ColumnProfile(
            name=str(col),
            dtype=dtype,
            null_count=int(series.isna().sum()),
            distinct_count=int(series.nunique()),
        )

        if dtype == "numeric":
            cp.min = _safe_value(series.min())
            cp.max = _safe_value(series.max())
            cp.mean = _safe_value(series.mean())
            cp.median = _safe_value(series.median())
            cp.std = _safe_value(series.std())
        elif dtype == "datetime":
            cp.min = _safe_value(series.min())
            cp.max = _safe_value(series.max())
        else:
            # Top 5 most frequent values for categorical columns
            top = series.value_counts().head(5)
            cp.top_values = [str(v) for v in top.index.tolist()]

        columns.append(cp)

    # Sample rows for preview (convert to safe dicts)
    sample = df.head(settings.max_sample_rows).copy()
    # Replace NaN / NaT with None so JSON serialization works
    sample = sample.where(pd.notna(sample), None)
    sample_rows = sample.to_dict(orient="records")
    # Convert numpy types inside rows
    clean_rows = []
    for row in sample_rows:
        clean_rows.append({k: _safe_value(v) for k, v in row.items()})

    return DatasetProfile(
        dataset_id=dataset_id,
        filename=filename,
        row_count=len(df),
        column_count=len(df.columns),
        columns=columns,
        sample_rows=clean_rows,
    )
