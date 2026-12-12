import Link from "next/link";
import { RepositoryUrlInput } from "@/feature/enter-repository-url";
import { FolktaleLandscape } from "./_ui/FolktaleLandscape";
import styles from "./page.module.css";

export default function Home() {
  return (
    <div className={styles.home}>
      <div className={styles.scenery} aria-hidden="true">
        <FolktaleLandscape />
      </div>
      <header className={styles.header}>
        <Link className={styles.logo} href="/" aria-label="gitdam 홈">gitdam</Link>
        <nav className={styles.authNav} aria-label="회원 메뉴">
          <Link href="/login">로그인</Link>
          <Link href="/signup" className={styles.signupLink}>회원가입</Link>
        </nav>
      </header>

      <main className={styles.main}>
        <section className={styles.composer} aria-labelledby="home-heading">
          <p className={styles.onceUpon}>옛날 옛적, 어느 저장소에…</p>
          <h1 className={styles.title} id="home-heading">당신의 커밋이 동화가 되는 곳</h1>
          <RepositoryUrlInput />
        </section>
      </main>

      <footer className={styles.footer}>커밋에 담긴 기록, 하나의 이야기로.</footer>
    </div>
  );
}
