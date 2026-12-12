import type { Metadata } from "next";
import Link from "next/link";
import { StoryShelf } from "@/feature/browse-stories";
import styles from "./page.module.css";

export const metadata: Metadata = { title: "내 서재 | gitdam" };

export default function StoryLibraryPage() {
  return (
    <div className={styles.library}>
      <header className={styles.header}>
        <Link href="/" className={styles.brand}>gitdam</Link>
        <Link href="/" className={styles.newStory}>새 동화 만들기 <span aria-hidden="true">↗</span></Link>
      </header>
      <main className={styles.main}>
        <h1>내 서재</h1>
        <StoryShelf />
      </main>
    </div>
  );
}
