import pytest

from app.llm.book_demo import parse_object, validate_facts, validate_plan


def test_unknown_evidence_rejected():
    inputs = [{"event": {"event_id": "E1"}, "evidence_document_ids": ["commit:real"]}]
    response = {"event_facts": [{"event_id": "E1", "facts": [{"statement": "changed", "evidence_document_ids": ["commit:fake"]}]}]}
    with pytest.raises(ValueError, match="근거"):
        validate_facts(response, inputs)
    response["event_facts"][0]["facts"][0]["evidence_document_ids"] = ["commit:real"]
    assert len(validate_facts(response, inputs)) == 1


def test_event_coverage_is_explicit():
    facts = [{"event_id": f"E{i}"} for i in range(5)]
    plan = {"title": "book", "concept": {}, "chapters": [
        {"chapter_id": f"CH{i:02d}", "event_ids": [f"E{i}"]} for i in range(3)]}
    result = validate_plan(plan, facts)
    assert result["background_event_ids"] == ["E3", "E4"]
    assert result["coverage"]["all_summarized_events"] == 5
    plan["chapters"][0]["event_ids"] = ["FAKE"]
    with pytest.raises(ValueError):
        validate_plan(plan, facts)


def test_model_json_parsing():
    assert parse_object('```json\n{"title":"book"}\n```')["title"] == "book"
    with pytest.raises(ValueError):
        parse_object("[]")


def test_plan_requires_reasons_and_preserves_event_order():
    facts = [{"event_id": f"E{i}"} for i in range(5)]
    plan = {"title": "book", "concept": {}, "chapters": [
        {"chapter_id": f"CH{i:02d}", "event_ids": [f"E{i}"]} for i in range(3)],
        "major_events": ["E0"]}
    with pytest.raises(ValueError, match="객체 배열"):
        validate_plan(plan, facts)
    plan["major_events"] = [{"event_id": "E0", "reason": "foundation"}]
    plan["chapters"][1]["event_ids"] = ["E4"]
    with pytest.raises(ValueError, match="되돌아"):
        validate_plan(plan, facts)
