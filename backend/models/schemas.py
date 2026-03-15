"""
Pydantic request / response models used across routers and services.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Upload ───────────────────────────────────────────────────────────────────

class ColumnProfile(BaseModel):
    name: str
    dtype: str                              # "numeric", "categorical", "datetime", "other"
    null_count: int
    distinct_count: int
    min: Optional[Any] = None
    max: Optional[Any] = None
    mean: Optional[float] = None
    median: Optional[float] = None
    std: Optional[float] = None
    top_values: Optional[list[str]] = None  # most frequent values (categorical)


class DatasetProfile(BaseModel):
    dataset_id: str
    filename: str
    row_count: int
    column_count: int
    columns: list[ColumnProfile]
    sample_rows: list[dict[str, Any]]       # first N rows for preview


# ── Insights ─────────────────────────────────────────────────────────────────

class InsightItem(BaseModel):
    title: str
    description: str


class KPISuggestion(BaseModel):
    name: str
    formula: str = ""
    description: str = ""


class ChartSpec(BaseModel):
    chart_type: str = Field(
        ..., description="bar, line, pie, scatter, area, histogram"
    )
    title: str = ""
    x: str = Field(..., description="column name for x-axis / dimension")
    y: str = Field(..., description="column name for y-axis / metric")
    aggregation: str = Field(
        default="sum", description="sum, mean, count, min, max, median"
    )
    description: str = ""


class InsightsResponse(BaseModel):
    dataset_id: str
    insights: list[InsightItem]
    kpis: list[KPISuggestion]
    suggested_charts: list[ChartSpec]


# ── Query ────────────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    dataset_id: str
    question: str


class QueryResponse(BaseModel):
    dataset_id: str
    question: str
    answer: str
    result_table: list[dict[str, Any]] = Field(default_factory=list)
    chart: Optional[ChartSpec] = None


# ── Generic ──────────────────────────────────────────────────────────────────

class InsightsRequest(BaseModel):
    dataset_id: str


class ErrorResponse(BaseModel):
    detail: str
