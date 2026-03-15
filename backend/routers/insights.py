"""
Insight generation router.

POST /api/insights — takes a dataset_id, calls the OpenAI API with the
dataset profile, and returns structured insights, KPIs, and chart specs.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from backend.models.schemas import DatasetProfile, InsightsRequest, InsightsResponse
from backend.services import data_store
from backend.services.insight_engine import generate_insights
from backend.services.profiling import profile_dataframe

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["insights"])


@router.post("/insights", response_model=InsightsResponse)
async def get_insights(req: InsightsRequest):
    """Generate AI-powered insights for the given dataset."""
    entry = data_store.get_dataset(req.dataset_id)
    if not entry:
        raise HTTPException(404, "Dataset not found. Upload a file first.")

    # Ensure profile exists
    if entry.profile:
        profile = DatasetProfile(**entry.profile)
    else:
        profile = profile_dataframe(entry.df, req.dataset_id, entry.filename)
        data_store.set_profile(req.dataset_id, profile.model_dump())

    try:
        result = generate_insights(profile)
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except Exception as e:
        logger.error("Insight generation failed: %s", e)
        raise HTTPException(500, f"Insight generation failed: {e}")

    return result
