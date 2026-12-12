# 소설 생성 간단 확인

## 전체 사건에서 콘셉트·목차·소설 생성

```powershell
# backend에서 실제 수집한 결과를 사용한다. 여러 유료 모델 호출이 실행된다.
python -m app.llm.book_demo data/crawler/stock-lab --model qwen/qwen3.7-flash --output "$env:TEMP/gitdam-stock-lab-run"
```

실행 순서는 전체 사건의 근거 포함 사실 요약 → Qwen의 콘셉트·주요 사건·3~5장 목차 선정
→ 장별 근거 조회와 소설 생성이다. 제공자가 해당 모델을 지원하는지는 실행 시 확인한다.

- `event_facts.json`: 모든 사건의 모델 요약과 인용 문서 ID.
- `book_plan.json`: Qwen이 선정한 콘셉트·주요 사건·목차. 선택되지 않은 사건도 배경 후보 ID로 보존한다.
- `chapters.json`, `novel.txt`: 실제 모델이 생성한 장별 본문과 합본.
- `*.input.json`, `*.response.json`: 단계별 실제 입력·응답. 인증 헤더는 저장하지 않는다.
- `*.validated.json`: 검증 통과한 사건 요약 캐시. 같은 입력·모델일 때 재사용한다.
- `generation.json`: 모델·근거 범위·사용량·기록된 호출 비용. 재개 전 호출과 보정 호출도 포함한다.

사건·근거 ID가 입력에 없으면 채택하지 않으며, 잘못된 근거 응답은 최대 두 번 보정 요청한다.
모델 요약과 본문의 의미·인과관계·사실 해석은 여전히 사람 검토가 필요하다. 선택된 장에서는
사실 요약과 직접 근거를 함께 사용하고, 직접 근거 문자 예산을 넘은 문서는
`summarized_only_document_ids`로 남긴다. 원문은 분석 데이터에 보존된다.

이것은 CLI 실행이며 웹의 POST /stories 엔드포인트를 구현한 것은 아니다.

## 사건 하나로 연결 확인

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
