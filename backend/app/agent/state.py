from __future__ import annotations
from typing_extensions import TypedDict

class CandidateState(TypedDict): name: str; headline: str; summary: str; skills: list[str]
class JobState(TypedDict): title: str; company: str | None; description: str; location: str | None; url: str | None
class ContactState(TypedDict): name: str | None; role: str | None; channel: str
class MatchAnalysis(TypedDict): score: float; strengths: list[str]; gaps: list[str]; evidence: str | None
class CritiqueState(TypedDict): status: str; errors: list[str]; retries: int; log: list[dict]

class AgentState(TypedDict):
    candidate: CandidateState
    job: JobState
    contact: ContactState
    match_analysis: MatchAnalysis
    drafts: dict[str, str]
    critique: CritiqueState