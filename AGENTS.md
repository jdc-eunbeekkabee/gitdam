# 프로젝트 작업 참고

이 문서는 사용자가 공유한 팀 규칙과 대화에서 정한 작업 맥락을 보관한다.

최신 결정·구현 상태·다음 작업은 사용자가 지정한 [agent.md](agent.md)에 저장한다.
아래 초기 논의와 최신 상태가 다르면 `agent.md` 및 실제 코드·Git 상태를 먼저 확인한다.

## 팀과 작업 방식

- 팀: 은비까비의 옛날옛적에
- 정글 해커톤: 1박 2일, 4인
- GitHub Flow 사용: `main`에서 작업 브랜치를 만들고 PR로 머지한다. `dev`는 사용하지 않는다.
- `main`은 항상 데모가 실행되는 상태를 유지하며 직접 push하지 않는다.
- 브랜치 이름: `feat/작업-내용`, `fix/작업-내용`, `refactor/작업-내용`, `chore/작업-내용`.
- 커밋과 PR 제목: `타입: 요약`. 한글 허용, 50자 이내, 끝 마침표 없음.
- 타입: `feat`, `fix`, `refactor`, `chore`, `docs`, `style`, `test`. 커밋은 작게, 자주 한다.
- PR은 기능 하나 단위로 작게 만들고 Squash and merge한다.
- 리뷰 1명 approve 후 머지한다. 새벽에 모두 자는 경우 셀프 머지를 허용하되 팀 채팅 공유가 필요하다. 에이전트의 채팅 전송은 별도 명시적 지시가 있어야 한다.
- 머지한 작업 브랜치는 삭제한다.
- PR 전에는 최신 main을 작업 브랜치에 반영한다. 공유 브랜치에 force push하지 않는다.
- `node_modules`, `__pycache__`, `build/` 등 빌드 산출물을 커밋하지 않는다.
- `.env`와 API 키는 절대 커밋하지 않는다. `.env`는 ignore하고 `.env.example`만 공유한다.
- 공통 설정, 의존성, lockfile 수정 시 팀 채팅에 먼저 공유한다.
- 요청/응답 API 스펙은 초반에 합의하고 프론트는 mock으로 병렬 작업한다.
- 발표 1시간 전 코드 프리즈. 이후에는 데모를 깨는 버그만 수정한다.
- 프리즈 시점에 `v1.0-demo` 태그를 만든다. 실제 태그 생성이나 롤백은 해당 작업 요청에 따라 수행한다.

## PR 본문 형식

```markdown
## 작업 내용
-

## 확인 방법
-

## 참고 (스크린샷/이슈)
```

## 담당과 현재 디렉토리

사용자가 공유한 담당 표:

| 담당 | 계획 디렉토리 | 담당자 |
| --- | --- | --- |
| 수집·전처리 | `crawler/` | 은비, 상훈 |
| LLM·RAG | `story/` | 은비, 상훈 |
| 백엔드 API | `api/` | 형호 |
| UI | `frontend/` | 준성 |

위 계획 디렉토리와 현재 코드 구조는 다르다. 디렉토리 이동은 합의되지 않았으므로 임의로 변경하지 않는다.

- 수집: `backend/app/services/github.py`
- 전처리·챕터 묶기: `backend/app/services/clustering.py`
- 단계 사이 데이터 형식: `backend/app/schemas/history.py`
- LLM·RAG: `backend/app/services/storyteller.py`, `backend/app/llm/`, `backend/app/rag/`
- 백엔드 API·인프라: `backend/app/api/`, `backend/app/core/`
- 파이프라인: `backend/app/services/pipeline.py`
- UI: `frontend/`

## 사용자 작업 맥락

- 이후 사용자 결정: 수집·전처리는 `backend/app/crawler/`에 구현한다. LLM은 OpenRouter + Solar(`upstage/solar-mini-4-5`)를 쓴다. 2026-12-13에 Qwen에서 변경했다.
- URL을 받아 전체 커밋을 분석하는 기능 구현을 요청했다. 현재는 기존 스냅샷 보강 CLI만 있으며 URL 단독 실행 CLI는 후속 구현 대상이다.
- 추가 명세: 수집·전처리 담당은 URL에서 LLM/RAG 전달 JSON까지 담당한다. Repository·README·Commit·Contributors·PR·Issue·Languages가 P0다.
- 결과의 주요 키는 `repository`, `collection`, `statistics`, `contributors`, `events`, `documents`다. RAG 문서에는 출처 URL을 보존한다.
- PR 연결을 그룹화에 우선 사용하고, 이슈 참조나 파일·시간 기반 추정은 명시한다. 개인정보·알려진 토큰 패턴 마스킹과 본문 길이 제한을 적용한다.
- 외부 FastAPI 엔드포인트·캐싱·임베딩·동화 생성은 다른 담당 범위다. 수집·전처리에서는 Ollama 호출이 필요 없다.
- 사용자 명세의 커밋 100개 제한은 MVP 제안이다. 앞서 요청한 전체 커밋 수집은 유지한다.
- 상세 diff·트리·리뷰·릴리스는 P1, Actions·브랜치는 P2다. 별도 지시 없이 모두 완료한 것으로 간주하지 않는다.

- 사용자는 초기 수집·전처리 작업 이후 현재 본인이 LLM 담당이라고 정정했다. 최신 담당·진행 상태는 `agent.md`를 참고한다.
- 브랜치는 나중에 만들겠다고 했으며, 이 참고 저장 요청만으로 브랜치 생성·커밋·push하지 않는다.
- 샘플 분석 대상으로 `https://github.com/PECS-MATE/pesc-mate.git`을 논의했다.
- 최근 50개만이 아니라 전체 커밋으로 스토리를 구성하는 방향을 논의했다.
- 분석할 데이터는 대상 프로젝트의 사용자 데이터가 아니라 Git 개발 기록이다.

## 논의한 구현 방향 (아직 구현·팀 합의 완료를 뜻하지 않음)

- 수집 범위의 초기 제안: 기준 SHA에서 도달 가능한 기본 브랜치 전체 커밋. 미병합 브랜치 포함 여부는 별도 결정한다.
- 수집: 저장소 메타데이터, 커밋 SHA·부모 SHA·메시지·작성자·날짜, 변경 파일·변경 유형·추가/삭제 줄 수. 이후 PR·이슈와 연결 정보를 보강한다.
- 원본 JSON, 기준 SHA, 수집 시점, 실패 항목을 보관해 재현과 재시도를 지원한다.
- 전처리: 날짜 UTC 통일, 누락값 처리, SHA 중복 제거, 수집 누락 확인, 부모 관계를 고려한 순서 정리, 변경 영역·작업 성격 분류.
- merge·봇·작은 수정은 무조건 삭제하지 않고 표시하거나 관련 사건에 합친다.
- PR 연결, 변경 파일, 메시지, 시간 간격을 함께 사용해 관련 커밋을 개발 사건으로 묶는다. 폴더만으로 챕터를 나누지 않는다.
- 전체 커밋을 검토하되 모든 커밋을 개별적으로 서술할 필요는 없다.
- 사건별로 관련 SHA, 기간, 변경 영역, PR·이슈, 확인된 사실을 전달한다. 사실 정리와 동화 각색은 분리한다.
- 현재 인터페이스는 `RepoHistory -> list[CommitCluster] -> LLM 각색`. 공통 스키마 변경은 LLM 담당과 합의한다.
- 제안한 작업 분할: `feat/github-crawler`에서 전체 커밋 수집, `feat/history-preprocessing`에서 정규화와 사건 묶기.
- 이 문서 저장은 구현 시작, 외부 전송, PR 생성 또는 머지 승인을 의미하지 않는다.
