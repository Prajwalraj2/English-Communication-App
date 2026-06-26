"""
Users Module
============

WHAT IT IS:
-----------
User profile and preferences management module.
Handles all user self-service operations.

WHY IT'S IMPORTANT:
-------------------
Allows users to manage their own data - profiles, settings, and account.
Essential for personalization and GDPR compliance.

WHAT IT DOES:
-------------
Exports the users router for inclusion in the main API.
"""

from app.api.v1.users.router import router

__all__ = ["router"]
