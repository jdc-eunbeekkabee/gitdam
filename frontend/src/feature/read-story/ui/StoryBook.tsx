"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { getStory, type Story } from "@/entities/story";
import { StoryReader } from "./StoryReader";
import styles from "./StoryReader.module.css";

type LoadState =
  | { kind: "loading" | "pending" | "failed" | "error" | "timeout" }
  | { kind: "ready"; story: Story };

const POLL_INTERVAL = 3_000;
const MAX_WAIT = 5 * 60_000;
const REQUEST_TIMEOUT = 15_000;

export function StoryBook({ storyId }: { storyId: string }) {
  const [state, setState] = useState<LoadState>({ kind: "loading" });
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let disposed = false;
    let pollTimer: ReturnType<typeof setTimeout> | undefined;
    const controller = new AbortController();
    const startedAt = Date.now();

    async function poll() {
      try {
        const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(REQUEST_TIMEOUT)]);
        const story = await getStory(storyId, signal);
        if (disposed) return;
        if (story.status === "ready") {
          setState({ kind: "ready", story });
        } else if (story.status === "failed") {
          setState({ kind: "failed" });
        } else if (Date.now() - startedAt >= MAX_WAIT) {
          setState({ kind: "timeout" });
        } else {
          setState({ kind: "pending" });
          pollTimer = setTimeout(poll, POLL_INTERVAL);
        }
      } catch {
        if (!disposed) setState({ kind: "error" });
      }
    }

    void poll();
    return () => {
      disposed = true;
      controller.abort();
      clearTimeout(pollTimer);
    };
  }, [storyId, attempt]);

  if (state.kind === "ready") return <StoryReader story={state.story} />;

  const waiting = state.kind === "loading" || state.kind === "pending";
  const messages = {
    loading: ["이야기를 펼치고 있어요", "잠시만 기다려 주세요."],
    pending: ["옛날 옛적, 이야기를 짓는 중…", "커밋에 담긴 발자취를 한 장 한 장 엮고 있어요. 완성되면 자동으로 펼쳐 드릴게요."],
    failed: ["이야기를 완성하지 못했어요", "동화 생성에 실패했어요. 잠시 후 새 이야기를 시작해 주세요."],
    error: ["이야기를 불러오지 못했어요", "연결 상태를 확인하고 다시 시도해 주세요. 저장소의 이야기가 아직 없을 수도 있어요."],
    timeout: ["이야기를 짓는 데 시간이 걸리고 있어요", "자동 확인을 잠시 멈췄어요. 아래 버튼으로 완성 여부를 다시 확인할 수 있어요."],
  };
  const [title, description] = messages[state.kind];

  return (
    <main className={styles.statusPage}>
      <Link href="/" className={styles.brand}>gitdam</Link>
      <section className={styles.statusCard} role={waiting ? "status" : "alert"} aria-live="polite">
        <span className={styles.seal} aria-hidden="true">담</span>
        <h1>{title}</h1>
        <p>{description}</p>
        {waiting && <span className={styles.loadingDots} aria-hidden="true">◆ ◆ ◆</span>}
      </section>
      <div className={styles.actions}>
        {!waiting && state.kind !== "failed" && (
          <button className={styles.button} onClick={() => { setState({ kind: "loading" }); setAttempt((value) => value + 1); }}>
            다시 불러오기
          </button>
        )}
        <Link href="/" className={styles.textLink}>처음으로 돌아가기</Link>
      </div>
    </main>
  );
}
