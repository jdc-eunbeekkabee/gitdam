import type { Story } from "../model/types";

export interface StoryObserver {
  onStory: (story: Story) => void;
  onError: (error: Error) => void;
}

/** SSE can implement this same contract; cleanup closes the stream. */
export type StorySubscription = (id: string, observer: StoryObserver) => () => void;

export class StoryWaitTimeoutError extends Error {
  constructor() {
    super("Story generation is taking longer than the observation window");
    this.name = "StoryWaitTimeoutError";
  }
}

interface PollingOptions {
  getStory: (id: string, signal: AbortSignal) => Promise<Story>;
  intervalMs?: number;
  maxWaitMs?: number;
  requestTimeoutMs?: number;
}

export function createPollingStorySubscription({
  getStory,
  intervalMs = 3_000,
  maxWaitMs = 5 * 60_000,
  requestTimeoutMs = 15_000,
}: PollingOptions): StorySubscription {
  return (id, observer) => {
    const controller = new AbortController();
    let stopped = false;
    let pollTimer: ReturnType<typeof setTimeout> | undefined;
    let requestTimer: ReturnType<typeof setTimeout> | undefined;
    const deadline = setTimeout(() => {
      if (stopped) return;
      stop();
      observer.onError(new StoryWaitTimeoutError());
    }, maxWaitMs);

    function stop() {
      stopped = true;
      clearTimeout(deadline);
      clearTimeout(pollTimer);
      clearTimeout(requestTimer);
      controller.abort();
    }

    async function poll() {
      const requestController = new AbortController();
      const abort = () => requestController.abort();
      controller.signal.addEventListener("abort", abort, { once: true });
      requestTimer = setTimeout(() => requestController.abort(new DOMException("Request timed out", "TimeoutError")), requestTimeoutMs);
      try {
        const story = await getStory(id, requestController.signal);
        if (stopped) return;
        if (story.status !== "pending") stop();
        observer.onStory(story);
        if (!stopped) pollTimer = setTimeout(poll, intervalMs);
      } catch (error) {
        if (stopped) return;
        stop();
        observer.onError(error instanceof Error ? error : new Error("Story request failed"));
      } finally {
        clearTimeout(requestTimer);
        controller.signal.removeEventListener("abort", abort);
      }
    }

    void poll();
    return stop;
  };
}
