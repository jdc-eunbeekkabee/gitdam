"""URL 또는 검증된 수집 폴더에서 그림 없이 소설을 생성하는 CLI."""

import argparse
import asyncio
import hashlib
import json
import re
from pathlib import Path

from app.crawler.collect import collect_repository, settings
from app.crawler.handoff import HandoffDataset
from app.crawler.refresh_metadata import write_json
from app.llm.openrouter import OpenRouterClient
from app.schemas.story import ChapterDoc
from app.services.clustering import cluster_commits
from app.services.github import _to_history
from app.services.storyteller import (
    StoryPlan,
    plan_story,
    summarize_cluster,
    write_chapter,
)


async def generate(source: str, output: Path, model: str = "", resume: bool = False):
    config = settings()
    llm = OpenRouterClient(
        api_key=config.get("OPENROUTER_API_KEY", ""),
        model=model or config.get("OPENROUTER_MODEL", ""),
    )
    output.mkdir(parents=True, exist_ok=True)
    if (output / "run_context.json").exists() and not resume:
        raise ValueError(
            "기존 실행 결과가 있습니다. --resume 또는 새 출력 폴더를 사용하세요"
        )
    if source.startswith("https://") and not resume:
        report = await asyncio.to_thread(
            collect_repository, source, output / "collection"
        )
    else:
        folder = (
            output / "collection" if source.startswith("https://") else Path(source)
        )
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        dataset = HandoffDataset(
            folder,
            repository_id=manifest["repository_id"],
            snapshot_sha=manifest["snapshot_sha"],
        )
        report = dataset.report
    history = _to_history(report)
    clusters = cluster_commits(history)
    context = {
        "source": source,
        "model": llm.model,
        "input_sha256": hashlib.sha256(
            json.dumps(report, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest(),
    }
    context_path = output / "run_context.json"
    if resume:
        if (
            not context_path.exists()
            or json.loads(context_path.read_text(encoding="utf-8")) != context
        ):
            raise ValueError("재개 입력·모델이 이전 실행과 일치하지 않습니다")
    else:
        if context_path.exists():
            raise ValueError(
                "기존 실행 결과가 있습니다. --resume 또는 새 출력 폴더를 사용하세요"
            )
        write_json(context_path, context)
    write_json(
        output / "chapter_sources.json",
        [
            {
                "order": i,
                "commit_shas": [c.sha for c in cluster.commits],
                "event_ids": [e["event_id"] for e in cluster.events],
            }
            for i, cluster in enumerate(clusters, 1)
        ],
    )
    facts_path = output / "chapter_facts.json"
    facts = (
        json.loads(facts_path.read_text(encoding="utf-8"))
        if resume and facts_path.exists()
        else []
    )
    for i, cluster in enumerate(clusters[len(facts) :], len(facts) + 1):
        facts.append(await summarize_cluster(cluster, llm))
        write_json(output / "chapter_facts.json", facts)
        print(f"Facts: {i}/{len(clusters)}", flush=True)
    plan_path = output / "book_plan.json"
    plan = (
        StoryPlan.model_validate_json(plan_path.read_text(encoding="utf-8"))
        if resume and plan_path.exists()
        else await plan_story(history, clusters, facts, llm)
    )
    write_json(output / "book_plan.json", plan.model_dump())
    chapters_path = output / "chapters.json"
    chapters = (
        [
            ChapterDoc.model_validate(c)
            for c in json.loads(chapters_path.read_text(encoding="utf-8"))
        ]
        if resume and chapters_path.exists()
        else []
    )
    for i, cluster in enumerate(clusters[len(chapters) :], len(chapters) + 1):
        try:
            draft = await write_chapter(
                cluster,
                llm,
                plan=plan,
                facts=facts[i - 1],
                order=i,
                previous=chapters[-1].content if chapters else "",
            )
        except Exception:
            write_json(
                output / "chapter-error.json",
                {"order": i, "response": llm.last_response},
            )
            raise
        dates = [c.committed_at.date() for c in cluster.commits]
        chapters.append(
            ChapterDoc(
                order=i,
                title=draft.title,
                period=f"{min(dates)} ~ {max(dates)}",
                commit_count=len(cluster.commits),
                content=draft.content,
            )
        )
        write_json(
            output / "chapters.json", [c.model_dump(by_alias=True) for c in chapters]
        )
        (output / "novel.txt").write_text(
            plan.title
            + "\n\n"
            + "\n\n".join(f"{c.order}. {c.title}\n\n{c.content}" for c in chapters)
            + "\n",
            encoding="utf-8",
        )
        print(f"Novel: {i}/{len(clusters)}", flush=True)
    metadata = {
        "repository": history.repo,
        "snapshot_sha": report["collection"]["snapshot_sha"],
        "model": llm.model,
        "commits": len(history.commits),
        "chapters": len(chapters),
        "usage": llm.usage,
        "cost_usd_recorded": sum(u.get("cost", 0) or 0 for u in llm.usage),
        "semantic_review_status": "requires_human_review",
        "images_generated": False,
    }
    write_json(
        output / "quality_review.json",
        {
            "semantic_review_status": "requires_human_review",
            "chapters": [
                {
                    "order": c.order,
                    "characters": len(c.content),
                    "within_target_600_1000": 600 <= len(c.content) <= 1000,
                    "latin_tokens": sorted(
                        set(re.findall(r"[A-Za-z]+", c.title + c.content))
                    ),
                }
                for c in chapters
            ],
        },
    )
    write_json(output / "generation.json", metadata)
    print(json.dumps({k: v for k, v in metadata.items() if k != "usage"}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="GitHub 저장소 URL 또는 수집 결과 폴더")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--model", default="")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    asyncio.run(generate(args.source, args.output, args.model, args.resume))
