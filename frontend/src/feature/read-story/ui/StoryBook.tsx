"use client";

import Link from "next/link";
import { ApiError } from "@/shared/api";
import { getStoryErrorMessage } from "@/entities/story";
import { useStory } from "../model/useStory";
import { StoryReader } from "./StoryReader";
import styles from "./StoryReader.module.css";

export function StoryBook({ storyId }: { storyId: string }) {
  const { state, refetch } = useStory(storyId);

  if (state.kind === "ready") return <StoryReader story={state.story} />;

  const stageText = {
    PENDING: "이야기 만들기를 준비하고 있어요",
    COLLECTING: "저장소의 발자취를 모으고 있어요",
    SPLITTING: "기록을 이야기의 장으로 나누고 있어요",
    WRITING: "전래동화를 쓰고 있어요",
    DRAWING: "동화 속 장면을 그리고 있어요",
    DONE: "이야기를 완성했어요",
    FAILED: "이야기를 완성하지 못했어요",
  };
  const needsLogin = state.kind === "error" && state.error instanceof ApiError && state.error.status === 401;
  const waiting = state.kind === "loading" || state.kind === "pending";
  const messages = {
    loading: ["이야기를 펼치고 있어요", "잠시만 기다려 주세요."],
    pending: [state.kind === "pending" && state.story.stage ? stageText[state.story.stage] : "옛날 옛적, 이야기를 짓는 중…", "커밋에 담긴 발자취를 한 장 한 장 엮고 있어요. 완성되면 자동으로 펼쳐 드릴게요."],
    failed: ["이야기를 완성하지 못했어요", "동화 생성에 실패했어요. 잠시 후 새 이야기를 시작해 주세요."],
    error: ["이야기를 불러오지 못했어요", state.kind === "error" ? getStoryErrorMessage(state.error) : ""],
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
        {needsLogin && <Link href="/login" className={styles.button}>로그인하기</Link>}
        {!waiting && state.kind !== "failed" && (
          <button className={styles.button} onClick={refetch}>
            다시 불러오기
          </button>
        )}
        <Link href="/stories" className={styles.textLink}>서재로 돌아가기</Link>
        <Link href="/" className={styles.textLink}>처음으로 돌아가기</Link>
      </div>
    </main>
  );
}
