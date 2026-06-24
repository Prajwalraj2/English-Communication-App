"""
API Package
===========

WHAT IT IS:
-----------
Root package for all API-related code including versioned routers,
shared dependencies, and API utilities.

WHY IT'S IMPORTANT:
-------------------
Provides clean import paths and organizes API code by version.
"""

from app.api.v1.router import api_router

__all__ = ["api_router"]
