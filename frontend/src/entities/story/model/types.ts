// UI model. BE camelCase / uppercase statuses are mapped in adapter.ts.

export type StoryStage = "PENDING" | "COLLECTING" | "SPLITTING" | "WRITING" | "DRAWING" | "DONE" | "FAILED";
export interface StoryCreated { id: string; status: StoryStatus; stage: StoryStage }

export type StoryStatus = "pending" | "ready" | "failed";

export interface StorySummary extends StoryCreated {
  title: string | null;
  repo: string;
  createdAt: string;
}

export interface Chapter {
  title: string;
  body: string;
  commit_shas: string[];
}

// Ordered chapter image URLs adapted for the image book viewer.
export interface StoryPageImage {
  src: string;
  alt: string;
  density?: "hard" | "soft";
}

export interface Story {
  id: string;
  repo: string; // "owner/name"
  status: StoryStatus;
  stage?: StoryStage;
  title: string | null;
  chapters: Chapter[];
  pages?: StoryPageImage[];
}
