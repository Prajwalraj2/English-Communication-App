"""
Conversations Module
====================

WHAT IT IS:
-----------
AI conversation management module - the CORE feature of the app.
Handles practice sessions between users and AI.

WHY IT'S IMPORTANT:
-------------------
This is where learning happens - users practice English through
AI-powered conversations with real-time feedback.

WHAT IT DOES:
-------------
Exports the conversations router for inclusion in the main API.
"""

from app.api.v1.conversations.router import router

__all__ = ["router"]
