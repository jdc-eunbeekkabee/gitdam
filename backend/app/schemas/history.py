"""파이프라인 내부에서 단계 사이에 넘기는 형식."""

from datetime import datetime

from pydantic import BaseModel


class Commit(BaseModel):
    sha: str
    message: str
    author: str
    committed_at: datetime
    files: list[str] = []


class PullRequest(BaseModel):
    number: int
    title: str
    body: str = ""
    merged_at: datetime | None = None


class Issue(BaseModel):
    number: int
    title: str
    body: str = ""
    labels: list[str] = []
    created_at: datetime
    closed_at: datetime | None = None


class RepoHistory(BaseModel):
    repo: str  # "owner/name"
    commits: list[Commit] = []
    pull_requests: list[PullRequest] = []
    issues: list[Issue] = []


class CommitCluster(BaseModel):
    """동화의 한 장(章)이 될 커밋 묶음."""

    commits: list[Commit]
