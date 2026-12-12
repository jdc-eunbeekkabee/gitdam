<<<<<<< HEAD
<<<<<<< HEAD
import asyncio
import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from pydantic import Field, HttpUrl
<<<<<<< HEAD

from app.core.config import settings
from app.crawler.collect import collect_repository
from app.schemas.history import Commit, Issue, PullRequest, RepoHistory

API_URL = "https://api.github.com"
=======
=======
import asyncio
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
import re
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from pydantic import HttpUrl
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)

from app.core.config import settings
<<<<<<< HEAD
from app.schemas.history import RepoHistory
>>>>>>> 59159cd (feat: 동화 생성, 조회, 공유 API 추가 (#5))
=======
from app.crawler.collect import collect_repository
from app.schemas.history import Commit, Issue, PullRequest, RepoHistory
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)

API_URL = "https://api.github.com"

<<<<<<< HEAD
class CollectedHistory(RepoHistory):
    """공개 API 스키마를 바꾸지 않고 수집 근거를 생성 단계까지 전달한다."""

    events: list[dict] = Field(default_factory=list)
    documents: list[dict] = Field(default_factory=list)
    repository: dict = Field(default_factory=dict)

=======
>>>>>>> 59159cd (feat: 동화 생성, 조회, 공유 API 추가 (#5))

class CollectedHistory(RepoHistory):
    """공개 API 스키마를 바꾸지 않고 수집 근거를 생성 단계까지 전달한다."""

    events: list[dict] = Field(default_factory=list)
    documents: list[dict] = Field(default_factory=list)
    repository: dict = Field(default_factory=dict)


class GitHubError(Exception):
    """사용자에게 그대로 보여줄 수 있는 GitHub 오류."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass
class Repo:
    owner: str
    name: str
    head_sha: str
    private: bool


def parse_repo_url(url: HttpUrl) -> tuple[str, str]:
    """https://github.com/owner/name 형식의 URL에서 (owner, name)을 꺼낸다."""
<<<<<<< HEAD
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
    match = re.fullmatch(
        r"/([A-Za-z0-9-]+)/([\w.-]+?)(?:\.git)?/?", url.path or "", re.ASCII
    )
    if (
        url.scheme != "https"
        or url.host not in ("github.com", "www.github.com")
        or url.username
        or url.password
        or url.query
        or url.fragment
        or url.port not in (None, 443)
        or not match
        or match[2] in (".", "..")
    ):
<<<<<<< HEAD
=======
    match = re.match(r"/([A-Za-z0-9-]+)/([\w.-]+?)(?:\.git)?(?:/|$)", url.path or "", re.ASCII)
    if url.host not in ("github.com", "www.github.com") or not match or match[2] in (".", ".."):
>>>>>>> 59159cd (feat: 동화 생성, 조회, 공유 API 추가 (#5))
=======
    match = re.fullmatch(r"/([A-Za-z0-9-]+)/([\w.-]+?)(?:\.git)?/?", url.path or "", re.ASCII)
    if (url.scheme != "https" or url.host not in ("github.com", "www.github.com")
            or url.username or url.password or url.query or url.fragment
            or url.port not in (None, 443) or not match or match[2] in (".", "..")):
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
        raise GitHubError(422, "GitHub 레포 주소가 아닙니다")
    return match[1], match[2]


async def get_repo(owner: str, name: str, token: str | None) -> Repo:
    """레포에 접근할 수 있는지 확인하고 최신 커밋을 조회한다.

    token은 사용자가 넣은 토큰이다. 없으면 서버 토큰을 쓴다.
    """
    headers = {}
    if auth := token or settings.github_token:
        headers["Authorization"] = f"Bearer {auth}"

    try:
        async with httpx.AsyncClient(
            base_url=API_URL, headers=headers, follow_redirects=True, timeout=10
        ) as client:
            response = await client.get(f"/repos/{owner}/{name}")
            _check(response, token)
            info = response.json()
            # 서버 토큰으로만 보이는 비공개 레포가 다른 사람에게 나가지 않게 막는다
            if info["private"] and not token:
                raise _not_found()
            head = await client.get(
                f"/repos/{info['full_name']}/commits/HEAD",
                headers={"Accept": "application/vnd.github.sha"},
            )
            _check(head, token)
    except httpx.HTTPError as e:
        raise GitHubError(502, "GitHub에 연결하지 못했습니다") from e

    return Repo(
        owner=info["owner"]["login"],
        name=info["name"],
        head_sha=head.text.strip(),
        private=info["private"],
    )


def _not_found() -> GitHubError:
<<<<<<< HEAD
<<<<<<< HEAD
    return GitHubError(
        404, "레포를 찾을 수 없습니다. 비공개 레포라면 GitHub 토큰이 필요합니다"
    )
=======
    return GitHubError(404, "레포를 찾을 수 없습니다. 비공개 레포라면 GitHub 토큰이 필요합니다")
>>>>>>> 59159cd (feat: 동화 생성, 조회, 공유 API 추가 (#5))
=======
    return GitHubError(
        404, "레포를 찾을 수 없습니다. 비공개 레포라면 GitHub 토큰이 필요합니다"
    )
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)


def _check(response: httpx.Response, user_token: str | None) -> None:
    code = response.status_code
    if code == 200:
        return
    if code == 404:
        raise _not_found()
    if code == 401 and user_token:
        raise GitHubError(400, "GitHub 토큰이 올바르지 않습니다")
    if code == 409:
        raise GitHubError(422, "커밋이 없는 레포입니다")
    if code == 429 or (
        code == 403 and response.headers.get("x-ratelimit-remaining") == "0"
    ):
        raise GitHubError(
            503, "GitHub 요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요"
        )
    if code == 403:
        raise GitHubError(403, "GitHub에서 접근을 거부했습니다")
    raise GitHubError(502, f"GitHub 요청에 실패했습니다 ({code})")


async def fetch_history(repo: Repo, token: str | None) -> RepoHistory:
    """GitHub API에서 커밋, PR, 이슈를 수집한다.

    token은 사용자가 넣은 토큰이다. 없으면 서버 토큰을 쓴다.
    """
    return await asyncio.to_thread(_collect_history, repo, token)


def _collect_history(repo: Repo, token: str | None) -> RepoHistory:
    # 요청별 임시 폴더를 사용해 동시 수집 간 결과와 비공개 자료가 섞이지 않게 한다.
    with TemporaryDirectory(prefix="gitdam-collection-") as folder:
        report = collect_repository(
<<<<<<< HEAD
<<<<<<< HEAD
            f"https://github.com/{repo.owner}/{repo.name}",
            Path(folder),
            token=token or settings.github_token or "",
            snapshot_sha=repo.head_sha,
            allow_private=bool(token),
=======
            f"https://github.com/{repo.owner}/{repo.name}", Path(folder),
            token=token or settings.github_token or "",
            snapshot_sha=repo.head_sha, allow_private=bool(token),
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
            f"https://github.com/{repo.owner}/{repo.name}",
            Path(folder),
            token=token or settings.github_token or "",
            snapshot_sha=repo.head_sha,
            allow_private=bool(token),
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
        )
        return _to_history(report)


def _to_history(report: dict) -> RepoHistory:
    documents = {doc["document_id"]: doc for doc in report["documents"]}
    commits = []
    for row in sorted(report["commits"], key=lambda c: c["sequence_index"]):
        doc = documents[f"commit:{row['sha']}"]
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
        commits.append(
            Commit(
                sha=row["sha"],
                message=doc["content"],
                author=doc["author"],
                committed_at=doc["date"],
                files=[],  # 상세 diff는 미수집
            )
        )
    return CollectedHistory(
<<<<<<< HEAD
        repo=f"{report['repository']['owner']}/{report['repository']['name']}",
        commits=commits,
        pull_requests=[
            PullRequest.model_validate(row) for row in report["pull_requests"]
        ],
        issues=[Issue.model_validate(row) for row in report["issues"]],
        events=report.get("events", []),
        documents=report["documents"],
        repository=report["repository"],
=======
        commits.append(Commit(
            sha=row["sha"], message=doc["content"], author=doc["author"],
            committed_at=doc["date"], files=[],  # 상세 diff는 미수집
        ))
    return RepoHistory(
=======
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
        repo=f"{report['repository']['owner']}/{report['repository']['name']}",
        commits=commits,
        pull_requests=[
            PullRequest.model_validate(row) for row in report["pull_requests"]
        ],
        issues=[Issue.model_validate(row) for row in report["issues"]],
<<<<<<< HEAD
>>>>>>> 758e641 (feat: Git URL 입력을 REST 수집기에 연결)
=======
        events=report.get("events", []),
        documents=report["documents"],
        repository=report["repository"],
>>>>>>> ac07ec7 (feat: 챕터 구성과 Qwen 소설 생성 연결)
    )
