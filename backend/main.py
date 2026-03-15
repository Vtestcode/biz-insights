"""
BizInsights — FastAPI application entry point.

This module creates the app, configures CORS, mounts routers, and serves
the pre-built React frontend as static files.

Run locally:
    uvicorn backend.main:app --reload --port 8000

On Heroku the Procfile runs:
    web: uvicorn backend.main:app --host=0.0.0.0 --port=${PORT:-8000}
"""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routers import upload, insights, query

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)

# ── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="BizInsights",
    description="AI-powered business data analyzer",
    version="1.0.0",
)

# CORS — allow the React dev server (localhost:5173) during development
# and any origin in production (the SPA is served from the same origin).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────────────
app.include_router(upload.router)
app.include_router(insights.router)
app.include_router(query.router)


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/api/health")
async def health():
    return {"status": "ok"}


# ── Serve React frontend ────────────────────────────────────────────────────
# The built React app lives in frontend/dist/.  We mount it LAST so that
# /api routes take priority.  For any path that doesn't match an API route
# or a static asset, we return index.html (SPA client-side routing).

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"

if FRONTEND_DIR.is_dir():
    # Serve static assets (JS, CSS, images)
    app.mount(
        "/assets",
        StaticFiles(directory=FRONTEND_DIR / "assets"),
        name="static-assets",
    )

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        """Serve index.html for all non-API, non-asset routes (SPA fallback)."""
        # Check if the requested file exists in dist/
        file_path = FRONTEND_DIR / full_path
        if file_path.is_file():
            return FileResponse(file_path)
        # Otherwise, return index.html for client-side routing
        return FileResponse(FRONTEND_DIR / "index.html")
else:
    logger.warning(
        "Frontend build not found at %s. "
        "Run 'cd frontend && npm install && npm run build' to build the UI.",
        FRONTEND_DIR,
    )

    @app.get("/")
    async def no_frontend():
        return {
            "message": "BizInsights API is running. Frontend not built yet.",
            "docs": "/docs",
        }
