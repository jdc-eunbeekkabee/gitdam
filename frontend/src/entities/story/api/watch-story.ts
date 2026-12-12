import { getStory } from "./story";
import { createPollingStorySubscription, type StorySubscription } from "./poll-story";

// Transport selection point. Replace with an SSE implementation when the
// event contract is agreed; hooks and rendering do not depend on polling.
export const watchStory: StorySubscription = createPollingStorySubscription({ getStory });
