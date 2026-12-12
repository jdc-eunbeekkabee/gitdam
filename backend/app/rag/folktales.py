"""사용자 제공 동화 원문과 프로젝트가 작성한 검색 특징을 분리 보존한다."""

import hashlib
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data/folktales"


def load_style_references(path: Path | None = None) -> list[dict]:
    records = json.loads((path or DATA_DIR / "references.json").read_text(encoding="utf-8"))
    if len({r["document_id"] for r in records}) != len(records):
        raise ValueError("문체 참고 자료의 ID가 중복됩니다")
    for row in records:
        if row["type"] != "style_reference" or not row["original_text"].strip():
            raise ValueError("문체 참고 자료의 유형 또는 원문이 올바르지 않습니다")
    return records


def build_style_documents(records: list[dict]) -> list[dict]:
    """원문을 자르거나 마스킹하지 않고 청크에 모두 보존한다."""
    documents = []
    for record in records:
        text = record["original_text"]
        start = 0
        index = 0
        while start < len(text):
            end = min(start + 2000, len(text))
            documents.append({
                **{k: v for k, v in record.items() if k not in ("original_text", "document_id")},
                "document_id": f"{record['document_id']}:chunk-{index:03d}",
                "parent_document_id": record["document_id"],
                "collection": "folktale_style", "content": text[start:end],
                "char_start": start, "char_end": end,
                "original_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "is_development_evidence": False,
            })
            if end == len(text):
                break
            start = end - 100
            index += 1
    return documents


if __name__ == "__main__":
    records = load_style_references()
    documents = build_style_documents(records)
    output = DATA_DIR / "documents.jsonl"
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        for doc in documents:
            stream.write(json.dumps(doc, ensure_ascii=False) + "\n")
    print(f"style references: {len(records)}, documents: {len(documents)}")
