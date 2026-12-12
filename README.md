# gitdam

커밋으로 쓰는 전래동화. GitHub 레포 URL을 넣으면 커밋, PR, 이슈 히스토리를 읽어 프로젝트의 개발기를 전래동화로 바꿔 글, 웹툰으로 제공하는 서비스.

## 기술 스택

- 프론트엔드: Next.js (TypeScript, Tailwind CSS)
- 백엔드: FastAPI
- 데이터베이스: MongoDB
- 미디어 저장소: MinIO
- LLM: 미정

## 실행

Node.js 22, [uv](https://docs.astral.sh/uv/), Docker가 필요하다.

```bash
# 1. MongoDB, MinIO
docker compose up -d

# 2. 백엔드: http://localhost:8000/docs
cd backend
cp .env.example .env
uv sync
uv run uvicorn app.main:app --reload

# 3. 프론트엔드(새 터미널): http://localhost:3000
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

MinIO 웹 콘솔은 http://localhost:9001 이고 로컬 계정은 `minioadmin` / `minioadmin`이다. 버킷은 백엔드가 시작할 때 없으면 만든다.

백엔드 테스트는 MongoDB를 띄운 상태에서 `backend` 폴더의 `uv run pytest`로 돌린다.

## 구조와 담당

```
backend/
  app/
    api/stories.py           동화 API
    api/auth.py              회원가입, 로그인, 로그아웃 API
    core/                    설정, 로그인 세션, DB와 미디어 저장소 연결
    schemas/story.py         프론트와 주고받는 형식
    schemas/history.py       파이프라인 단계 사이의 형식
    services/github.py       GitHub 수집
    services/clustering.py   커밋을 챕터로 묶기
    services/storyteller.py  챕터 각색
    services/illustrator.py  챕터 그림 생성
    services/pipeline.py     위 네 단계를 순서대로 실행
    llm/base.py              LLM 클라이언트 인터페이스
    rag/retriever.py         전래동화 원문 검색
  data/folktales/            전래동화 원문
frontend/
  src/app/page.tsx           레포 URL 입력 화면
  src/app/stories/[id]/      동화책 화면
  src/components/            UI 컴포넌트
  src/lib/api.ts             백엔드 호출
  src/types/story.ts         API 형식
```

| 담당 | 작업 위치 |
| --- | --- |
| 수집·전처리 | `services/github.py`, `services/clustering.py` |
| LLM 프롬프트·RAG | `services/storyteller.py`, `services/illustrator.py`, `llm/`, `rag/`, `data/folktales/` |
| 백엔드 API·캐싱 | `api/`, `core/`, `services/pipeline.py` |
| 동화책 UI | `frontend/` |

`backend/app/schemas/story.py`와 `frontend/src/types/story.ts`는 같은 형식이다. 한쪽을 바꾸면 다른 쪽도 바꾼다.

## API

<<<<<<< HEAD
<<<<<<< HEAD
요청과 응답 형식은 [docs/api-spec.md](docs/api-spec.md), DB 구조는 [docs/db-schema.md](docs/db-schema.md)에 있다. 백엔드를 띄우면 http://localhost:8000/docs 에서 직접 호출해 볼 수 있다.

수집, 챕터 묶기, 각색이 구현되기 전까지 동화 생성 요청은 `FAILED`로 끝난다.
=======
| 메서드 | 경로 | 설명 |
| --- | --- | --- |
| POST | `/api/signup` | 회원가입 |
| POST | `/api/signin` | 로그인. 7일간 쿠키로 유지한다 |
| GET | `/api/signout` | 로그아웃 |
| POST | `/api/stories` | `{"repo_url": "..."}`로 동화 생성을 시작한다 |
| GET | `/api/stories/{id}` | 동화를 조회한다. `status`는 `pending`, `ready`, `failed` 중 하나다 |

`/api/stories` 엔드포인트는 아직 501을 반환한다.
>>>>>>> e490114 (feat: 회원가입, 로그인, 로그아웃 API 추가 (#4))
=======
요청과 응답 형식은 [docs/api-spec.md](docs/api-spec.md), DB 구조는 [docs/db-schema.md](docs/db-schema.md)에 있다. 백엔드를 띄우면 http://localhost:8000/docs 에서 직접 호출해 볼 수 있다.

수집, 챕터 묶기, 각색이 구현되기 전까지 동화 생성 요청은 `FAILED`로 끝난다.
>>>>>>> 59159cd (feat: 동화 생성, 조회, 공유 API 추가 (#5))
