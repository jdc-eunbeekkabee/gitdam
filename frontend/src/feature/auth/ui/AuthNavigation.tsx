"use client";

import Link from "next/link";
import { useSession } from "../model/useSession";
import styles from "./AuthNavigation.module.css";

export function AuthNavigation() {
  const { state, logout, isLoggingOut, error, refresh } = useSession();
  return (
    <nav className={styles.nav} aria-label="회원 메뉴">
      {state.kind === "loading" && <span className={styles.muted} role="status">로그인 확인 중…</span>}
      {state.kind === "anonymous" && <><Link href="/login">로그인</Link><Link href="/signup" className={styles.pill}>회원가입</Link></>}
      {state.kind === "authenticated" && (
        <>
          <Link href="/stories">내 서재</Link>
          <span className={styles.nickname}>{state.user.nickname}님</span>
          <button className={styles.pill} onClick={logout} disabled={isLoggingOut}>
            {isLoggingOut ? "로그아웃 중…" : "로그아웃"}
          </button>
        </>
      )}
      {state.kind === "error" && <button className={styles.pill} onClick={refresh}>로그인 상태 다시 확인</button>}
      {error && <p role="alert" className={styles.error}>{error}</p>}
    </nav>
  );
}
