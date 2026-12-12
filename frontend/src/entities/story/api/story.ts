import { request } from "@/shared/api";
import type { Story } from "../model/types";

export function createStory(repoUrl: string): Promise<Story> {
  return request("/stories", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ repo_url: repoUrl }),
  });
}

export function getStory(id: string, signal?: AbortSignal): Promise<Story> {
  return request(`/stories/${encodeURIComponent(id)}`, { signal, cache: "no-store" });
}
