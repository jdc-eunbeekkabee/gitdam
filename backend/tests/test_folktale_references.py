import asyncio
import hashlib

from app.rag.folktales import build_style_documents, load_style_references
from app.rag.retriever import retrieve_passages, retrieve_style_references


def test_supplied_corpus_preserves_original_and_provenance():
    records = load_style_references()
    assert [r["title"] for r in records] == ["의좋은 형제", "소가 된 게으름뱅이", "팥죽할멈과 호랑이"]
    docs = build_style_documents(records)
    assert len(docs) == 3
    for record, doc in zip(records, docs):
        assert doc["content"] == record["original_text"]
        assert doc["original_sha256"] == hashlib.sha256(record["original_text"].encode("utf-8")).hexdigest()
        assert doc["collection"] == "folktale_style" and not doc["is_development_evidence"]
        assert doc["source_type"] == "user_provided" and doc["source_url"] is None
    assert "'동생은 식구가 늘고 어머니를 모시니 쌀이 더 모자랄 거야.'" in records[0]["original_text"]


def test_long_original_has_no_missing_characters():
    record = load_style_references()[0]
    record["original_text"] = "가나다라마" * 1000
    docs = build_style_documents([record])
    restored = docs[0]["content"] + "".join(d["content"][100:] for d in docs[1:])
    assert restored == record["original_text"]
    assert all(len(d["content"]) <= 2000 for d in docs)


def test_keyword_search_returns_structured_style_only():
    results = asyncio.run(retrieve_style_references("역할 분담 공동 대응", k=1))
    assert len(results) == 1 and results[0]["title"] == "팥죽할멈과 호랑이"
    assert results[0]["retrieval_method"] == "metadata_keyword"
    assert not results[0]["is_development_evidence"]
    assert asyncio.run(retrieve_style_references("관련없는검색어")) == []
    assert asyncio.run(retrieve_style_references("")) == []
    assert asyncio.run(retrieve_style_references("협력", k=0)) == []


def test_existing_passage_interface():
    rows = asyncio.run(retrieve_style_references("상호 도움", k=1))
    assert asyncio.run(retrieve_passages("상호 도움", k=1)) == [rows[0]["content"]]
