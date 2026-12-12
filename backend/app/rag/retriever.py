import re

from app.rag.folktales import build_style_documents, load_style_references


async def retrieve_style_references(query: str, k: int = 3) -> list[dict]:
    """특징·제목 키워드가 일치하는 참고 자료를 반환한다. 벡터 의미 검색은 아니다."""
    terms = set(re.findall(r"[\w]+", query.casefold()))
    if k <= 0 or not terms:
        return []
    ranked = []
    for doc in build_style_documents(load_style_references()):
        metadata = " ".join([doc["title"], *doc["themes"], *doc["structure"], *doc["style_features"]]).casefold()
        score = sum(term in metadata for term in terms)
        if score:
            ranked.append({**doc, "retrieval_score": score, "retrieval_method": "metadata_keyword"})
    ranked.sort(key=lambda d: (-d["retrieval_score"], d["document_id"]))
    return ranked[:k]


async def retrieve_passages(query: str, k: int = 3) -> list[str]:
    """기존 호출부 호환용. 출처·용도 보존에는 retrieve_style_references를 사용한다."""
    return [doc["content"] for doc in await retrieve_style_references(query, k)]
