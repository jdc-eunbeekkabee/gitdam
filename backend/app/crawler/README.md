# 수집 메타데이터 보강

## 웹 API의 URL 입력 연결

`POST /api/stories`는 기존 인증·저장소 접근 확인 후 백그라운드 파이프라인에서
`services.github.fetch_history()`를 통해 이 수집기를 호출한다. API가 확인한 `head_sha`를
고정하여 수집하고 동기 REST I/O는 worker thread에서 실행한다. 사용자 토큰이 우선이며,
없으면 API 설정의 서버 토큰을 사용한다. 비공개 수집은 사용자 토큰이 제공된 요청에만 허용한다.

요청별 임시 폴더에서 전달 파일을 검증하고 기존 `RepoHistory`로 변환한 뒤 임시 파일을 정리한다.
원본 사건·RAG 전달 파일을 계속 보관하려면 CLI의 `--output`을 사용한다. 상세 diff는 수집하지
<<<<<<< HEAD
<<<<<<< HEAD
않으므로 `Commit.files`는 빈 목록이다. 후속 LLM 작업에서 챕터 묶기·OpenRouter 클라이언트·
본문 생성까지 연결했다. 그림 생성은 아직 미구현이며 글 생성 실행은 `backend/app/llm/README.md`를 참고한다.
=======
않으므로 `Commit.files`는 빈 목록이다. 이 연결은 수집 단계 구현이며 챕터 묶기, LLM 클라이언트,
본문·그림 생성의 미구현 함수를 완성하지 않는다.
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
않으므로 `Commit.files`는 빈 목록이다. 후속 LLM 작업에서 챕터 묶기·OpenRouter 클라이언트·
본문 생성까지 연결했다. 그림 생성은 아직 미구현이며 글 생성 실행은 `backend/app/llm/README.md`를 참고한다.
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)

외부 호출 없는 연결 검증: `python -m pytest --noconftest tests/test_github_collection.py tests/test_crawler_collect.py -q`

## 새 URL에서 실제 수집

```powershell
# backend에서 실행
python -m app.crawler https://github.com/Krafton-Jungle-10-Final-Project/Stock-Lab.git --output data/crawler/stock-lab
```

공개 저장소 기본 브랜치의 HEAD를 고정하고 전체 커밋·PR·이슈 목록과 기능 PR의
커밋 연결을 REST API로 수집한다. Repository·README·Contributors·Languages도 수집한다.
기능 PR 우선, 이슈 번호 참조, 인접 시각·메시지 유형 순으로 사건 후보를 만든다.
파일 Diff는 아직 수집하지 않으므로 변경 영역을 추정하지 않는다.
dev/main/develop/master 출발 통합 PR은 문서로 보존하되 기능 사건 그룹화 근거에서는 제외한다.
큰 PR의 250개 커밋 제한·요청 실패는 `pr_commit_links.partial`과 사유로 표시한다.
미연결 작성자는 별도 identity로 보존하며 `total_author_identities`를 사람 수로 해석하지 않는다.
`total_contributors`는 GitHub 계정이 연결된 작성자 수, `repository_contributors`는 API 기여자 프로필이다.
새 Stock-Lab 산출물은 현재 `.gitignore`에 따라 로컬 보관한다.

검증된 전달 파일로 소설을 만드는 실제 실행은 `backend/app/llm/README.md`를 참고한다.

현재 LLM 전달 스냅샷의 사건 구성을 유지하면서 REST API로 부모 관계와 P0 항목의
조회 완료 상태를 확인한다. 새로운 저장소의 사건 생성기는 포함하지 않는다.

`backend`에서 실행:

```powershell
python -m app.crawler.refresh_metadata data/crawler/pesc-mate
python -m pytest tests/test_crawler_metadata.py -q
python -m app.crawler.validate data/crawler/pesc-mate
```

토큰은 환경변수 `GITHUB_TOKEN` 또는 `GH_TOKEN`, `backend/.env`, 루트 `.env`의
`GITHUB_TOKEN` 순서로 읽는다. 토큰과 API 실패 응답 본문은 출력·저장하지 않는다.

## 스키마 1.1

- 모든 사건·문서: `repository_id`(소문자 owner/repo), `snapshot_sha`.
- 모든 문서: `event_ids`, `commit_sha`, `pr_numbers`, `issue_numbers`.
  연결이 없는 자료는 빈 배열 또는 null이다. 기존 단수 `event_id`는 제거한다.
- 커밋 문서와 `analysis.json`의 `commits`: `parent_shas`, `sequence_index`.
  순서는 0부터 시작하는 부모 우선 위상 순서다. 날짜나 인과관계를 뜻하지 않는다.
- 사건: `parent_shas_by_commit`, `commit_order_indices`, `sequence_index`.
  병렬 브랜치가 있는 경우 사건의 커밋 순서 범위는 겹칠 수 있다.
- `collection.items`: 항목별 `status`, `count`, `pages`, `reason`, `checked_at`.
  `complete/count: 0`은 빈 결과이며 `failed/count: 0`과 다르다.
  `partial`은 페이지 일부 수집, 부모 누락, 또는 기존 스냅샷 완료 상태 미검증이다.
  `not_collected`는 이번 구현에서 수집하지 않는 항목이다. 부분 수집 count는 전체 건수가 아니다.

Repository·README·Contributors·Languages를 재수집하고 성공한 항목만 갱신한다.
README는 기준 SHA에서 읽고 나머지는 조회 시점의 저장소 정보다. 개발자 프로필을
갱신해도 분석 범위 내 활동 건수는 유지한다. API 실패 시 기존 데이터와 실패 상태를 보존한다.
PR·이슈는 기존 본문을 유지하며 최신 번호 집합이 달라지면 partial로 표시한다.
`checked_at`은 확인 시각이고 초기 스냅샷의 `collected_at`은 유지한다.
갱신된 항목의 시각과 범위는 `collection.items`의 `checked_at`, `scope`로 확인한다.

기준 SHA의 커밋과 기존 사건의 SHA 집합이 다르면 덮어쓰지 않는다. 커밋 요청 실패 시
기존 데이터 대신 `collection-check.json`에 오류 상태를 기록한다. 403·429 이후에는
추가 API 요청을 중단한다. 세부 Diff·새 챕터 생성·Ollama·임베딩은 이 단계 범위 밖이다.

RAG에서는 `(repository_id, snapshot_sha)`를 항상 필터로 사용하고 `event_ids`로
관련 근거를 조회한다. `document_id`만으로 전역 유일성을 가정하지 않는다.

## LLM 전달 전 검증

갱신 시 원문 연결을 먼저 검사하며 잘못된 사건·SHA 연결이 있으면 기존 파일을 유지한다.
출력 후에는 파일 간 일치와 RAG 청크 보존 여부를 검사해 `validation.json`을 생성한다.
단독 검증 명령은 네트워크와 토큰 없이 실행된다.

- `valid`: 스코프, SHA·사건·문서 연결, 부모 순서, 전체 커밋 배정, 파일 간 일치, 청크 내용·범위 검사 통과.
- `ready_for_llm`: 위 검증 통과 및 P0 수집 항목 모두 complete. PR이 complete/count: 0이면 정상이다.
- `file_sha256`: 검사한 다섯 입력 파일의 해시. 입력이 바뀌면 검증을 다시 실행한다.
- `warnings`: 추정 사건, 본문 잘림, P0 미완료 등. 추정 사건은 LLM 사실 정리와 사람 검토가 필요하다.

단독 검증은 전달 가능하면 종료 코드 0, 오류 또는 P0 미완료면 1을 반환한다.
이 검사는 이야기의 의미·인과관계·사실 해석을 보증하지 않는다.

## LLM 담당자용 데이터 조회

`HandoffDataset`은 로드할 때 파일을 다시 검사하고 요청한 저장소·기준 SHA와 대조한다.
Ollama, 벡터 검색, 장 구성은 실행하지 않는다.

```python
import json
from pathlib import Path
from app.crawler.handoff import HandoffDataset

folder = Path("data/crawler/pesc-mate")
manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
dataset = HandoffDataset(
    folder,
    repository_id="PECS-MATE/pesc-mate",
    snapshot_sha=manifest["snapshot_sha"],
)
context = dataset.context()             # 책 전체에서 공유하는 프로젝트 배경
timeline = dataset.event_index()        # 전체 사건 검토용 목록
item = dataset.event_input(timeline[0]["event_id"], max_evidence_chars=16000)
if item["requires_summarization"]:
    remaining = dataset.documents(item["omitted_document_ids"])
    # LLM 담당: 나머지 자료를 나누어 사실 요약하고 근거 ID를 보존한다.
```

`evidence_document_ids`는 해당 사건의 모든 근거 ID다. 문자 예산 때문에 생략한 원문도
이 목록과 `omitted_document_ids`로 추적하고 `documents()`로 다시 가져올 수 있다.
예산은 근거 원문 content에만 적용되며 사건 메타데이터·공통 맥락·프롬프트 토큰 수는 포함하지 않는다.
모델 토큰 예산 배정과 요약은 LLM 담당자가 처리한다. 반환 객체를 수정해도 공유 데이터는 바뀌지 않는다.

CLI로도 사건 하나의 입력 예시를 출력할 수 있다. 기준 SHA는 `manifest.json`에서 확인한다.

```powershell
python -m app.crawler.handoff data/crawler/pesc-mate --repository-id PECS-MATE/pesc-mate --snapshot-sha <기준_SHA> --event E0001 --output "$env:TEMP/gitdam-llm-handoff"
```

출력은 `llm_context.json`, `event_index.json`, `event_input.json`이다.
출력 폴더를 원본 데이터 폴더와 같게 지정하면 거부한다. 사건별 입력 예시는 원본과 별도로 보관한다.
