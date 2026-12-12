# 수집 메타데이터 보강

현재 LLM 전달 스냅샷의 사건 구성과 원문을 유지하면서 REST API로 부모 관계와
커밋·PR·이슈 조회 완료 상태를 확인한다. 새로운 저장소의 사건 생성기는 포함하지 않는다.

`backend`에서 실행:

```powershell
python -m app.crawler.refresh_metadata data/crawler/pesc-mate
python -m pytest tests/test_crawler_metadata.py -q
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

기존 스냅샷의 Repository·README·Contributors·Languages는 재수집하지 않으므로
`partial/legacy_snapshot_completion_unverified`로 표시한다. 원래 데이터가 누락됐다는
뜻은 아니다. PR·이슈도 기존 본문은 유지하며 최신 번호 집합이 달라지면 partial로 표시한다.
`checked_at`은 완료 상태 확인 시각이고 원문의 수집 시각 `collected_at`은 유지한다.

기준 SHA의 커밋과 기존 사건의 SHA 집합이 다르면 덮어쓰지 않는다. 커밋 요청 실패 시
기존 데이터 대신 `collection-check.json`에 오류 상태를 기록한다. 403·429 이후에는
추가 API 요청을 중단한다. 세부 Diff·새 챕터 생성·Ollama·임베딩은 이 단계 범위 밖이다.

RAG에서는 `(repository_id, snapshot_sha)`를 항상 필터로 사용하고 `event_ids`로
관련 근거를 조회한다. `document_id`만으로 전역 유일성을 가정하지 않는다.
