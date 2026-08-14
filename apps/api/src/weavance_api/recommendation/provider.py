from functools import lru_cache

from weavance_api.config import get_settings
from weavance_api.observability import get_logger
from weavance_api.recommendation.contract import RecommendationStrategy
from weavance_api.recommendation.openai_80_20 import create_openai_strategy

logger = get_logger(__name__)


@lru_cache
def get_recommendation_strategy() -> RecommendationStrategy | None:
    settings = get_settings()
    if settings.recommendation_strategy == "deterministic":
        return None

    api_key = settings.openai_api_key
    if api_key is None:
        logger.warning(
            "recommendation.provider.disabled",
            provider="openai",
            reason="missing_api_key",
        )
        return None

    return create_openai_strategy(
        api_key=api_key.get_secret_value(),
        model=settings.openai_model,
        timeout_seconds=settings.openai_timeout_seconds,
    )
