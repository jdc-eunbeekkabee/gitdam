# DB 스키마
## 1. story
- storyId	string (UUID)	식별자
- status	enum	상태
    - PENDING / COLLECTING / SPLITTING / WRITING / DRAWING / DONE / FAILED
- repo	object	레포주소
    - owner, name, headSha, private
- style	enum	문체 (기본 TRADITIONAL)
- title	string	동화 제목
- characters[]	array	등장인물
    - login, role
- chapters[]	array	챕터
    - order, title, period, commitCount, content, imageKeys[]
- moral	string	교훈 한 줄
- userIds[]	array	동화를 요청한 사용자들의 userId
- createdAt	datetime	생성 시각

### 참고
- 저장소는 **MongoDB**로 한다. `stories` 컨렉션에 Story 하나를 문서 하나로 저장하고, `storyId`를 `_id`로 쓴다.
- 인덱스는 캐시 키 `{ repo.owner, repo.name, repo.headSha, style }`에 unique 복합 인덱스를 건다. 같은 레포를 동시에 요청해도 중복 생성이 안 된다.
- 상태가 바뀔 때마다 `status`를 갱신하고, 챕터는 완성되는 대로 `$set`으로 채운다.
- 그림은 MinIO에 저장하고 `imageKeys`에는 링크가 아니라 파일 키(`stories/{storyId}/{챕터 order}/{컷 번호}.png`)를 컷 순서대로 넣는다. 링크는 조회할 때 만들어 API의 `images`로 내보낸다.
- 글이 완성되면 `DRAWING`으로 바꾸고 그림을 그린다. 업로드가 끝난 그림만 `$push`로 추가하고, 실패한 그림은 건너뛴다.
- 같은 동화를 여러 사용자가 재사용하므로 요청한 사용자를 `userIds`에 추가한다. 목록 조회와 본인 확인에 쓴다.
- 정규화(기여자별 등장 이력 조회 등)는 필요해지면 그때 분리한다.
- 캐시 키는 `repo.owner/repo.name@repo.headSha + style`이다. 같은 키로 요청이 오면 기존 Story를 반환한다 (P1).
- 캐시가 있어도 사용자 토큰으로 레포 접근 확인과 headSha 조회는 먼저 한다. 권한 없는 사람에게 private 레포 동화가 나가는 걸 막기 위해서다. 단, 공유 링크로는 private 레포 동화도 볼 수 있다.
- GitHub 토큰은 문서에 저장하지 않는다.
- 코드 내용은 저장하지 않고 커밋 메타데이터만 쓴다.

## 2. user
- userId    string(UUID)    식별자(서버가 생성)
- email string  이메일 (로그인에 사용, 중복 불가, 소문자로 저장)
- password  string  비밀번호 (bcrypt 해시)
- nickname  string  닉네임
- createdAt datetime    생성(가입) 시각

### 참고
- 회원가입 시 email, password, nickname 모두 입력받음. 추가 인증 절차는 생략.
- `users` 컬렉션에 저장하고 `userId`를 `_id`로 쓴다.

## 3. session
- sessionId string  쿠키로 준 토큰의 SHA-256 해시
- userId    string  로그인한 사용자
- expiresAt datetime    만료 시각 (로그인 후 7일)

### 참고
- `sessions` 컬렉션에 저장하고 `sessionId`를 `_id`로 쓴다. 만료된 세션은 TTL 인덱스로 자동 삭제된다.
