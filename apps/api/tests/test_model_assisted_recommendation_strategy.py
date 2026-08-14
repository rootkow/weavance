import json
from datetime import UTC, date, datetime
from types import SimpleNamespace
from typing import Any, cast
from uuid import uuid4

import pytest
from openai import AsyncOpenAI

from weavance_api.models import Action, Task
from weavance_api.recommendation import (
    RecommendationCandidate,
    RecommendationContext,
    RecommendationDecision,
)
from weavance_api.recommendation.impact_effort import (
    ImpactEffortSelection,
    ModelAssistedImpactEffortStrategy,
)
from weavance_api.schemas.recommendation import ContextSnapshot
from weavance_api.services.recommendations import Candidate, _select_candidate


class FakeResponses:
    def __init__(self, selection: ImpactEffortSelection | None) -> None:
        self.selection = selection
        self.request: dict[str, Any] | None = None

    async def parse(self, **request: Any) -> object:
        self.request = request
        return SimpleNamespace(output_parsed=self.selection)


class FakeOpenAI:
    def __init__(self, selection: ImpactEffortSelection | None) -> None:
        self.responses = FakeResponses(selection)


async def test_model_assisted_strategy_sends_bounded_egress_and_returns_typed_selection() -> None:
    fake_client = FakeOpenAI(
        ImpactEffortSelection(
            candidate_reference="candidate_2",
            estimated_impact="high",
            estimated_effort="low",
        )
    )
    strategy = ModelAssistedImpactEffortStrategy(
        client=cast(AsyncOpenAI, fake_client),
        model="gpt-5.6-luna",
    )

    decision = await strategy.select(
        (
            RecommendationCandidate(
                reference="candidate_1",
                task_title="Reorganize every archive",
                action_description="Open the archive index",
                deadline=None,
                importance="low",
                maximum_minutes=30,
            ),
            RecommendationCandidate(
                reference="candidate_2",
                task_title="Send the signed proposal",
                action_description="Attach the signed file and send it",
                deadline=date(2026, 8, 14),
                importance="high",
                maximum_minutes=5,
            ),
        ),
        context=RecommendationContext(available_minutes=20, easier_requested=True),
    )

    assert decision.candidate_reference == "candidate_2"
    assert decision.strategy_name == "model-assisted-impact-effort"
    assert decision.strategy_version == "1:gpt-5.6-luna"

    request = fake_client.responses.request
    assert request is not None
    assert request["store"] is False
    assert request["reasoning"] == {"effort": "low"}
    assert request["text_format"] is ImpactEffortSelection
    envelope = json.loads(request["input"])
    assert envelope == {
        "goal": "Select one high-impact, low-effort candidate using the 80/20 principle.",
        "available_minutes": 20,
        "easier_requested": True,
        "candidates": [
            {
                "reference": "candidate_1",
                "task": "Reorganize every archive",
                "starting_action": "Open the archive index",
                "deadline": None,
                "importance": "low",
                "maximum_minutes": 30,
            },
            {
                "reference": "candidate_2",
                "task": "Send the signed proposal",
                "starting_action": "Attach the signed file and send it",
                "deadline": "2026-08-14",
                "importance": "high",
                "maximum_minutes": 5,
            },
        ],
    }
    assert "id" not in envelope
    assert all("id" not in candidate for candidate in envelope["candidates"])


async def test_model_assisted_strategy_rejects_unknown_candidate_reference() -> None:
    strategy = ModelAssistedImpactEffortStrategy(
        client=cast(
            AsyncOpenAI,
            FakeOpenAI(
                ImpactEffortSelection(
                    candidate_reference="made_up",
                    estimated_impact="high",
                    estimated_effort="low",
                )
            ),
        ),
        model="gpt-5.6-luna",
    )

    with pytest.raises(ValueError, match="unknown recommendation candidate"):
        await strategy.select(
            (
                RecommendationCandidate(
                    reference="candidate_1",
                    task_title="Send update",
                    action_description="Write the first sentence",
                    deadline=None,
                    importance=None,
                    maximum_minutes=None,
                ),
            ),
            context=RecommendationContext(
                available_minutes=None,
                easier_requested=False,
            ),
        )


async def test_provider_failure_falls_back_to_deterministic_selection() -> None:
    class FailingStrategy:
        async def select(self, *args: object, **kwargs: object) -> object:
            raise TimeoutError

    created_at = datetime(2026, 8, 13, tzinfo=UTC)
    task = Task(
        id=uuid4(),
        source_capture_id=uuid4(),
        source_interpretation_id=uuid4(),
        title="Use the reliable fallback",
        status="active",
        provenance={},
        deadline=None,
        importance=None,
        created_at=created_at,
        updated_at=created_at,
    )
    action = Action(
        id=uuid4(),
        task_id=task.id,
        source_interpretation_id=task.source_interpretation_id,
        description="Take the deterministic next step",
        status="active",
        position=1,
        provenance={},
        duration=None,
        created_at=created_at,
        updated_at=created_at,
    )

    selection = await _select_candidate(
        [Candidate(task=task, action=action)],
        context=ContextSnapshot(),
        strategy=cast(Any, FailingStrategy()),
    )

    assert selection.candidate.task.id == task.id
    assert selection.strategy_name == "transparent-bounded-action"
    assert selection.explanation_factors == [
        {"kind": "fallback", "value": "stable_active_starting_action"}
    ]


async def test_model_decision_becomes_bounded_estimated_explanation() -> None:
    class FixedStrategy:
        async def select(
            self,
            candidates: tuple[RecommendationCandidate, ...],
            *,
            context: RecommendationContext,
        ) -> RecommendationDecision:
            assert len(candidates) == 1
            assert context.available_minutes is None
            return RecommendationDecision(
                candidate_reference=candidates[0].reference,
                estimated_impact="high",
                estimated_effort="low",
                strategy_name="model-assisted-impact-effort",
                strategy_version="1:gpt-5.6-luna",
            )

    created_at = datetime(2026, 8, 14, tzinfo=UTC)
    task = Task(
        id=uuid4(),
        source_capture_id=uuid4(),
        source_interpretation_id=uuid4(),
        title="Send the proposal",
        status="active",
        provenance={},
        deadline=None,
        importance=None,
        created_at=created_at,
        updated_at=created_at,
    )
    action = Action(
        id=uuid4(),
        task_id=task.id,
        source_interpretation_id=task.source_interpretation_id,
        description="Attach and send the signed proposal",
        status="active",
        position=1,
        provenance={},
        duration=None,
        created_at=created_at,
        updated_at=created_at,
    )

    selection = await _select_candidate(
        [Candidate(task=task, action=action)],
        context=ContextSnapshot(),
        strategy=cast(Any, FixedStrategy()),
    )

    assert selection.strategy_name == "model-assisted-impact-effort"
    assert selection.strategy_version == "1:gpt-5.6-luna"
    assert selection.explanation_factors == [
        {"kind": "principle", "value": "80_20"},
        {"kind": "estimated_impact", "value": "high"},
        {"kind": "estimated_effort", "value": "low"},
    ]
    assert selection.reason == (
        "This looks high-impact and low-effort relative to your other active tasks. "
        "Those are estimates based on the task wording."
    )
