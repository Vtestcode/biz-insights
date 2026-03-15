"""
Natural-language Q&A router.

POST /api/query — accepts a dataset_id and a question, uses OpenAI to
interpret the question, runs safe pandas operations, and returns the
answer with optional chart spec.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from backend.models.schemas import DatasetProfile, QueryRequest, QueryResponse
from backend.services import data_store
from backend.services.profiling import profile_dataframe
from backend.services.query_engine import answer_question

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query", response_model=QueryResponse)
async def query_dataset(req: QueryRequest):
    """Answer a natural-language question about the uploaded dataset."""
    entry = data_store.get_dataset(req.dataset_id)
    if not entry:
        raise HTTPException(404, "Dataset not found. Upload a file first.")

    if not req.question.strip():
        raise HTTPException(400, "Question cannot be empty.")

    # Ensure profile exists
    if entry.profile:
        profile = DatasetProfile(**entry.profile)
    else:
        profile = profile_dataframe(entry.df, req.dataset_id, entry.filename)
        data_store.set_profile(req.dataset_id, profile.model_dump())

    try:
        result = answer_question(entry.df, profile, req.question)
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except Exception as e:
        logger.error("Query failed: %s", e)
        raise HTTPException(500, f"Query failed: {e}")

    return result
