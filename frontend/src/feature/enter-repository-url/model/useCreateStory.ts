"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { createStory, type StoryCreated } from "@/entities/story";

type CreationState =
  | { status: "idle" | "pending" }
  | { status: "success"; story: StoryCreated }
  | { status: "error"; error: Error };

export function useCreateStory() {
  const [state, setState] = useState<CreationState>({ status: "idle" });
  const mounted = useRef(false);
  const activeRequest = useRef<AbortController | null>(null);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; activeRequest.current?.abort(); };
  }, []);

  const create = useCallback(async (repoUrl: string): Promise<StoryCreated | null> => {
    if (activeRequest.current) return null;
    const controller = new AbortController();
    activeRequest.current = controller;
    setState({ status: "pending" });
    const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), 30_000);
    try {
      const story = await createStory(repoUrl, controller.signal);
      if (controller.signal.aborted || !mounted.current) return null;
      setState({ status: "success", story });
      return story;
    } catch (error) {
      // Unmount cancellation does not update state. A timeout remains visible.
      if (mounted.current && (!controller.signal.aborted || controller.signal.reason?.name === "TimeoutError")) {
        setState({ status: "error", error: error instanceof Error ? error : new Error("Story creation failed") });
      }
      return null;
    } finally {
      clearTimeout(timeout);
      if (activeRequest.current === controller) activeRequest.current = null;
    }
  }, []);

  return { create, state, isPending: state.status === "pending" };
}
