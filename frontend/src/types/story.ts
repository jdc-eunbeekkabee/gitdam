// backend/app/schemas/story.py와 같은 형식을 유지한다.

export type StoryStatus = "pending" | "ready" | "failed";

export interface Chapter {
  title: string;
  body: string;
  commit_shas: string[];
}

export interface Story {
  id: string;
  repo: string; // "owner/name"
  status: StoryStatus;
  title: string | null;
  chapters: Chapter[];
}
