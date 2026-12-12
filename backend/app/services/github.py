import re
from dataclasses import dataclass

import httpx
from pydantic import HttpUrl

from app.core.config import settings
from app.schemas.history import RepoHistory

API_URL = "https://api.github.com"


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
    match = re.match(r"/([A-Za-z0-9-]+)/([\w.-]+?)(?:\.git)?(?:/|$)", url.path or "", re.ASCII)
    if url.host not in ("github.com", "www.github.com") or not match or match[2] in (".", ".."):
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
    return GitHubError(404, "레포를 찾을 수 없습니다. 비공개 레포라면 GitHub 토큰이 필요합니다")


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
    if code == 429 or (code == 403 and response.headers.get("x-ratelimit-remaining") == "0"):
        raise GitHubError(503, "GitHub 요청 한도를 초과했습니다. 잠시 후 다시 시도해 주세요")
    if code == 403:
        raise GitHubError(403, "GitHub에서 접근을 거부했습니다")
    raise GitHubError(502, f"GitHub 요청에 실패했습니다 ({code})")


async def fetch_history(repo: Repo, token: str | None) -> RepoHistory:
    """GitHub API에서 커밋, PR, 이슈를 수집한다.

    token은 사용자가 넣은 토큰이다. 없으면 서버 토큰을 쓴다.
    """
    raise NotImplementedError
