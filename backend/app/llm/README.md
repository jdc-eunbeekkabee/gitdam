# 소설 생성 간단 확인

## API 연결 및 그림 없는 글 생성

`POST /api/stories`의 수집 이후 단계가 `cluster_commits` → 장별 근거 사실 요약 →
공통 세계관·인물·목차 → 장별 소설 생성으로 연결됐다. `OPENROUTER_API_KEY`와
`OPENROUTER_MODEL`을 환경변수 또는 기존 `.env`에 설정한다. 키는 저장·로그 출력하지 않는다.

사건을 우선 보존하고 교차하는 PR 범위는 같은 장에 넣어 장 사이의 순서 역전을 막는다.
기본 목표는 10장, 사건이 많으면 최대 15장이며 사건이 적으면 분량을 억지로 채우지 않는다.
모든 커밋을 한 번씩 배정한다. 긴 근거도 조각별로 모두 요약하고, 전체 기획 입력이 문자 예산을
초과하면 자료를 조용히 생략하지 않고 중단한다. 이 경우 추가 계층 요약이 후속 작업이다.

그림 없이 생성하려면 다음 CLI를 사용한다. 외부 GitHub·OpenRouter 호출 및 모델 사용 요금이
발생하므로 허용된 저장소만 사용하고 결과는 Git 저장소 밖에 보관한다.

```powershell
# 새 URL 수집부터 글 생성까지
python -m app.llm.generate_text https://github.com/jdc-eunbeekkabee/gitdam.git --output "$env:TEMP/gitdam-api-text-run"
# 검증된 기존 수집 결과 사용. 필요하면 --model로 설정 모델을 덮어쓴다.
python -m app.llm.generate_text data/crawler/stock-lab --output "$env:TEMP/gitdam-stock-text-run"
```

출력: `chapter_sources.json`(전체 SHA·사건 배정), `chapter_facts.json`(근거 인용 요약),
`book_plan.json`(공통 설정·목차), `chapters.json`, `novel.txt`, `generation.json`(모델·사용량).
URL 입력 시 `collection/`에 검증된 수집 결과도 저장한다. 중간 결과는 단계별로 보관하지만
`--resume`으로 동일 입력·모델의 완료된 요약·목차·장부터 재사용할 수 있다. 입력 해시가 다르면
재개를 거부한다. URL 재개는 처음 수집한 스냅샷을 사용하며 최신 HEAD를 재수집하지 않는다.
`generation.json`의 사용량·비용은 마지막 실행 세션에서 기록한 호출 기준이다.

API에서는 장마다 본문을 저장한 뒤 `DRAWING`으로 넘어간다. 그림 생성기는 아직 미구현이다.
기존 파이프라인은 그림 실패를 건너뛰므로 `DONE`이어도 이미지가 비어 있을 수 있다.
실제 로그인·DB·MinIO를 포함한 웹 통합 검증은 별도로 필요하며 프론트는 이번 작업에서 수정하지 않았다.

검증: `python -m pytest --noconftest tests/test_text_generation.py tests/test_pipeline_text.py -q`
(`--noconftest`는 MongoDB·인증용 전역 테스트 fixture를 제외하며 이 테스트는 외부 호출을 하지 않는다.)

생성 성공과 근거 ID 검증은 소설의 의미·인과관계·분량·문체 품질을 보증하지 않는다.
본문에 대한 사람 검토가 필요하다.

## 전체 사건에서 콘셉트·목차·소설 생성

```powershell
# backend에서 실제 수집한 결과를 사용한다. 여러 유료 모델 호출이 실행된다.
python -m app.llm.book_demo data/crawler/stock-lab --model upstage/solar-mini-4-5 --output "$env:TEMP/gitdam-stock-lab-run"
```

실행 순서는 전체 사건의 근거 포함 사실 요약 → 모델의 콘셉트·주요 사건·3~5장 목차 선정
→ 장별 근거 조회와 소설 생성이다. 제공자가 해당 모델을 지원하는지는 실행 시 확인한다.

- `event_facts.json`: 모든 사건의 모델 요약과 인용 문서 ID.
- `book_plan.json`: 모델이 선정한 콘셉트·주요 사건·목차. 선택되지 않은 사건도 배경 후보 ID로 보존한다.
- `chapters.json`, `novel.txt`: 실제 모델이 생성한 장별 본문과 합본.
- `*.input.json`, `*.response.json`: 단계별 실제 입력·응답. 인증 헤더는 저장하지 않는다.
- `*.validated.json`: 검증 통과한 사건 요약 캐시. 같은 입력·모델일 때 재사용한다.
- `generation.json`: 모델·근거 범위·사용량·기록된 호출 비용. 재개 전 호출과 보정 호출도 포함한다.

사건·근거 ID가 입력에 없으면 채택하지 않으며, 잘못된 근거 응답은 최대 두 번 보정 요청한다.
모델 요약과 본문의 의미·인과관계·사실 해석은 여전히 사람 검토가 필요하다. 선택된 장에서는
사실 요약과 직접 근거를 함께 사용하고, 직접 근거 문자 예산을 넘은 문서는
`summarized_only_document_ids`로 남긴다. 원문은 분석 데이터에 보존된다.

이 도구 자체는 별도 CLI 실행이다. 후속 웹 파이프라인 연결은 위의 API 연결 절을 참고한다.

## 사건 하나로 연결 확인

저장된 GitHub API 분석 결과의 사건 하나와 근거 문서, 동화 문체 참고를 OpenRouter의
모델에 전달해 짧은 소설을 생성하는 수동 확인 도구다. 새 URL부터 전체 책 생성까지의
자동 파이프라인을 시험하는 도구는 아니다. 후속 API 연결은 위의 API 연결 절을 참고한다.

`.env` 또는 환경변수에 `OPENROUTER_API_KEY`를 설정한다. 키는 커밋하지 않는다.
`backend`에서 실행한다. 실제 호출에는 모델 이용 비용이 발생할 수 있다.

```powershell
python -m app.llm.smoke data/crawler/pesc-mate --model upstage/solar-mini-4-5 --output "$env:TEMP/gitdam-novel-check"
```

`--model`을 생략하면 `OPENROUTER_MODEL` 설정을 사용한다. 모델 제공 여부는 실행 시 확인한다.
결과는 출력 폴더의 `novel.txt`, 사건·근거 ID·모델·사용량은 `generation.json`에 기록한다.
생성 결과는 Git 저장소 밖에 보관한다. 모델 호출 성공은 사실성이나 목표 분량 준수를 보증하지 않는다.

최초 시험에서 최신 README의 기능을 초기 사건에 섞는 문제가 있어 시험 입력에서는
README 기능 목록을 제외했다. 개발 사실은 해당 사건의 근거 문서에서만 가져오도록 지시한다.
