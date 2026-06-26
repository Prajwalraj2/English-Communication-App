"""
Progress Module
===============

WHAT IT IS:
-----------
User progress tracking module.
Manages stats, streaks, and learning history.

WHY IT'S IMPORTANT:
-------------------
Progress tracking drives engagement:
- Shows improvement over time
- Motivates with streaks
- Tracks daily goals

WHAT IT DOES:
-------------
Exports the progress router for inclusion in the main API.
"""

from app.api.v1.progress.router import router

__all__ = ["router"]
