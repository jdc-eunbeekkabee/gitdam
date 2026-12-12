"use client";

import { useRef, useState, type FormEvent } from "react";
import Link from "next/link";
import { ApiError } from "@/shared/api";
import { useRouter } from "next/navigation";
import { getStoryErrorMessage } from "@/entities/story";
import { useCreateStory } from "../model/useCreateStory";
import { validateRepositoryUrl } from "../model/validateRepositoryUrl";
import styles from "./RepositoryUrlInput.module.css";

export function RepositoryUrlInput() {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const [validationError, setValidationError] = useState("");
  const { create, state, isPending } = useCreateStory();
  const busy = isPending || state.status === "success";
  const error = validationError || (state.status === "error" ? getStoryErrorMessage(state.error) : "");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const url = validateRepositoryUrl(inputRef.current?.value ?? "");
    if (!url) {
      setValidationError("https://github.com/owner/repository 형식의 저장소 주소를 입력해 주세요.");
      inputRef.current?.focus();
      return;
    }
    setValidationError("");
    const story = await create(url);
    if (story) router.push(`/stories/${encodeURIComponent(story.id)}`);
  }

  return (
    <form className={styles.field} onSubmit={submit} noValidate aria-busy={busy}>
      <label className={styles.label} htmlFor="repository-url">GitHub 저장소 URL</label>
      <div className={styles.inputBar}>
        <svg className={styles.icon} width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <path d="M10 13a5 5 0 0 0 7 .1l3-3a5 5 0 0 0-7.1-7.1l-1.7 1.7" />
          <path d="M14 11a5 5 0 0 0-7-.1l-3 3a5 5 0 0 0 7.1 7.1l1.7-1.7" />
        </svg>
        <input
          className={styles.input}
          ref={inputRef}
          required
          readOnly={busy}
          aria-invalid={Boolean(validationError)}
          onChange={() => setValidationError("")}
          id="repository-url"
          name="repositoryUrl"
          type="url"
          placeholder="GitHub 저장소 URL을 입력하세요"
          aria-describedby={error ? "repository-url-hint repository-url-error" : "repository-url-hint"}
          autoCapitalize="none"
          autoCorrect="off"
          spellCheck={false}
        />
        <button type="submit" className={styles.submit} disabled={busy} aria-label={busy ? "동화 생성 요청 중" : "동화 만들기"}>
          <span aria-hidden="true">{busy ? "…" : "↑"}</span>
        </button>
      </div>
      <p className={styles.hint} id="repository-url-hint">
        저장소의 커밋 기록을 한 편의 전래동화로 만들어 드려요.
      </p>
      {busy && <p className={styles.feedback} role="status">{isPending ? "이야기 만들기를 요청하고 있어요…" : "이야기 페이지로 이동하고 있어요…"}</p>}
      {error && <p className={styles.error} id="repository-url-error" role="alert">{error}</p>}
      {state.status === "error" && state.error instanceof ApiError && state.error.status === 401 && <p className={styles.feedback}><Link href="/login">로그인하러 가기 →</Link></p>}
    </form>
  );
}
