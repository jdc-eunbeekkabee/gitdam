import type { Story, StoryCreated, StoryStage, StoryStatus, StorySummary } from "./types";

const stages: readonly string[] = ["PENDING", "COLLECTING", "SPLITTING", "WRITING", "DRAWING", "DONE", "FAILED"];
function record(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("Invalid story response");
  return value as Record<string, unknown>;
}
function text(value: unknown): string {
  if (typeof value !== "string") throw new Error("Invalid story response");
  return value;
}
function status(stage: unknown): { stage: StoryStage; status: StoryStatus } {
  if (typeof stage !== "string" || !stages.includes(stage)) throw new Error("Invalid story status");
  return { stage: stage as StoryStage, status: stage === "DONE" ? "ready" : stage === "FAILED" ? "failed" : "pending" };
}

export function mapStoryCreated(value: unknown): StoryCreated {
  const dto = record(value);
  const id = text(dto.storyId);
  if (!id.trim()) throw new Error("Invalid story ID");
  return { id, ...status(dto.status) };
}

function storyMetadata(dto: Record<string, unknown>) {
  const repo = record(dto.repo);
  return {
    title: dto.title === null ? null : text(dto.title),
    repo: `${text(repo.owner)}/${text(repo.name)}`,
  };
}

export function mapStoryList(value: unknown): StorySummary[] {
  if (!Array.isArray(value)) throw new Error("Invalid story list");
  return value.map((item) => {
    const dto = record(item);
    const createdAt = text(dto.createdAt);
    if (!Number.isFinite(Date.parse(createdAt))) throw new Error("Invalid story date");
    return { ...mapStoryCreated(dto), ...storyMetadata(dto), createdAt };
  });
}

export function mapStory(value: unknown): Story {
  const dto = record(value);
  const created = mapStoryCreated(dto);
  if (!Array.isArray(dto.chapters)) throw new Error("Invalid story chapters");
  const chapters = dto.chapters.map((value) => {
    const chapter = record(value);
    const images = chapter.images ?? [];
    if (typeof chapter.order !== "number" || !Number.isFinite(chapter.order) || !Array.isArray(images)) throw new Error("Invalid story chapter");
    return { order: chapter.order, title: text(chapter.title), content: text(chapter.content), images: images.map(text) };
  }).sort((a, b) => a.order - b.order);
  return {
    ...created,
    ...storyMetadata(dto),
    chapters: chapters.map((chapter) => ({ title: chapter.title, body: chapter.content, commit_shas: [] })),
    pages: chapters.flatMap((chapter) => chapter.images.map((src, index) => ({ src, alt: `${chapter.title} · ${index + 1}번째 그림. ${chapter.content}` }))),
  };
}
