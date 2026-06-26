"""
API Version 1 Router
====================

WHAT IT IS:
-----------
Main router that combines all API v1 endpoint modules into a single router.
This is the central aggregation point for all v1 API routes.

WHY IT'S IMPORTANT:
-------------------
1. Versioning: Allows /api/v1 prefix for all routes
2. Organization: Groups related endpoints under one router
3. Flexibility: Easy to add/remove modules
4. Future-proofing: Can create /api/v2 without breaking v1

WHAT IT DOES:
-------------
- Imports all module routers (auth, users, conversations, etc.)
- Combines them into single api_router
- Each module maintains its own prefix and tags

Adding New Modules:
1. Create module in app/api/v1/module_name/
2. Create router.py with endpoints
3. Import and include router here
"""

from fastapi import APIRouter

from app.api.v1.auth.router import router as auth_router
from app.api.v1.content.router import router as content_router
from app.api.v1.conversations.router import router as conversations_router
from app.api.v1.progress.router import router as progress_router
from app.api.v1.users.router import router as users_router

# Create main API v1 router
api_router = APIRouter()

# Include module routers
# Each module has its own prefix (e.g., /auth, /users)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(conversations_router)
api_router.include_router(content_router)
api_router.include_router(progress_router)

# Future modules will be added here:
# api_router.include_router(gamification_router)
# api_router.include_router(payments_router)
# api_router.include_router(notifications_router)
# api_router.include_router(admin_router)
