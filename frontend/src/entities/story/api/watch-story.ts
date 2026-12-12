import { apiUrl } from "@/shared/api";
import { getStory } from "./story";
import { mapStory } from "../model/adapter";
import { createSseStorySubscription } from "./sse-story";
import type { StorySubscription } from "./poll-story";

export const watchStory: StorySubscription = createSseStorySubscription({
  getStory,
  mapStory,
  openStream(id, callbacks) {
    const stream = new EventSource(apiUrl(`/stories/${encodeURIComponent(id)}/events`), { withCredentials: true });
    stream.onmessage = (event) => callbacks.message(event.data);
    stream.onerror = () => callbacks.error();
    return () => { stream.onmessage = null; stream.onerror = null; stream.close(); };
  },
});
