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

- `/stories/[id]`: `GET /api/stories/{id}`를 조회합니다. `pending`이면 3초 간격으로 확인하며, `ready` 또는 `failed`에서 멈춥니다. 5분 대기 후에는 수동 재확인으로 전환하며 개별 요청 제한은 15초입니다.
- `/stories/preview`: BE 없이 확인하는 8장(표지·본문 6장·뒤표지)의 이미지 목업 동화책입니다. 실제 생성 결과와 구분하여 표시합니다.
- `feature/read-story`의 `StoryBook`은 조회 상태를, `StoryReader`는 이미지 책 화면을 담당합니다. 공용 `shared/ui/flip-book`이 page-flip 엔진의 모서리 드래그·클릭·터치·방향키 조작, 그림자, 반응형 양면/단면 보기를 제공합니다. 모션 감소 설정에서는 버튼·방향키로 즉시 전환합니다.
- 메인에서 GitHub 저장소 URL을 제출하면 `POST /api/stories`를 호출하고 반환된 ID의 `/stories/{id}`로 이동합니다. `.git` 및 끝 슬래시를 정리하며 키·토큰이나 저장소 내부 경로는 받지 않습니다.

### 이미지 응답 연결 (FE 제안, BE 계약 확정 전)

```ts
pages: [
  { src: "/assets/cover.webp", alt: "표지 설명", density: "hard" },
  { src: "/assets/page-01.webp", alt: "첫 장의 내용" },
  { src: "/assets/back.webp", alt: "뒤표지 설명", density: "hard" },
]
```

`Story.pages`는 현재 FE의 선택 필드입니다. BE 스키마는 변경하지 않았으며 실제 응답 확정 후 어댑터를 연결해야 합니다. 이미지 목록이 없을 때 목업을 실제 결과처럼 표시하지 않습니다. `src` 순서가 페이지 순서이며, `alt`는 이미지 내 본문을 설명하는 접근성 텍스트입니다. 페이지 비율은 3:4이며 다른 비율도 잘리지 않게 contain 처리합니다. 실서비스에서는 이미지에 클라이언트가 접근 가능한 URL이 필요합니다.

목업 원본은 `public/mock/storybook/*.svg`입니다. 모두 로컬 픽셀 아트 이미지로 네트워크 외부 에셋에 의존하지 않습니다. [StPageFlip](https://github.com/Nodlik/StPageFlip) 2.0.7을 사용합니다. `shared/ui/flip-book/page-flip.d.ts`는 패키지에 선언 파일이 없어 실제 사용하는 공개 API만 명시한 타입입니다.

## 로그인·회원가입 화면

- `/login`: 이메일·비밀번호 입력, 비밀번호 표시 전환.
- `/signup`: 닉네임(공백 제거 후 1~30자), 이메일, 비밀번호(8자 이상·UTF-8 72바이트 이하), 비밀번호 확인. BE 규칙과 동일하게 검증합니다.
- 공용 페이지 배경은 `app/(auth)`, 폼은 `feature/auth`에서 관리합니다. 메인 헤더와 각 폼에서 상호 이동할 수 있습니다.
- `entities/user`의 `signUp` → `POST /api/signup`, `signIn` → `POST /api/signin`을 호출합니다. `feature/auth`의 `useSignUp` / `useSignIn`이 중복 제출, 15초 타임아웃, 언마운트 시 취소를 처리합니다.
- 가입 성공은 로그인과 구분합니다. 가입 완료 화면에서 로그인으로 이동하며, 로그인 성공 시 메인으로 이동합니다. 409(이메일 중복), 401(잘못된 로그인 정보), 422, 네트워크 오류를 안내합니다.
- 공통 HTTP 클라이언트가 `credentials: "include"`를 기본값으로 사용해 로그인 시 받은 HttpOnly 쿠키를 이후 API 요청에도 전송합니다. 세션 토큰이나 비밀번호를 JS 저장소에 보관하지 않습니다.
- 쿠키 인증이므로 FE·BE는 동일한 호스트 이름(예: 둘 다 localhost)을 사용하고 BE CORS에 실제 FE origin을 허용해야 합니다. 운영 환경은 BE 쿠키 정책과 도메인 설정을 맞춰야 합니다.
- 현재 BE에 내 정보 조회 API가 없어 새로고침 시 사용자 프로필 복원이나 헤더 회원 메뉴 전환은 이번 연결 범위에 포함하지 않습니다. 쿠키의 실제 인증 여부는 BE에서 판단합니다.
- 검증: `node --test tests/auth-api.test.mjs`. 실제 BE 쿠키 흐름도 임시 MongoDB에서 FastAPI TestClient로 별도 검증할 수 있습니다.

## 동화 API 훅과 상태 구독

- `feature/enter-repository-url`의 `useCreateStory()`: `create(repoUrl)`, `state`, `isPending`을 제공합니다. 동시 제출을 막고, 30초 요청 제한과 언마운트 시 취소를 처리합니다. POST는 자동 재시도하지 않습니다. 실패나 타임아웃 후 재요청 시 중복 작업 방지는 BE의 멱등성 정책이 필요합니다.
- `feature/read-story`의 `useStory(storyId)`: `state`, `refetch()`를 제공합니다. 상태는 `loading / pending / ready / failed / error / timeout`입니다. ID 변경·언마운트·재시도 시 이전 구독을 해제하고 늦은 응답을 무시합니다.
- `entities/story/api/watch-story.ts`: 전송 방식 선택 지점입니다. 현재 `createPollingStorySubscription({ getStory })`를 사용합니다. 3초 간격(응답 이후) 조회, 요청당 15초, 전체 관찰 5분 제한이며 요청을 겹쳐 보내지 않습니다. 완료·실패·오류에서는 중단합니다.
- `shared/api`: 공통 HTTP 요청과 상태 코드를 보존하는 `ApiError`를 정의합니다. 도메인별 요청·오류 안내는 `entities/story`가 담당합니다.

### SSE 전환 지점

`StorySubscription` 계약은 `(storyId, { onStory, onError }) => unsubscribe`입니다. BE 이벤트 형식이 확정되면 SSE 어댑터가 이 계약을 구현하고 `watch-story.ts`의 선택만 바꾸면 됩니다. SSE가 상태 알림만 보낼 경우 초기 접속·완료·재접속 시 `getStory(id)`로 저장된 결과를 조회한 뒤 `onStory`로 전달합니다. 연결 해제 시 EventSource와 진행 중인 GET을 정리하고, 완료·실패 시 스트림을 닫아야 합니다. 화면과 훅은 폴링 타이머나 EventSource를 직접 다루지 않습니다.

현재 main의 BE 생성·조회 핸들러는 501을 반환합니다. FE는 이를 성공 처리하지 않고 안내를 표시합니다. 실제 생성·조회와 이미지 응답은 BE 구현 이후 동작합니다. `NEXT_PUBLIC_API_URL`은 `/api`를 제외한 서버 주소이며, FE의 실제 origin이 BE CORS 허용 목록에 있어야 합니다.

검증: `node --test tests/story-api.test.mjs` (기존 TypeScript 의존성을 활용하며 추가 패키지는 필요하지 않음). 외부 호출 없이 요청 형식, 폴링 종료·취소·타임아웃·재시도, URL 검증을 확인합니다.
