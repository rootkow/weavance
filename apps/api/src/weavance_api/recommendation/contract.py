from dataclasses import dataclass
from datetime import date
from typing import Literal, Protocol

Estimate = Literal["low", "medium", "high"]
Importance = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class RecommendationCandidate:
    reference: str
    task_title: str
    action_description: str
    deadline: date | None
    importance: Importance | None
    maximum_minutes: int | None


@dataclass(frozen=True)
class RecommendationContext:
    available_minutes: int | None
    easier_requested: bool


@dataclass(frozen=True)
class RecommendationDecision:
    candidate_reference: str
    estimated_impact: Estimate
    estimated_effort: Estimate
    strategy_name: str
    strategy_version: str


class RecommendationStrategy(Protocol):
    async def select(
        self,
        candidates: tuple[RecommendationCandidate, ...],
        *,
        context: RecommendationContext,
    ) -> RecommendationDecision: ...
