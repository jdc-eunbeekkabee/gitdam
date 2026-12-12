"""인증 정보나 응답 본문을 오류 로그에 노출하지 않는 OpenRouter 클라이언트."""

import httpx


class OpenRouterClient:
    def __init__(self, *, api_key: str, model: str, transport=None):
        if not api_key or not model:
            raise ValueError("OPENROUTER_API_KEY와 OPENROUTER_MODEL 설정이 필요합니다")
        self._api_key = api_key
        self.model = model
        self._transport = transport
        self.usage: list[dict] = []
        self.last_response = ""

    async def generate(self, *, system: str, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=180, transport=self._transport) as client:
            try:
                response = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={
                        "model": self.model,
                        "max_tokens": 5000,
                        "temperature": 0.4,
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> 4e57338 (fix: 소설 본문을 일반 텍스트로 생성)
                        **(
                            {"response_format": {"type": "json_object"}}
                            if "JSON 객체" in system
                            else {}
                        ),
<<<<<<< HEAD
=======
                        "response_format": {"type": "json_object"},
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
=======
>>>>>>> 4e57338 (fix: 소설 본문을 일반 텍스트로 생성)
                        "reasoning": {"enabled": False},
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
            except httpx.HTTPError:
                raise RuntimeError("OpenRouter 연결 실패") from None
        if response.is_error:
            raise RuntimeError(f"OpenRouter HTTP {response.status_code}")
        try:
            data = response.json()
            choice = data["choices"][0]
            text = choice["message"]["content"]
            if (
                choice.get("finish_reason") != "stop"
                or not isinstance(text, str)
                or not text.strip()
            ):
                raise ValueError
        except (ValueError, KeyError, IndexError, TypeError):
            raise RuntimeError(
                "OpenRouter 응답이 비어 있거나 정상 완료되지 않았습니다"
            ) from None
        self.usage.append(data.get("usage") or {})
        self.last_response = text.strip()
        return text.strip()
