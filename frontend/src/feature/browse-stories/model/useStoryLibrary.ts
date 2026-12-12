"use client";

import { useEffect, useState } from "react";
import { listStories, type StorySummary } from "@/entities/story";
import { ApiError } from "@/shared/api";

type LibraryState =
  | { kind: "loading" | "anonymous" | "error" }
  | { kind: "ready"; stories: StorySummary[] };

export function useStoryLibrary() {
  const [attempt, setAttempt] = useState(0);
  const [result, setResult] = useState<{ attempt: number; state: LibraryState }>();

  useEffect(() => {
    const controller = new AbortController();

    async function load() {
      try {
        const stories = await listStories(controller.signal);
        if (!controller.signal.aborted) {
          setResult({ attempt, state: { kind: "ready", stories } });
        }
      } catch (error) {
        if (!controller.signal.aborted) {
          const kind = error instanceof ApiError && error.status === 401 ? "anonymous" : "error";
          setResult({ attempt, state: { kind } });
        }
      }
    }

    void load();
    return () => controller.abort();
  }, [attempt]);

  const state: LibraryState = result?.attempt === attempt ? result.state : { kind: "loading" };
  return { state, retry: () => setAttempt((value) => value + 1) };
}
