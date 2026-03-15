"""
File upload and dataset initialization router.

POST /api/upload — accepts a single CSV or JSON file, profiles it,
stores the DataFrame in memory, and returns the dataset profile.
"""

from __future__ import annotations

import io
import logging

import pandas as pd
from fastapi import APIRouter, HTTPException, UploadFile, File

from backend.config import settings
from backend.models.schemas import DatasetProfile
from backend.services import data_store
from backend.services.profiling import profile_dataframe

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["upload"])


def _read_file(content: bytes, filename: str) -> pd.DataFrame:
    """Read uploaded bytes into a pandas DataFrame."""
    lower = filename.lower()
    if lower.endswith(".csv"):
        return pd.read_csv(io.BytesIO(content))
    if lower.endswith(".json"):
        return pd.read_json(io.BytesIO(content))
    raise ValueError(f"Unsupported file type: {filename}")


@router.post("/upload", response_model=DatasetProfile)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a CSV or JSON file.

    Returns the dataset profile including dataset_id that the client
    should store and send with all subsequent requests.
    """
    if not file.filename:
        raise HTTPException(400, "No filename provided.")

    # Check extension
    if not (file.filename.lower().endswith(".csv") or file.filename.lower().endswith(".json")):
        raise HTTPException(400, "Only .csv and .json files are supported.")

    # Read content and check size
    content = await file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            413, f"File too large. Max size is {settings.max_upload_mb} MB."
        )

    # Parse into DataFrame
    try:
        df = _read_file(content, file.filename)
    except Exception as e:
        logger.error("Failed to parse uploaded file: %s", e)
        raise HTTPException(400, f"Could not parse file: {e}")

    if df.empty:
        raise HTTPException(400, "The uploaded file contains no data.")

    # Try to infer datetime columns
    for col in df.columns:
        if df[col].dtype == object:
            try:
                converted = pd.to_datetime(df[col], infer_datetime_format=True)
                # Only convert if most values parsed successfully
                if converted.notna().sum() > len(df) * 0.5:
                    df[col] = converted
            except (ValueError, TypeError):
                pass

    # Store in memory
    dataset_id = data_store.create_dataset(file.filename, df)

    # Profile
    profile = profile_dataframe(df, dataset_id, file.filename)
    data_store.set_profile(dataset_id, profile.model_dump())

    logger.info(
        "Uploaded %s → dataset_id=%s (%d rows, %d cols)",
        file.filename, dataset_id, len(df), len(df.columns),
    )
    return profile


@router.get("/datasets/{dataset_id}/profile", response_model=DatasetProfile)
async def get_profile(dataset_id: str):
    """Re-fetch the profile for an already-uploaded dataset."""
    entry = data_store.get_dataset(dataset_id)
    if not entry:
        raise HTTPException(404, "Dataset not found. It may have been lost after a dyno restart.")
    if not entry.profile:
        profile = profile_dataframe(entry.df, dataset_id, entry.filename)
        data_store.set_profile(dataset_id, profile.model_dump())
        return profile
    return DatasetProfile(**entry.profile)
