"""기존 맥락을 성공적으로 수집한 항목만 교체한다."""

import base64
import html
import re


def clean(value, limit=6000):
    text = html.unescape(value or "")
    text = re.sub(r"<!--[\s\S]*?-->|<[^>]+>", " ", text)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL]", text)
    text = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b", "[SECRET]", text)
    text = re.sub(r"(?i)\b(api[_-]?key|token|password|secret)\s*[:=]\s*[^\s,;]+", r"\1=[SECRET]", text)
    return text.strip()[:limit]


def refresh_context(report, collector, base, snapshot):
    repo = report["repository"]
    metadata = collector.collect("repository", base)
    if metadata is not None:
        repo.update(description=clean(metadata.get("description")), created_at=metadata.get("created_at"))
        repo["observed_default_branch"] = metadata.get("default_branch")
    readme = collector.collect("readme", base + "/readme", params={"ref": snapshot}, optional_404=True)
    if collector.statuses["readme"]["status"] == "complete":
        try:
            text = base64.b64decode(readme.get("content", ""), validate=False).decode("utf-8", errors="replace") if readme else ""
            if readme and readme.get("encoding") != "base64":
                raise ValueError("unsupported_readme_encoding")
        except (ValueError, TypeError):
            collector.statuses["readme"].update(status="failed", reason="invalid_readme_encoding", count=0)
        else:
            repo["readme"] = clean(text, 20000)
            collector.statuses["readme"]["text_is_truncated"] = len(text) > 20000
            report.setdefault("collection", {})["text_is_truncated"] = (
                report.get("collection", {}).get("text_is_truncated", False) or len(text) > 20000
            )
            document = next((d for d in report["documents"] if d["type"] == "readme"), None)
            if document is None:
                document = {"document_id": "repository:readme", "type": "readme"}
                report["documents"].append(document)
            document.update(content=repo["readme"], source_url=readme.get("html_url") if readme else repo["url"])
    languages = collector.collect("languages", base + "/languages")
    if languages is not None:
        repo.update(languages=languages, language_unit="bytes")
        collector.statuses["languages"]["count"] = len(languages)
    contributors = collector.collect("contributors", base + "/contributors", many=True)
    if collector.statuses["contributors"]["status"] == "complete":
        report["repository_contributors"] = [
            {"username": u.get("login"), "id": u.get("id"), "avatar_url": u.get("avatar_url"),
             "commit_count": u.get("contributions", 0), "is_bot": u.get("type") == "Bot"}
            for u in contributors
        ]
        by_login = {u.get("login"): u for u in contributors if u.get("login")}
        # 분석 범위 내 활동 건수는 유지하고 프로필만 갱신한다.
        for person in report.get("contributors", []):
            user = by_login.get(person.get("username"))
            if user:
                person.update(id=user.get("id"), avatar_url=user.get("avatar_url"), is_bot=user.get("type") == "Bot")
    for name in ("repository", "readme", "languages", "contributors"):
        status = collector.statuses[name]
        status["payload_retained"] = status["status"] != "complete"
        status["scope"] = "snapshot_sha" if name == "readme" else "repository_at_check_time"
    for doc in report["documents"]:
        if doc["type"] == "repository":
            doc["content"] = clean(f"{repo['owner']}/{repo['name']}\n{repo.get('description', '')}\nLanguages (bytes): {repo.get('languages', {})}")
