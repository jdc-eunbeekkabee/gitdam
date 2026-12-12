# 작업 인계 및 기억할 내용

최종 갱신: 2026-12-12. 새 작업 전 이 문서와 `AGENTS.md`, 실제 Git 상태를 함께 확인한다.
이 문서는 프로젝트 맥락이며 이후 사용자 지시가 우선한다. 키·토큰 값은 절대 기록하지 않는다.

## 최신 Git 정리

<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
- 최신 완료: `8f6f40b` URL 수집 연결, `ab708ee` 챕터·Qwen 소설 생성 연결, `f64618d` 최신 main(`8f435a4`) 병합, `9431e6f` 소설 일반 텍스트 응답 처리. 실제 Git 로그가 우선이며 원격 push는 하지 않았다.
- `uv sync --locked` 완료 후 실제 MongoDB를 사용하는 백엔드 전체 테스트 **90개 통과**, Starlette TestClient 의존성 관련 경고 1개. 기존 bcrypt 미설치로 인한 전체 테스트 차단은 해소됐다. 프론트는 origin/main과 동일하며 직접 수정하지 않았다.
- 최종 실제 생성: TEMP의 `gitdam-folktale-text-run/novel.txt`, 제목 `구름산 동화방의 비밀`, 10장. 최종 출력의 영문 식별자 0개, 목표 600~1000자 범위 밖인 장은 9개다. `quality_review.json`에 장별 길이·영문 식별자를 기록한다. 분량 조정과 의미·사실성 검토는 남아 있으며 그림은 생성하지 않았다.
- JSON 형식은 사실 요약·기획에 사용하고 소설 본문은 일반 텍스트로 생성한다. 기술명이 남으면 별도 문체 보정을 한 번 시도하고 결과의 품질 상태를 별도로 표시한다. 소설 생성 성공을 사실성 검토 완료로 취급하지 않는다.

- 후속 요청의 URL 수집 연결을 `8f6f40b`에 커밋했다. 이어서 실제 `cluster_commits`, OpenRouter 클라이언트·팩토리, 사실 요약·전체 설정·장별 소설·프레임, 그림 없는 `app.llm.generate_text` CLI를 구현했다. `CollectedHistory`·`StoryCluster` 내부 확장으로 사건과 근거를 전달하며 공개 API 스키마·프론트·의존성은 변경하지 않았다.
- 장 수는 사건을 보존하면서 기본 10장·최대 15장을 목표로 한다. 교차하는 PR 범위는 합치고 사건이 부족하면 장 수를 줄인다. 전체 커밋을 한 번씩 배정하고 긴 문서도 조각별로 모두 요약한다. 과도한 기획 입력은 명시적으로 중단한다.
- OpenRouter 전송은 자동 승인 검토가 명시적 동의 부족으로 한 번 거절했으며, 사용자가 gitdam 커밋·작성자·PR·이슈의 마스킹된 개발 기록 전송과 요금 발생을 명시적으로 승인한 뒤 실제 실행했다.
- 실제 대상 `jdc-eunbeekkabee/gitdam`: 기준 SHA `8f435a41f1e656884c3583181cf4e537a0208dff`, 커밋 18개·PR 9개·사건 10개. 설정 모델 `qwen/qwen3.7-flash`로 10장 초안을 생성했다. 첫 초안은 기술명이 많아 한국 전래동화 배경·한국어 이름을 강화하고 영문 식별자 검증을 추가했다. 단일 객체 배열 응답과 이중 이스케이프 문단도 처리한다.
- 결과는 TEMP의 `gitdam-api-text-run`(최초 초안)과 `gitdam-folktale-text-run`(문체 보완 실행)에 보관하며 Git에 추가하지 않는다. CLI는 입력·모델 해시가 같은 `--resume`을 지원한다. 생성 성공과 의미·사실성 검토 통과는 구분한다.
- API는 장별 글을 저장한 뒤 그림 단계로 넘어간다. 그림 생성기는 여전히 미구현이며 기존 동작상 이미지 실패를 건너뛰고 DONE이 될 수 있다. 실제 인증·MongoDB·MinIO를 포함한 웹 전체 통합 실행은 아직 별도 확인이 필요하다.
- 관련 오프라인 테스트 69개와 변경 파일 Ruff 검사를 통과했다. 영문 식별자는 별도 문체 보정 호출로 줄이고 남은 식별자·목표 분량 여부는 CLI의 `quality_review.json`에 표시한다. 문체 문제를 근거·형식 오류와 구분하며 의미 검토는 완료로 표시하지 않는다.

<<<<<<< HEAD
=======
<<<<<<< HEAD
- 사용자 요청으로 새 URL 수집 CLI·Qwen 책 생성 CLI와 관련 테스트·문서를 `feat/llam-rag`에 커밋하고 최신 `origin/main`을 병합한다. 실제 완료 상태는 Git 로그를 확인한다.
=======
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
- 후속 사용자 요청으로 Git URL 제출 API의 `fetch_history()`를 REST 수집기에 연결했다. API에서 확인한 SHA 고정, worker thread 실행, 요청별 임시 파일 정리, 사용자 토큰 우선 및 명시적 비공개 접근을 적용했다. 프론트·공통 스키마·의존성은 변경하지 않았다.
- 수집 결과를 기존 `RepoHistory`로 변환한다. 사건·RAG 파일 영구 보관은 CLI 사용 시 지원하며 API 어댑터의 임시 결과는 정리한다. 챕터 묶기·LLM 생성·그림 생성의 미구현 함수는 남아 있다.
- 수집 연결과 기존 검증 테스트는 외부 API·MongoDB 없이 `--noconftest`로 실행한다. 전체 API 통합 실행 확인과 구분한다.

- 사용자 요청으로 새 URL 수집 CLI·Qwen 책 생성 CLI와 관련 테스트·문서를 `feat/llam-rag`의 `3285e82`에 커밋했다. `origin/main`의 `9069c3d`를 병합하며 프론트 add/add 충돌 13개는 최신 main의 인증·동화 API 연결 코드를 유지해 해결했다.
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> 8f6f40b (feat: Git URL 입력을 REST 수집기에 연결)
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
- 커밋 전 관련 테스트 40개 통과. 시스템 Python 전체 테스트는 `pymongo` 미설치로 수집 단계에서 실패했다.
- 병합 후 프론트 API 테스트 20개 통과. 백엔드 가상환경의 전체 테스트는 main에서 추가된 `bcrypt`가 아직 설치되지 않아 conftest 로딩 단계에서 중단됐다. 의존성 동기화 및 MongoDB 준비 후 전체 테스트를 다시 실행해야 한다.
- main에서 API·인증·스키마·파이프라인 변경이 들어왔으므로 아래 이전 구현 상태보다 실제 코드를 우선한다. 원격 push는 요청받지 않았다.
- `backend/.env.local`과 빈 `backend/package-lock.json`은 커밋에서 제외한다.

## 사용자 목표와 담당 경계

- 프로젝트: gitdam, 팀 이름은 은비까비의 옛날옛적에. 정글 1박 2일 해커톤, 4인 팀.
- GitHub URL에서 개발 기록을 수집·전처리하고, 저장소 고유의 개발사를 창작 전래동화로 만든다.
- 사용자는 이후 본인이 LLM 담당이라고 명확히 정정했다. 수집·전처리 기반은 `backend/app/crawler/`, LLM은 `backend/app/llm/`와 `services/storyteller.py`에서 연결한다.
- 수집 담당의 최종 산출물은 LLM·RAG에 바로 넘길 구조화된 데이터다.
- 외부 FastAPI 엔드포인트, 캐싱, 임베딩·벡터 DB, LLM 사실 요약, 동화·이미지 생성은 별도 담당 범위다.
- 디렉토리와 공통 스키마를 임의로 이동·변경하지 않는다.

## 확정된 방향

- 수집은 GitHub REST API를 사용한다. 초기 Git clone 방식은 현재 코드에 남아 있지 않다.
- 최근 50개 또는 100개 제한 없이 기준 SHA에서 도달 가능한 기본 브랜치 전체 커밋이 대상이다.
- PR·이슈가 없으면 정상적인 빈 결과로 처리한다. 이를 이유로 다른 저장소를 요구하지 않는다.
- 동일 PR 소속을 우선 활용한다. 이슈 번호 참조는 해결 관계와 구분하고 파일·시간 기반 묶음은 추정임을 표시한다.
- 봇·merge·작은 수정을 무조건 삭제하지 않는다. 시간상 앞섰다는 이유로 원인이라고 단정하지 않는다.
- LLM 제공자는 Ollama에서 **OpenRouter + Qwen**으로 변경됐다. 사용자가 키를 입력했다고 알렸다.
- 실제 간단 생성 확인 시 `.env`에는 `OPENROUTER_API_KEY`가 있고 모델 설정은 없었다. 모델 카탈로그에서 확인한 `qwen/qwen3.7-flash`를 명시해 실제 호출에 성공했다. 이 모델을 사용자의 영구 기본값으로 확정한 것은 아니다.
- 제안한 키 이름은 `OPENROUTER_API_KEY`, 모델 설정 이름은 `OPENROUTER_MODEL`이다. 비밀 값은 출력하지 않는다.
- 수집·전처리에는 모델 호출이 필요 없다.

## LLM 기획

- 기준 문서: `docs/llm-rag-plan.md`. 수치·스키마 중 제안과 확정 사항을 구분한다.
- 개발 기록이 이야기 내용의 근거다. 기존 동화 줄거리에 개발사를 끼워 맞추지 않는다.
- 《은비 까비의 옛날 옛적에》는 이야기 전달 분위기 참고이며 설정·줄거리를 필수로 쓰지 않는다.
- RAG의 중심은 개발 기록 검색이다. 별도 전래동화 벡터 DB는 MVP 필수가 아니다.
- 전체 사건 사실 요약 → 전체 흐름·세계관·목차 → 장별 근거 검색 → 소설 생성·검토 → 글 확정 → 콘티·그림 순서다.
- 사건 수와 장 수는 다르다. 수집기에서 사건을 임의로 10장으로 줄이지 않는다.
- 세계관·대사·외형은 창작할 수 있지만 기록에 없는 실패·갈등·동기·해결·배포를 사실로 추가하지 않는다.

## 현재 구현

- 추가 실제 실행: Stock-Lab URL에서 REST 수집 → 전처리·검증 → Qwen 전체 사건 요약 → Qwen 콘셉트·주요 사건·목차 → 장별 본문 생성을 완료했다. 콘셉트·본문은 에이전트가 수작업 작성한 것이 아니라 모델 응답이다.
- 새 진입점 `python -m app.crawler <URL> --output <폴더>` 및 `app/crawler/collect.py`를 추가했다. 공개 저장소 전체 커밋·PR·이슈와 맥락을 수집한다. Diff는 미수집이다.
- Stock-Lab 결과: 커밋 758개, PR 216개, 이슈 0개, 사건 200개, 연결된 GitHub 기여자 5명. 미연결 작성자 identity 63개를 실제 사람 수로 세지 않는다.
- Stock-Lab 분석은 `backend/data/crawler/stock-lab/`에 로컬 보관(ignored)한다. 기준 SHA는 `50640082574bfcff77b79b074fd17a98771bb4cf`다. 큰 PR의 커밋 조회 제한으로 pr_commit_links는 partial이다.
- `app/llm/book_demo.py`는 200개 사건을 모두 요약하고 Qwen이 고른 주요 사건 9개로 4장을 생성했다. 나머지 191개는 background_event_ids로 연결하며 모두 본문에 서술한 것은 아니다.
- 실제 Qwen 결과 제목: `Stock Lab: 퀀트 마법사의 여정`, 본문 합본 4,618자. 결과 폴더는 로컬 TEMP의 `gitdam-stock-lab-run`이다.
- 해당 폴더: `result.txt`(전체 결과), `novel.txt`, `event_facts.json`, `book_plan.json`, `chapters.json`, `generation.json`, `quality_review.json`, 단계별 입력·응답·검증 캐시.
- 기록된 모델 호출 25회, 비용 USD 0.02148511. 근거 ID 오류와 기획 형식·순서 오류는 중단 후 Qwen에 재요청했으며 임의로 고쳐 사실로 채택하지 않았다.
- 생성 성공과 품질 통과는 다르다. 본문은 기술 용어가 많고 CH04에 혼합 언어가 있으며 일부 장은 목표 분량을 초과한다. 인물 동기·성능 주장 등 의미·사실 검토는 미완료다. 원본 생성문은 수작업 수정하지 않았다.
- 현재 관련 테스트는 40개 통과. 이 후속 구현·실행에 대해 커밋·push는 아직 하지 않았다.

- 2026-12-12 최신 확인: 현재 `feat/llam-rag`의 HEAD는 `4ee6640`(전래동화 UI 및 이미지 동화책 뷰어 구현)이다. `HEAD..origin/main` 파일 차이는 없었다. 브랜치의 커밋 관계와 코드 내용 일치를 구분하고 실제 상태를 다시 확인한다.
- 프론트 구조 변경: API 호출은 `frontend/src/entities/story/api/story.ts`, 공통 요청은 `frontend/src/shared/api/request.ts`, Story 타입은 `frontend/src/entities/story/model/types.ts`다. 이전 `src/lib/api.ts`, `src/types/story.ts` 경로는 삭제·이동됐다.
- `Story`는 기존 chapters 외에 선택적 `pages: {src, alt, density?}[]`를 추가했다. FE 이미지 계약 제안이며 백엔드 응답과 확정되지 않았다.
- 현재 `StoryReader`는 pages 이미지 FlipBook을 표시한다. chapters 본문만으로는 소설을 표시하지 않고 이미지 미준비 안내를 보여준다. 텍스트 소설 출력 연결은 별도 작업이다.
- `StoryBook`은 GET /api/stories/{id}를 3초 간격, 최대 5분 폴링한다. 로그인·회원가입 UI와 목업 `/stories/preview`가 추가됐다. 이것만으로 실제 인증 기능 완료를 뜻하지 않는다.
- 홈 URL 입력 컴포넌트는 아직 createStory 호출이나 제출 동작이 연결되지 않았다. createStory API 함수 자체는 존재한다.
- 백엔드 POST/GET stories는 현재 501, write_chapter는 NotImplementedError다. Qwen 수동 소설 생성 성공과 웹 전체 흐름 완성을 혼동하지 않는다.

- 문체 참고용 `backend/data/folktales/*.jsonl`은 재생성 가능하므로 ignore한다. 원문 `references.json`은 보존·커밋한다.
- 개발 데이터의 `events.jsonl`, `documents.jsonl`은 현재 검증기와 HandoffDataset이 읽는 필수 전달 파일이므로 추적을 유지한다.

- `backend/app/llm/smoke.py`: 기존 E0001과 근거 문서·동화 문체 참고로 짧은 소설 생성 실제 확인 완료. OpenRouter의 `qwen/qwen3.7-flash` 호출 성공, 결과 `finish_reason: stop`.
- 확인 결과 파일은 로컬 TEMP의 `gitdam-novel-check/novel.txt`, 근거·사용량 메타데이터는 같은 폴더 `generation.json`이다. API 키는 출력·저장하지 않았다.
- 첫 시험은 README의 최종 기능을 초기 사건에 섞어 서술했으므로 README 기능 설명을 입력에서 제거하고 사건 근거만으로 재확인했다. 전체 소설의 사실 검증이 완료된 것은 아니다.
- 이는 기존 수집 데이터로 사건 하나를 생성한 수동 확인이다. FastAPI URL 입력부터 전체 책 생성까지 통합된 기능은 여전히 미구현이며 `write_chapter()`도 미구현이다.

- 사용자 제공 「의좋은 형제」「소가 된 게으름뱅이」「팥죽할멈과 호랑이」를 문체·장면 구성 참고용 RAG 코퍼스로 추가했다.
- 원문: `backend/data/folktales/references.json`, 검색 청크: 같은 폴더 `documents.jsonl`.
- `app/rag/folktales.py`는 원문 보존·청크 생성, `retrieve_style_references()`는 메타데이터 키워드 검색이다. 벡터 검색은 아니다.
- 자료에는 `collection: folktale_style`, `is_development_evidence: false`를 명시한다. 개발 사실 검색과 분리한다.
- 사용자 본문을 보존하고 별도 검색 특징을 작성한다. 기존 동화 줄거리 강제 대응이나 개발자 인품 평가에 사용하지 않는다.

- `rest.py`: REST 목록 페이지네이션, 항목별 수집 상태, 403·429 이후 추가 요청 중단.
- `metadata.py`: 저장소·기준 SHA 메타데이터, 문서 근거 연결, 부모 SHA, 부모 우선 위상 순서 보강.
- `context.py`: Repository·README·Contributors·Languages 재수집과 텍스트 마스킹. 성공한 항목만 교체한다.
- `refresh_metadata.py`: 기존 전달 스냅샷을 입력으로 보강하고 파일·검증 결과를 갱신한다.
- `validate.py`: 전체 커밋 배정, 부모 순서·도달 가능성, 문서·사건·PR·이슈 연결, 파일 간 일치, 청크 누락·내용·출처 검사.
- `handoff.py`: `HandoffDataset`으로 검증된 공통 배경·전체 사건 목록·사건별 근거 조회. 모델 호출·의미 검색은 하지 않는다.
- 자세한 실행·연동 방법: `backend/app/crawler/README.md`.

## 데이터 계약

- 현재 스키마 버전: `1.1`.
- 모든 사건·문서에 `repository_id`(소문자 owner/repo), `snapshot_sha`를 보존한다.
- 문서에는 `event_ids` 배열, `commit_sha`, `pr_numbers`, `issue_numbers`를 명시한다. 단수 `event_id`로 되돌리지 않는다.
- 커밋에는 `parent_shas`, `sequence_index`; 사건에는 `parent_shas_by_commit`, `commit_order_indices`, `sequence_index`가 있다.
- 인덱스는 0부터 시작한다. 위상 순서와 인과관계를 혼동하지 않는다.
- `collection.items`의 상태는 `complete`, `partial`, `failed`, `not_collected`다.
- `complete/count: 0`은 정상 빈 결과이며 `failed/count: 0`과 다르다. 부분 수집 건수는 전체 건수가 아니다.
- README는 기준 SHA에서 읽는다. 저장소 메타데이터·언어·기여자 정보는 조회 시점 자료다.
- 초기 수집 시각 `collected_at`, 항목별 `checked_at`, `metadata_verified_at`을 구분한다.
- PR·이슈 갱신은 현재 기존 본문을 유지하고 번호 집합을 대조한다. 번호 집합이 바뀌면 partial이다. 본문까지 최신화하는 전체 수집기로 오해하지 않는다.
- RAG 청크는 최대 2,000자, 겹침 100자이며 출처·원문 ID·사건 ID를 보존한다. 문자 수는 토큰 수가 아니다.
- `validation.json`의 `ready_for_llm`은 구조·근거 연결 검사 및 P0 수집 완료만 뜻한다. 의미·사실 해석의 보증이 아니다.
- 검색·조회 시 `(repository_id, snapshot_sha)`를 함께 사용한다. 문서 ID만 전역 유일하다고 가정하지 않는다.
- Handoff의 근거 예산 초과 시 `requires_summarization`, `omitted_document_ids`를 반환한다. 생략 원문은 `documents()`로 재조회하며 조용히 버리지 않는다.

## 검증한 샘플

- 대상: `https://github.com/PECS-MATE/pesc-mate.git`.
- 경로: `backend/data/crawler/pesc-mate/`.
- 기준 SHA: `0d03afcf42c3e9355f81cb499d0eff01ee804cb8`.
- 검증 시 커밋 387개, 사건 후보 81개, RAG 청크 394개, PR 0개, 이슈 1개, 기여자 2명.
- 샘플의 모든 사건은 PR 기반이 아닌 휴리스틱 추정이다.
- P0 수집 상태 complete, 부모 누락 0개, `ready_for_llm: true`를 확인했다. 실제 최신 값은 파일에서 다시 읽는다.
- 파일: `analysis.json`, `llm_context.json`, `events.jsonl`, `documents.jsonl`, `manifest.json`, `validation.json`, 사용 안내 README.
- 사용자가 명시적으로 요청한 전달 스냅샷은 커밋했다. `backend/data/crawler/.gitignore`는 이 파일들만 예외로 허용한다.
- API 키는 `.env`에만 둔다. GitHub 키는 `GITHUB_TOKEN`이다. `github_api`는 코드에서 읽지 않는다.
- 환경변수 우선, 다음 `backend/.env`, 루트 `.env` 순서로 읽는다. 현재 파일 기반 경로에서는 `GITHUB_TOKEN`을 읽는다.
- 인증된 GitHub REST 접근 확인 결과 한도는 당시 5,000회였다. 잔여량과 권한은 실행 시 다시 확인한다.

## Git 상태와 규칙

- 현재 작업 브랜치: `feat/llam-rag`. 철자가 llam이며 임의로 llm으로 바꾸지 않는다.
- origin: `https://github.com/jdc-eunbeekkabee/gitdam.git`.
- 마지막 확인된 push: `75170f9`까지 origin/feat/llam-rag에 반영, 당시 로컬·원격 차이 0.
- 커밋: `b5b7e94` P0 메타데이터, `d79db7a` 수집 보강·검증, `75170f9` LLM 사건별 입력 어댑터.
- 이번 문서 저장 자체로 추가 커밋·push·PR 생성을 요청한 것은 아니다.
- main 직접 push 금지, 작업 브랜치와 PR 사용, Squash and merge. 공유 브랜치 force push 금지.
- Conventional Commits: `타입: 요약`, 한글 허용, 50자 이내, 마침표 없음. 작고 기능별인 커밋.
- `.env`, API 키, 빌드 산출물은 커밋하지 않는다. `git add .`보다 필요한 파일만 선택한다.
- VS Code 동기화가 pull --rebase를 먼저 실행해 미커밋 변경으로 실패했던 적이 있다.
  당시 어댑터를 커밋하고 fetch로 원격 상태 확인 후 push해 해결했다. 무조건 stash·reset하지 않는다.
- 리뷰·담당자·코드 프리즈 등 전체 팀 규칙은 `AGENTS.md`를 참고한다.

## 실행 및 남은 일

`backend`에서:

```powershell
python -m app.crawler.refresh_metadata data/crawler/pesc-mate
python -m app.crawler.validate data/crawler/pesc-mate
python -m pytest tests/test_crawler_metadata.py tests/test_crawler_context.py tests/test_crawler_validation.py tests/test_crawler_handoff.py -q
```

- 마지막 전체 관련 테스트는 25개 통과. 마지막 push 전 어댑터 테스트 4개를 다시 확인했다.
- 새 URL CLI는 이후 구현해 Stock-Lab으로 실제 실행했다. `python -m app.crawler <URL> --output ...`로 수집하고 `python -m app.llm.book_demo ...`로 생성한다.
- refresh_metadata는 여전히 기존 스냅샷 보강용이며, 새 수집은 collect.py가 맡는다.
- 다음 보강 후보는 문체·혼합 언어·분량 및 사실성 검토, DTO 확정, 웹 생성 엔드포인트와 화면 연결이다.
- 상세 Diff·트리·리뷰·릴리스는 P1, Actions·브랜치는 P2. API 접근 확인과 실제 수집 구현을 구분한다.
- OpenRouter 호출·Qwen 모델 선택·토큰 예산·구조화 출력은 LLM 담당과 맞춰야 한다.
