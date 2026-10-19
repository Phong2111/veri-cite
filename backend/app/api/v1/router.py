"""
API v1 Router — mount tất cả endpoint routers.
"""

from fastapi import APIRouter

from backend.app.api.v1.endpoints import admin, analysis, jobs, notifications, reports, upload

api_router = APIRouter()

# Upload & pipeline
api_router.include_router(upload.router)

# Asynchronous Jobs (SSE & Polling)
api_router.include_router(jobs.router)

# In-app notifications
api_router.include_router(notifications.router)

# Report retrieval
api_router.include_router(reports.router)

# Documents, history, settings, auth
api_router.include_router(analysis.router)

# Admin Panel
api_router.include_router(admin.router)
