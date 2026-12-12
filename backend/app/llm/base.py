from typing import Protocol


class LLMClient(Protocol):
    """모델이 정해지면 이 형식에 맞는 클래스를 app/llm/에 추가한다."""

    async def generate(self, *, system: str, prompt: str) -> str: ...


def create_llm() -> LLMClient:
    """파이프라인이 쓸 LLM 클라이언트를 만든다."""
    raise NotImplementedError
