import { request } from "@/shared/api";
import type { Story } from "../model/types";

export async function createStory(repoUrl: string, signal?: AbortSignal): Promise<Story> {
  const story = await request<Story>("/stories", {
    signal,
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
  return validateStory(story);
}

export async function getStory(id: string, signal?: AbortSignal): Promise<Story> {
  const story = await request<Story>(`/stories/${encodeURIComponent(id)}`, { signal, cache: "no-store" });
  return validateStory(story);
}

function validateStory(story: Story): Story {
  if (!story || typeof story.id !== "string" || !story.id.trim() || !["pending", "ready", "failed"].includes(story.status)) {
    throw new Error("Invalid story response");
  }
  return story;
}
