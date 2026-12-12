# 소설 생성 간단 확인

저장된 GitHub API 분석 결과의 사건 하나와 근거 문서, 동화 문체 참고를 OpenRouter의
Qwen에 전달해 짧은 소설을 생성하는 수동 확인 도구다. 새 URL부터 전체 책 생성까지의
자동 파이프라인이나 FastAPI 엔드포인트가 연결된 것은 아니다.

`.env` 또는 환경변수에 `OPENROUTER_API_KEY`를 설정한다. 키는 커밋하지 않는다.
`backend`에서 실행한다. 실제 호출에는 모델 이용 비용이 발생할 수 있다.

```powershell
python -m app.llm.smoke data/crawler/pesc-mate --model qwen/qwen3.7-flash --output "$env:TEMP/gitdam-novel-check"
```

`--model`을 생략하면 `OPENROUTER_MODEL` 설정을 사용한다. 모델 제공 여부는 실행 시 확인한다.
결과는 출력 폴더의 `novel.txt`, 사건·근거 ID·모델·사용량은 `generation.json`에 기록한다.
생성 결과는 Git 저장소 밖에 보관한다. 모델 호출 성공은 사실성이나 목표 분량 준수를 보증하지 않는다.

최초 시험에서 최신 README의 기능을 초기 사건에 섞는 문제가 있어 시험 입력에서는
README 기능 목록을 제외했다. 개발 사실은 해당 사건의 근거 문서에서만 가져오도록 지시한다.
