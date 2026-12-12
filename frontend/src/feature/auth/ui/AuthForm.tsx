"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ApiError } from "@/shared/api";
import { useSignIn, useSignUp } from "../model/useAuthMutation";
import { validateAuthFields, type AuthField, type AuthErrors } from "../model/validation";
import { getAuthErrorMessage } from "../model/error-message";
import { useId, useState, type FormEvent } from "react";
import styles from "./AuthForm.module.css";

function AuthForm({ mode }: { mode: "login" | "signup" }) {
  const signup = mode === "signup";
  const router = useRouter();
  const signIn = useSignIn();
  const signUp = useSignUp();
  const mutation = signup ? signUp : signIn;
  const busy = mutation.isPending || mutation.state.status === "success";
  const prefix = useId();
  const [visible, setVisible] = useState(false);
  const [confirmationVisible, setConfirmationVisible] = useState(false);
  const [errors, setErrors] = useState<AuthErrors>({});
  const [notice, setNotice] = useState("");
  const id = (field: AuthField) => `${prefix}-${field}`;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const form = event.currentTarget;
    const data = new FormData(form);
    const nickname = String(data.get("nickname") ?? "").trim();
    const email = String(data.get("email") ?? "").trim();
    const password = String(data.get("password") ?? "");
    const confirmation = String(data.get("confirmation") ?? "");
    const emailInput = form.elements.namedItem("email") as HTMLInputElement;
    const next = validateAuthFields(mode, { nickname, email, password, confirmation }, !emailInput.validity.typeMismatch);
    setErrors(next);
    setNotice("");
    const firstField = Object.keys(next)[0];
    if (firstField) {
      (form.elements.namedItem(firstField) as HTMLInputElement)?.focus();
      return;
    }
    const result = signup
      ? await signUp.execute({ nickname, email, password })
      : await signIn.execute({ email, password });
    if (!result) return;
    if (result.error) {
      const message = getAuthErrorMessage(result.error);
      if (signup && result.error instanceof ApiError && result.error.status === 409) {
        setErrors({ email: message });
        emailInput.focus();
      } else setNotice(message);
      return;
    }
    form.reset();
    setVisible(false);
    setConfirmationVisible(false);
    if (!signup) {
      router.replace("/");
      router.refresh();
    }
  }

  function clearField(field: AuthField) {
    setNotice("");
    setErrors((previous) => ({ ...previous, [field]: undefined, ...(field === "password" ? { confirmation: undefined } : {}) }));
  }

  if (signup && signUp.state.status === "success") {
    return (
      <section className={styles.card} aria-labelledby={`${prefix}-success`}>
        <div className={styles.intro} role="status">
          <span className={styles.seal} aria-hidden="true">담</span>
          <p className={styles.eyebrow}>첫 장을 함께할 준비가 됐어요</p>
          <h1 id={`${prefix}-success`}>회원가입이 완료됐어요</h1>
          <p className={styles.description}>{signUp.state.user.nickname}님, 로그인하고 새로운 이야기를 시작해 보세요.</p>
        </div>
        <Link href="/login" className={styles.submit}>로그인하러 가기 <span aria-hidden="true">→</span></Link>
      </section>
    );
  }

  return (
    <section className={styles.card} aria-labelledby={`${prefix}-title`}>
      <div className={styles.intro}>
        <span className={styles.seal} aria-hidden="true">담</span>
        <p className={styles.eyebrow}>{signup ? "새로운 이야기의 첫 장" : "다시 펼치는 나의 이야기"}</p>
        <h1 id={`${prefix}-title`}>{signup ? "우리의 이야기를 시작해요" : "다시 만나 반가워요"}</h1>
        <p className={styles.description}>{signup ? "당신의 작은 기록도 한 편의 동화가 될 수 있어요." : "차곡차곡 쌓아 온 이야기, 이어서 펼쳐볼까요?"}</p>
      </div>
      <form className={styles.form} onSubmit={submit} noValidate aria-busy={busy}>
        {signup && <div className={styles.field}>
          <label htmlFor={id("nickname")}>닉네임</label>
          <input readOnly={busy} id={id("nickname")} name="nickname" autoComplete="nickname" placeholder="이야기에 남길 이름" required aria-invalid={Boolean(errors.nickname)} aria-describedby={errors.nickname ? `${id("nickname")}-error` : undefined} onChange={() => clearField("nickname")} />
          {errors.nickname && <p className={styles.error} id={`${id("nickname")}-error`}>{errors.nickname}</p>}
        </div>}
        <div className={styles.field}>
          <label htmlFor={id("email")}>이메일</label>
          <input readOnly={busy} id={id("email")} name="email" type="email" autoComplete="email" inputMode="email" autoCapitalize="none" spellCheck={false} placeholder="you@example.com" required aria-invalid={Boolean(errors.email)} aria-describedby={errors.email ? `${id("email")}-error` : undefined} onChange={() => clearField("email")} />
          {errors.email && <p className={styles.error} id={`${id("email")}-error`}>{errors.email}</p>}
        </div>
        <div className={styles.field}>
          <label htmlFor={id("password")}>비밀번호</label>
          <div className={styles.passwordBox}>
            <input readOnly={busy} id={id("password")} name="password" type={visible ? "text" : "password"} autoComplete={signup ? "new-password" : "current-password"} placeholder={signup ? "8자 이상 입력해 주세요" : "비밀번호를 입력해 주세요"} required minLength={signup ? 8 : undefined} aria-invalid={Boolean(errors.password)} aria-describedby={errors.password ? `${id("password")}-error` : undefined} onChange={() => clearField("password")} />
            <button type="button" className={styles.visibility} disabled={busy} onClick={() => setVisible((value) => !value)} aria-label="비밀번호 표시" aria-pressed={visible} aria-controls={id("password")}>{visible ? "숨기기" : "보기"}</button>
          </div>
          {errors.password && <p className={styles.error} id={`${id("password")}-error`}>{errors.password}</p>}
        </div>
        {signup && <div className={styles.field}>
          <label htmlFor={id("confirmation")}>비밀번호 확인</label>
          <div className={styles.passwordBox}>
            <input readOnly={busy} id={id("confirmation")} name="confirmation" type={confirmationVisible ? "text" : "password"} autoComplete="new-password" placeholder="비밀번호를 한 번 더 입력해 주세요" required aria-invalid={Boolean(errors.confirmation)} aria-describedby={errors.confirmation ? `${id("confirmation")}-error` : undefined} onChange={() => clearField("confirmation")} />
            <button type="button" className={styles.visibility} disabled={busy} onClick={() => setConfirmationVisible((value) => !value)} aria-label="비밀번호 확인 표시" aria-pressed={confirmationVisible} aria-controls={id("confirmation")}>{confirmationVisible ? "숨기기" : "보기"}</button>
          </div>
          {errors.confirmation && <p className={styles.error} id={`${id("confirmation")}-error`}>{errors.confirmation}</p>}
        </div>}
        {Object.keys(errors).some((field) => errors[field as AuthField]) && <p className={styles.srOnly} role="alert">입력 내용을 확인해 주세요.</p>}
        <button className={styles.submit} type="submit" disabled={busy}>{busy ? (signup ? "가입하는 중…" : "로그인하는 중…") : signup ? "회원가입" : "로그인"}<span aria-hidden="true">→</span></button>
        {mutation.state.status === "success" && !signup && <p className={styles.notice} role="status">로그인했어요. 메인 화면으로 이동합니다.</p>}
        {notice && <p className={styles.notice} role="alert">{notice}</p>}
      </form>
      <p className={styles.switch}>{signup ? "이미 함께하고 계신가요?" : "깃담이 처음이신가요?"} <Link href={signup ? "/login" : "/signup"}>{signup ? "로그인" : "회원가입"}</Link></p>
    </section>
  );
}

export function LoginForm() { return <AuthForm mode="login" />; }
export function SignupForm() { return <AuthForm mode="signup" />; }
