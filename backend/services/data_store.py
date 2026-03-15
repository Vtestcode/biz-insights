"""
In-memory data store for uploaded datasets.

⚠️  DATA IS EPHEMERAL.
This module keeps DataFrames and metadata in a plain Python dictionary inside
the FastAPI process.  When the dyno restarts, scales, or redeploys, all data
is lost.  This is intentional — the app is designed for "upload → analyze →
export" workflows, not long-term storage.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class DatasetEntry:
    dataset_id: str
    filename: str
    df: pd.DataFrame
    profile: dict[str, Any] = field(default_factory=dict)


# ── Module-level store (shared across the single-process Uvicorn worker) ─────
_store: dict[str, DatasetEntry] = {}


def create_dataset(filename: str, df: pd.DataFrame) -> str:
    """Register a new DataFrame and return its unique dataset_id."""
    dataset_id = uuid.uuid4().hex[:12]
    _store[dataset_id] = DatasetEntry(
        dataset_id=dataset_id,
        filename=filename,
        df=df,
    )
    return dataset_id


def get_dataset(dataset_id: str) -> DatasetEntry | None:
    """Return the DatasetEntry or None if not found."""
    return _store.get(dataset_id)


def set_profile(dataset_id: str, profile: dict[str, Any]) -> None:
    """Attach a computed profile to an existing dataset."""
    entry = _store.get(dataset_id)
    if entry:
        entry.profile = profile


def delete_dataset(dataset_id: str) -> bool:
    """Remove a dataset from memory.  Returns True if it existed."""
    return _store.pop(dataset_id, None) is not None


def list_datasets() -> list[str]:
    """Return all active dataset IDs (mainly for debugging)."""
    return list(_store.keys())
