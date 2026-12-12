# API 명세서
## 1. story
- POST  /api/stories    동화 생성 요청
- GET   /api/stories    목록 조회
- GET   /api/stories/{storyId}  조회
- GET   /api/stories/{storyId}/share    공유용 조회

``` json
// POST /api/stories
{ "repoUrl": "https://github.com/owner/repo", "style": "TRADITIONAL" }
// 비공개 레포는 "githubToken"도 함께 보낸다 (선택, 저장하지 않음)

// 202
{ "storyId": "b3f1...", "status": "PENDING" }

// GET /api/stories/{storyId} (DONE)
{
  "storyId": "b3f1...",
  "status": "DONE",
  "title": "호랑이를 물리친 나무꾼과 404의 숲",
  "repo": { "owner": "owner", "name": "repo", "headSha": "a1b2c3" },
  "characters": [{ "login": "hyeongho", "role": "주인공 (나무꾼)" }],
  "chapters": [
    { "order": 1, "title": "옛날 옛적에", "period": "2026-12-11 ~ 2026-12-11", "commitCount": 12, "content": "...", "images": ["http://..."] }
  ],
  "moral": "테스트 없는 배포는 호랑이 굴에 들어가는 것과 같다"
}
```

### 참고
- 흐름
    - 메인 페이지에서 url 또는 토큰 입력 > LLM(gpt)에 동화 생성(글 먼저 생성 후 작성된 글을 바탕으로 만화 생성) > 생성된 글은 mongoDB의 story에 챕터 단위로 저장, 만화는 minIO에 저장
- 생성 요청
    - 로그인 필요
    - 같은 레포의 같은 커밋 시점 동화가 이미 있으면 새로 만들지 않고 그 동화를 반환. 실패한 동화면 다시 생성
- 조회
    - 동화를 요청한 본인만 조회 가능
    - `DONE` 또는 `FAILED`가 될 때까지 반복 조회. `DRAWING`부터는 글이 완성된 상태라 먼저 보여줄 수 있음
    - `images`는 컷 순서대로 담긴 그림 링크. 1~2시간 뒤 만료되므로 저장하지 말고 조회할 때마다 새로 받아서 사용
    - 생성에 실패한 그림은 `images`에서 빠지고 동화는 `DONE`으로 끝남
- 공유용 조회
    - 로그인 없이 링크를 아는 사람은 누구나 조회 가능(비공개 레포 포함). `DONE`인 동화만 가능하고 응답 형식은 조회와 같음
- 목록 조회
    - 현재 로그인한 유저 본인의 story들을 전체 조회(타인 계정 목록 조회 불가능)

## 2. auth
- POST  /api/signup 회원가입
- POST  /api/signin 로그인
- GET   /api/signout 로그아웃
- GET   /api/me 로그인한 사용자 정보 조회

``` json
// GET /api/me (로그인하지 않았으면 401)
{ "userId": "7c9e...", "email": "kim@example.com", "nickname": "깃담이" }
```

### 참고
- email, password(bcrypt 암호화 후 저장), nickname 회원가입 시 입력받음. userId는 서버가 UUID로 생성
- password는 8자 이상, email은 중복 불가(대소문자 구분 안 함)
- 로그인은 email, password로 하고 7일간 쿠키로 유지. 프론트는 요청할 때 `credentials: "include"` 필요
