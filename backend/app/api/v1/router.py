"""
API v1 Router — mount tất cả endpoint routers.
"""

from fastapi import APIRouter

from backend.app.api.v1.endpoints import analysis, reports, upload

api_router = APIRouter()

# Upload & pipeline
api_router.include_router(upload.router)

# Report retrieval
api_router.include_router(reports.router)

# Documents, history, settings, auth
api_router.include_router(analysis.router)
