"""
Authentication Module
=====================

WHAT IT IS:
-----------
Complete authentication package including schemas, service, and router.
This module handles all user authentication and authorization flows.

WHY IT'S IMPORTANT:
-------------------
Authentication is the gateway to the application. Proper auth ensures:
- Only legitimate users access the system
- User data is protected
- Sessions are managed securely
- Password security best practices are followed

WHAT IT DOES:
-------------
Exports the auth router for inclusion in the main API.
The router provides endpoints for:
- Registration
- Login
- Token refresh
- Logout
- Password management
"""

from app.api.v1.auth.router import router

__all__ = ["router"]
