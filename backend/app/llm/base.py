from typing import Protocol


class ResponseTruncatedError(RuntimeError):
    """모델 응답이 출력 토큰 한도에서 잘렸다. 더 짧게 다시 요청할 수 있다."""


class LLMClient(Protocol):
    """모델 제공자와 관계없이 생성 서비스가 사용하는 인터페이스."""

    async def generate(self, *, system: str, prompt: str) -> str: ...


def create_llm() -> LLMClient:
    """파이프라인이 쓸 LLM 클라이언트를 만든다."""
    from app.crawler.collect import settings
    from app.llm.openrouter import OpenRouterClient

    config = settings()
    return OpenRouterClient(
        api_key=config.get("OPENROUTER_API_KEY", ""),
        model=config.get("OPENROUTER_MODEL", ""),
    )
