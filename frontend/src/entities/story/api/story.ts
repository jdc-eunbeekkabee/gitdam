import { request } from "@/shared/api";
import type { Story, StoryCreated, StorySummary } from "../model/types";
import { mapStory, mapStoryCreated, mapStoryList } from "../model/adapter";

export async function listStories(signal?: AbortSignal): Promise<StorySummary[]> {
  return mapStoryList(await request<unknown>("/stories", { signal, cache: "no-store" }));
}

export async function createStory(repoUrl: string, signal?: AbortSignal): Promise<StoryCreated> {
  return mapStoryCreated(await request<unknown>("/stories", {
    signal,
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repoUrl, style: "TRADITIONAL" }),
  }));
}

export async function getStory(id: string, signal?: AbortSignal): Promise<Story> {
  return mapStory(await request<unknown>(`/stories/${encodeURIComponent(id)}`, { signal, cache: "no-store" }));
}
