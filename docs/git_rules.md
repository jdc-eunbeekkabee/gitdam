<aside>
📜

팀 **은비까비의 옛날옛적에** · 정글 해커톤(1박 2일, 4인) Git 규칙

</aside>

## 🌿 브랜치 전략: GitHub Flow

```
main ← feat/xxx, fix/xxx (작업 브랜치)
```

- **main은 항상 데모가 돌아가는 상태**로 유지 — 직접 push 금지
- 모든 작업은 브랜치를 따서 하고 PR로 머지
- 1박 2일이라 `dev` 브랜치는 생략 (Git Flow는 해커톤엔 과함)

### 브랜치 이름

`타입/작업-내용`

| 예시 | 용도 |
| --- | --- |
| `feat/github-crawler` | 기능 추가 |
| `fix/llm-timeout` | 버그 수정 |
| `refactor/story-service` | 리팩토링 |
| `chore/docker-setup` | 설정·빌드 |

## ✍️ 커밋 메시지: Conventional Commits

`타입: 요약` — 한글 OK, 50자 이내, 마침표 X

| 타입 | 의미 |
| --- | --- |
| `feat` | 새 기능 |
| `fix` | 버그 수정 |
| `refactor` | 동작 변화 없는 코드 개선 |
| `chore` | 빌드·설정·패키지 |
| `docs` | 문서 |
| `style` | 포맷, 세미콜론 등 |
| `test` | 테스트 |

```
feat: 커밋 히스토리 챕터 분할 로직 추가
fix: GitHub API rate limit 초과 시 재시도 처리
chore: .env.example 추가
```

<aside>
💡

해커톤에선 `feat / fix / refactor / chore` 4개만 써도 충분. 커밋은 **작게, 자주**.

</aside>

## 🔀 PR 규칙

- PR 제목도 커밋 컨벤션과 동일 — 예: `feat: 동화책 페이지 넘기기 UI`
- 머지는 **Squash and merge** (main 히스토리 깔끔하게)
- 리뷰 1명 approve 후 머지. 새벽에 다들 자면 셀프 머지 허용, 단 팀 채팅에 꼭 공유
- 머지한 브랜치는 바로 삭제
- PR은 기능 하나 단위로 작게 — 오래 묵히면 충돌 지옥

### PR 템플릿

```
## 작업 내용
- 

## 확인 방법
- 

## 참고 (스크린샷/이슈)
```

## 🔁 작업 흐름

```bash
git switch main
git pull origin main
git switch -c feat/github-crawler

# 작업 & 커밋
git add .
git commit -m "feat: GitHub 커밋 수집 API 연동"

# PR 올리기 전에 main 최신화
git pull --rebase origin main
git push origin feat/github-crawler
# → GitHub에서 PR 생성
```

## 🚫 금지 사항

- main 직접 push 금지 → GitHub **Branch protection** 설정
- 공유 브랜치에 `push --force` 금지
- 빌드 산출물(`node_modules`, `__pycache__`, `build/`) 커밋 금지

<aside>
🚨

**`.env`, API 키 커밋 절대 금지.** LLM 키가 public 레포에 올라가면 몇 분 안에 털린다. `.env`는 `.gitignore`에 넣고 `.env.example`만 올리기.

</aside>

## 🧩 4인 충돌 방지

디렉토리 단위로 담당자를 나눈다. 같은 파일을 두 명이 안 건드리면 충돌은 거의 안 난다.

| 담당 | 디렉토리 | 담당자 |
| --- | --- | --- |
| 수집·전처리 | `crawler/` | 은비, 상훈 |
| LLM·RAG | `story/` | 은비, 상훈 |
| 백엔드 API | `api/` | 형호 |
| UI | `frontend/` | 준성 |
- 공통 파일(설정, 의존성, lockfile) 수정 시 채팅에 먼저 공유
- API 스펙(요청/응답 JSON)은 **첫날 초반에 먼저 합의** → 프론트는 mock 데이터로 병렬 작업

## ⏰ 해커톤 전용 규칙

- [ ]  **발표 1시간 전 코드 프리즈** — 이후엔 데모 깨지는 버그만 수정
- [ ]  프리즈 시점에 `git tag v1.0-demo` → 막판에 터지면 바로 롤백