"use client";

import Link from "next/link";
import type { StoryStatus } from "@/entities/story";
import { useStoryLibrary } from "../model/useStoryLibrary";
import styles from "./StoryShelf.module.css";

const statusLabels: Record<StoryStatus, string> = {
  ready: "완성",
  pending: "만드는 중",
  failed: "생성 실패",
};

const dateFormat = new Intl.DateTimeFormat("ko-KR", { dateStyle: "medium" });

export function StoryShelf() {
  const { state, retry } = useStoryLibrary();

  if (state.kind !== "ready") {
    return (
      <div className={styles.notice}>
        {state.kind === "loading" && <p role="status">서재를 불러오는 중이에요…</p>}
        {state.kind === "anonymous" && (
          <>
            <p>내 동화를 보려면 로그인해 주세요.</p>
            <Link className={styles.action} href="/login">로그인하기</Link>
          </>
        )}
        {state.kind === "error" && (
          <>
            <p role="alert">서재를 불러오지 못했어요.</p>
            <button className={styles.action} type="button" onClick={retry}>다시 불러오기</button>
          </>
        )}
      </div>
    );
  }

  if (state.stories.length === 0) {
    return (
      <div className={styles.notice}>
        <p>아직 서재에 담긴 동화가 없어요.</p>
        <Link className={styles.action} href="/">첫 동화 만들기</Link>
      </div>
    );
  }

  return (
    <ul className={styles.shelf} aria-label="내 동화 목록">
      {state.stories.map((story) => (
        <li key={story.id}>
          <Link href={`/stories/${encodeURIComponent(story.id)}`} className={styles.book}>
            <div className={styles.cover}>
              <span className={styles.status} data-status={story.status}>{statusLabels[story.status]}</span>
              <h2>{story.title?.trim() || `${story.repo.split("/").at(-1)} 이야기`}</h2>
            </div>
            <div className={styles.details}>
              <span>{story.repo}</span>
              <time dateTime={story.createdAt}>{dateFormat.format(new Date(story.createdAt))}</time>
            </div>
          </Link>
        </li>
      ))}
    </ul>
  );
}
