"""REST 페이지네이션과 항목별 성공·실패 상태. 실패 응답 본문은 저장하지 않는다."""

import httpx


class Collector:
    def __init__(self, client: httpx.Client):
        self.client = client
        self.statuses = {}
        self.blocked = False

    def collect(self, name, path, *, params=None, many=False, optional_404=False):
        values = []
        if self.blocked:
            self.statuses[name] = {"status": "failed", "count": 0, "pages": 0,
                                   "reason": "blocked_after_access_or_rate_limit"}
            return [] if many else None
        pages = 0
        next_url = path
        query = {"per_page": 100, **(params or {})} if many else params
        visited = set()
        while next_url:
            url = httpx.URL(next_url)
            if url.is_absolute_url and (url.scheme != "https" or url.host != "api.github.com"):
                raise ValueError("GitHub API 외부 페이지 링크를 거부했습니다")
            if str(url) in visited:
                raise ValueError("페이지네이션 순환")
            visited.add(str(url))
            try:
                response = self.client.get(next_url, params=query)
                if response.status_code == 404 and optional_404 and not many:
                    self.statuses[name] = {"status": "complete", "count": 0, "pages": 1, "absence_reason": "not_found"}
                    return None
                response.raise_for_status()
                if response.status_code == 202:
                    raise ValueError("data_not_ready")
                data = response.json()
                if many and not isinstance(data, list):
                    raise ValueError("unexpected_list_response")
            except (httpx.HTTPError, ValueError) as exc:
                code = exc.response.status_code if isinstance(exc, httpx.HTTPStatusError) else None
                if code in (403, 429):
                    self.blocked = True
                self.statuses[name] = {"status": "partial" if pages else "failed", "count": len(values),
                                       "pages": pages, "http_status": code, "reason": "request_failed"}
                return values if many else None
            pages += 1
            if not many:
                self.statuses[name] = {"status": "complete", "count": 1, "pages": pages}
                return data
            values.extend(data)
            next_url = response.links.get("next", {}).get("url")
            query = None
        self.statuses[name] = {"status": "complete", "count": len(values), "pages": pages}
        return values
