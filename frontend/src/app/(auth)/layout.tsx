import Link from "next/link";
import { FolktaleLandscape } from "../_ui/FolktaleLandscape";
import styles from "./layout.module.css";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className={styles.shell}>
      <div className={styles.scenery} aria-hidden="true"><FolktaleLandscape /></div>
      <header className={styles.header}>
        <Link className={styles.brand} href="/" aria-label="gitdam 홈">gitdam<span aria-hidden="true">담</span></Link>
        <Link className={styles.homeLink} href="/">← 이야기 시작으로</Link>
      </header>
      <main className={styles.main}>{children}</main>
      <footer className={styles.footer}>당신의 기록이 오래도록 기억될 이야기로.</footer>
    </div>
  );
}
