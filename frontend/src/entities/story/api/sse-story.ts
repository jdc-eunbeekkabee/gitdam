import type { Story } from "../model/types";
import { StoryWaitTimeoutError, type StorySubscription } from "./poll-story";

interface Options {
  getStory: (id: string, signal: AbortSignal) => Promise<Story>;
  mapStory: (value: unknown) => Story;
  openStream: (id: string, callbacks: { message: (data: string) => void; error: () => void }) => () => void;
  maxWaitMs?: number;
  requestTimeoutMs?: number;
  reconnectMs?: number;
}

/** Initial GET and error recovery retain HTTP status errors hidden by EventSource. */
export function createSseStorySubscription({ getStory, mapStory, openStream, maxWaitMs = 300_000, requestTimeoutMs = 15_000, reconnectMs = 1_000 }: Options): StorySubscription {
  return (id, observer) => {
    let stopped = false;
    let failures = 0;
    let closeStream: (() => void) | undefined;
    let reconnect: ReturnType<typeof setTimeout> | undefined;
    let request: AbortController | undefined;
    const deadline = setTimeout(() => fail(new StoryWaitTimeoutError()), maxWaitMs);

    function stop() {
      stopped = true;
      closeStream?.();
      clearTimeout(deadline);
      clearTimeout(reconnect);
      request?.abort();
    }
    function fail(error: Error) {
      if (stopped) return;
      stop();
      observer.onError(error);
    }
    function publish(story: Story) {
      if (stopped) return;
      if (story.id !== id) { fail(new Error("Story ID mismatch")); return; }
      if (story.status !== "pending") stop();
      observer.onStory(story);
    }
    function connect() {
      if (stopped) return;
      try {
        closeStream = openStream(id, {
          message(data) {
            if (stopped) return;
            try { publish(mapStory(JSON.parse(data))); } catch { fail(new Error("Invalid story event")); }
          },
          error() {
            if (stopped) return;
            closeStream?.();
            // Prevent browser auto-reconnect loops (including expired sessions).
            if (++failures > 3) { fail(new Error("Story connection interrupted")); return; }
            clearTimeout(reconnect);
            reconnect = setTimeout(() => void refresh(), reconnectMs);
          },
        });
        if (stopped) closeStream();
      } catch (error) { fail(error instanceof Error ? error : new Error("Story connection failed")); }
    }
    async function refresh() {
      if (stopped) return;
      const controller = new AbortController();
      request = controller;
      const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), requestTimeoutMs);
      try {
        publish(await getStory(id, controller.signal));
        if (!stopped) connect();
      } catch (error) { fail(error instanceof Error ? error : new Error("Story request failed")); }
      finally { clearTimeout(timeout); }
    }
    void refresh();
    return stop;
  };
}
