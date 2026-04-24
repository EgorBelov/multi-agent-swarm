"""Общее состояние LangGraph-графа."""

from typing import List, TypedDict


class SwarmState(TypedDict):
    topic: str
    messages: List[str]
    research_notes: str
    draft: str
    review_feedback: str
    revision_count: int
    approved: bool
