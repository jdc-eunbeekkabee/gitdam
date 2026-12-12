"use client";

import Link from "next/link";
import type { Story } from "@/entities/story";
import { useMemo } from "react";
import { FlipBook, type FlipBookPage } from "@/shared/ui/flip-book";
import styles from "./StoryReader.module.css";

export function StoryReader({ story, preview = false }: { story: Story; preview?: boolean }) {
  const pages = useMemo<readonly FlipBookPage[]>(() => {
    const chapters = story.chapters.filter((chapter) => chapter.body.trim());
    if (!preview && chapters.length) {
      return chapters.map(({ title, body }) => ({ title, body }));
    }
    return story.pages ?? [];
  }, [preview, story.chapters, story.pages]);

  return (
    <div className={styles.reader}>
      <header className={styles.header}>
        <Link href="/" className={styles.brand}>gitdam<span className={styles.seal} aria-hidden="true">담</span></Link>
        <Link href={preview ? "/" : "/stories"} className={styles.textLink}>
          {preview ? "책 덮기 ↗" : "서재로 돌아가기"}
        </Link>
      </header>
      <main className={styles.readingRoom}>
        <div className={styles.intro}>
          <p className={styles.eyebrow}>{preview ? "이미지 목업 · 책장 넘김 미리보기" : "당신의 기록으로 엮은 한 권의 동화"}</p>
          <h1 className={styles.bookTitle}>{story.title || "어느 저장소의 이야기"}</h1>
        </div>
        {pages.length > 0 ? (
          <FlipBook key={story.id} pages={pages} />
        ) : (
          <p className={styles.empty}>아직 읽을 수 있는 동화 본문이 없어요.</p>
        )}
      </main>
    </div>
  );
}
