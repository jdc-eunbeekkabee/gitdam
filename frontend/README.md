# Frontend

FSD를 바탕으로 `app`, `entities`, `feature`, `shared` 네 레이어를 사용합니다.
Next.js App Router의 라우팅과 전역 설정은 `src/app`에서 관리합니다.

```text
src/
├── app/                 # 라우트, 레이아웃, 전역 스타일
├── entities/
│   └── story/
│       ├── api/         # Story 생성·조회 API
│       ├── model/       # 도메인 타입
│       └── index.ts     # 슬라이스 공개 API
├── feature/
│   └── read-story/
│       ├── ui/          # 동화책 조회 UI
│       └── index.ts
└── shared/
    ├── api/             # 공통 HTTP 요청
    └── styles/          # 디자인 토큰 및 사용 규칙
```

## 의존성 규칙

- 상위 레이어는 하위 레이어만 참조합니다: `app → feature → entities → shared`.
- 중간 레이어를 건너뛰어 하위 레이어를 참조할 수 있습니다.
- 같은 레이어의 서로 다른 슬라이스는 직접 참조하지 않습니다.
- 슬라이스 외부에서는 `index.ts`로 공개한 API를 사용합니다.
- 슬라이스 내부에서는 상대 경로를 사용합니다.
- `shared`에는 특정 도메인에 의존하지 않는 공통 코드만 둡니다.
- 새 기능은 `feature/<기능명>`, 도메인은 `entities/<도메인명>` 아래에 추가합니다.
  `ui`, `model`, `api` 등의 세그먼트는 필요할 때 만듭니다.

```ts
import { StoryBook } from "@/feature/read-story";
import { createStory, getStory, type Story } from "@/entities/story";
import { request } from "@/shared/api";
```

## 디자인 토큰

전래동화 테마의 공용 토큰은 [shared/styles/tokens.css](src/shared/styles/tokens.css)에 정의합니다. [사용 규칙](src/shared/styles/README.md)을 참고하세요.

## 동화 읽기

- 메인 URL 제출: `POST /api/stories`에 `{ repoUrl, style: "TRADITIONAL" }`를 전송합니다. 로그인 쿠키가 필요합니다.
- 생성 응답 `{ storyId, status }`를 FE의 `{ id, status, stage }`로 변환하고 `/stories/{id}`로 이동합니다.
- `/stories/[id]`: GET으로 현재 상태를 조회하고 생성 중이면 `/api/stories/{id}/events`의 SSE를 구독합니다. 수집·분할·글쓰기·그림 생성 단계를 화면에 표시합니다.
- `/stories/preview`: BE 없이 확인하는 표지·본문 6장·뒤표지의 이미지 목업입니다.
- `model/adapter.ts`에서 BE의 대문자 상태를 `pending / ready / failed`로 정규화하며 원래 단계도 유지합니다. `chapters`를 `order` 순서로 정렬하고 `images`를 이미지 책의 `pages`로 변환합니다.
- `shared/ui/flip-book`은 [StPageFlip](https://github.com/Nodlik/StPageFlip)의 종이 접힘·드래그·터치·방향키 조작을 제공합니다. 이미지는 저장하지 않고 매번 최신 서명 URL을 사용합니다.
- 목업 원본은 `public/mock/storybook/*.svg`입니다. 실제 결과에 그림이 없으면 빈 결과 안내를 표시합니다.

## 로그인·회원가입 화면

- `/login`: 이메일·비밀번호 입력, 비밀번호 표시 전환.
- `/signup`: 닉네임(공백 제거 후 1~30자), 이메일, 비밀번호(8자 이상·UTF-8 72바이트 이하), 비밀번호 확인. BE 규칙과 동일하게 검증합니다.
- 공용 페이지 배경은 `app/(auth)`, 폼은 `feature/auth`에서 관리합니다. 메인 헤더와 각 폼에서 상호 이동할 수 있습니다.
- `entities/user`의 `signUp` → `POST /api/signup`, `signIn` → `POST /api/signin`을 호출합니다. `feature/auth`의 `useSignUp` / `useSignIn`이 중복 제출, 15초 타임아웃, 언마운트 시 취소를 처리합니다.
- 가입 성공은 로그인과 구분합니다. 가입 완료 화면에서 로그인으로 이동하며, 로그인 성공 시 메인으로 이동합니다. 409(이메일 중복), 401(잘못된 로그인 정보), 422, 네트워크 오류를 안내합니다.
- 공통 HTTP 클라이언트가 `credentials: "include"`를 기본값으로 사용해 로그인 시 받은 HttpOnly 쿠키를 이후 API 요청에도 전송합니다. 세션 토큰이나 비밀번호를 JS 저장소에 보관하지 않습니다.
- 쿠키 인증이므로 FE·BE는 동일한 호스트 이름(예: 둘 다 localhost)을 사용하고 BE CORS에 실제 FE origin을 허용해야 합니다. 운영 환경은 BE 쿠키 정책과 도메인 설정을 맞춰야 합니다.
- 메인 헤더는 `GET /api/me`로 세션을 복원하고 로그인 상태에서는 닉네임·로그아웃을 표시합니다. `GET /api/signout`의 204 응답 처리 후 비회원 메뉴로 전환합니다. 창 포커스를 되찾을 때도 세션을 재확인합니다. 401만 비회원으로 간주하며 네트워크 오류는 재확인 버튼을 표시합니다.
- 검증: `node --test tests/auth-api.test.mjs`. 실제 BE 쿠키 흐름도 임시 MongoDB에서 FastAPI TestClient로 별도 검증할 수 있습니다.

## 동화 API 훅과 상태 구독

- `useCreateStory()`는 중복 제출을 막고 30초 요청 제한·언마운트 취소를 처리합니다. POST는 자동 재시도하지 않습니다.
- `useStory(storyId)`는 `state`, `refetch()`를 제공하고 ID 변경·언마운트 시 구독을 해제합니다.
- `watch-story.ts`는 SSE 구현을 선택합니다. 구독 계약은 `(id, { onStory, onError }) => unsubscribe`입니다. 기존 폴링 구현도 별도 모듈에 유지합니다.
- 최초 GET으로 상태 및 접근 권한을 확인합니다. 진행 중이면 쿠키를 포함한 EventSource로 전체 동화 JSON을 수신합니다. DONE/FAILED에서는 연결을 닫습니다.
- SSE 오류 시 스트림을 닫고 GET으로 오류 원인 및 현재 상태를 확인합니다. 1초 후 복구를 최대 3회 시도하고 전체 관찰은 5분으로 제한합니다. GET 요청당 제한은 15초입니다. 중단 후 다시 불러오기로 재구독할 수 있습니다.
- `shared/api`의 `request`는 쿠키를 전송하고 204 응답을 처리합니다. `apiUrl`을 통해 HTTP와 SSE가 같은 서버 주소를 사용합니다.
- `NEXT_PUBLIC_API_URL`은 `/api`를 제외한 BE 주소입니다. FE 실제 origin이 BE CORS에 있어야 합니다.

현재 BE API 라우트는 구현되어 있지만 `cluster_commits`, `create_llm`, 그림 생성 등 파이프라인 내부의 일부 함수는 여전히 미구현입니다. FE 응답 연결과 실제 AI 산출물 생성 완료를 구분해야 합니다.

검증: `node --test tests/*.test.mjs`. GET/POST/SSE 응답 변환, 구독 종료·취소·복구, 세션 조회·204 로그아웃을 검증합니다. 실제 BE JSON 규격도 별도 임시 DB의 TestClient로 확인하며 외부 GitHub/AI 호출은 하지 않습니다.
