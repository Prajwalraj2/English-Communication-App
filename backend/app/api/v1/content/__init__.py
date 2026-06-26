"""
Content Module
==============

WHAT IT IS:
-----------
Learning content management module.
Provides access to Topics, Scenarios, Vocabulary, and Challenges.

WHY IT'S IMPORTANT:
-------------------
Content is what users practice with - this module serves:
- Practice topics and scenarios
- Vocabulary for learning
- Daily engagement challenges

WHAT IT DOES:
-------------
Exports the content router for inclusion in the main API.
"""

from app.api.v1.content.router import router

__all__ = ["router"]
