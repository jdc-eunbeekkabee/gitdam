"use client";

import { useCallback, useEffect, useState } from "react";
import { watchStory, StoryWaitTimeoutError, type Story, type StorySubscription } from "@/entities/story";

export type StoryQueryState =
  | { kind: "loading" }
  | { kind: "pending" | "failed" | "ready"; story: Story }
  | { kind: "error" | "timeout"; error: Error };

/** A stable subscription contract keeps polling/SSE outside the UI. */
export function useStory(storyId: string, subscribe: StorySubscription = watchStory) {
  const [attempt, setAttempt] = useState(0);
  const [snapshot, setSnapshot] = useState<{ id: string; attempt: number; state: StoryQueryState } | null>(null);
  useEffect(() => {
    let active = true;
    const publish = (state: StoryQueryState) => {
      if (active) setSnapshot({ id: storyId, attempt, state });
    };
    const unsubscribe = subscribe(storyId, {
      onStory: (story) => publish({ kind: story.status, story }),
      onError: (error) => publish({ kind: error instanceof StoryWaitTimeoutError ? "timeout" : "error", error }),
    });
    return () => { active = false; unsubscribe(); };
  }, [storyId, attempt, subscribe]);

  const state: StoryQueryState = snapshot?.id === storyId && snapshot.attempt === attempt ? snapshot.state : { kind: "loading" };
  const refetch = useCallback(() => setAttempt((value) => value + 1), []);
  return { state, refetch };
}
