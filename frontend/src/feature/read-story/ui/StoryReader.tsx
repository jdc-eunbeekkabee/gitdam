"use client";

import Link from "next/link";
import type { Story } from "@/entities/story";
import { FlipBook } from "@/shared/ui/flip-book";
import styles from "./StoryReader.module.css";

export function StoryReader({ story, preview = false }: { story: Story; preview?: boolean }) {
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
        {story.pages?.length ? <FlipBook key={story.id} pages={story.pages} /> : <div className={styles.empty}><p>아직 동화 이미지가 준비되지 않았어요.</p><Link href="/stories/preview" className={styles.textLink}>목업 동화책 미리보기 →</Link></div>}
      </main>
    </div>
  );
}
