"use client";

import Link from "next/link";
import { useId, useState, type FormEvent } from "react";
import styles from "./AuthForm.module.css";

type FieldName = "nickname" | "email" | "password" | "confirmation";
type Errors = Partial<Record<FieldName, string>>;

function AuthForm({ mode }: { mode: "login" | "signup" }) {
  const signup = mode === "signup";
  const prefix = useId();
  const [visible, setVisible] = useState(false);
  const [confirmationVisible, setConfirmationVisible] = useState(false);
  const [errors, setErrors] = useState<Errors>({});
  const [notice, setNotice] = useState("");
  const id = (field: FieldName) => `${prefix}-${field}`;

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const nickname = String(data.get("nickname") ?? "").trim();
    const email = String(data.get("email") ?? "").trim();
    const password = String(data.get("password") ?? "");
    const confirmation = String(data.get("confirmation") ?? "");
    const next: Errors = {};
    if (signup && (nickname.length < 2 || nickname.length > 20)) next.nickname = "닉네임은 2~20자로 입력해 주세요.";
    const emailInput = form.elements.namedItem("email") as HTMLInputElement;
    if (!email || emailInput.validity.typeMismatch) next.email = "올바른 이메일 주소를 입력해 주세요.";
    if (!password) next.password = "비밀번호를 입력해 주세요.";
    else if (signup && password.length < 8) next.password = "비밀번호는 8자 이상으로 입력해 주세요.";
    if (signup && (!confirmation || confirmation !== password)) next.confirmation = "비밀번호가 일치하지 않아요.";
    setErrors(next);
    setNotice("");
    const firstField = Object.keys(next)[0];
    if (firstField) {
      (form.elements.namedItem(firstField) as HTMLInputElement)?.focus();
      return;
    }
    // Authentication endpoints are not available yet. Do not store credentials
    // or simulate a successful login/account creation.
    setNotice(`${signup ? "회원가입" : "로그인"} 기능을 준비하고 있어요. 입력한 정보는 저장하거나 전송하지 않았어요.`);
  }

  function clearField(field: FieldName) {
    setNotice("");
    setErrors((previous) => ({ ...previous, [field]: undefined, ...(field === "password" ? { confirmation: undefined } : {}) }));
  }

  return (
    <section className={styles.card} aria-labelledby={`${prefix}-title`}>
      <div className={styles.intro}>
        <span className={styles.seal} aria-hidden="true">담</span>
        <p className={styles.eyebrow}>{signup ? "새로운 이야기의 첫 장" : "다시 펼치는 나의 이야기"}</p>
        <h1 id={`${prefix}-title`}>{signup ? "우리의 이야기를 시작해요" : "다시 만나 반가워요"}</h1>
        <p className={styles.description}>{signup ? "당신의 작은 기록도 한 편의 동화가 될 수 있어요." : "차곡차곡 쌓아 온 이야기, 이어서 펼쳐볼까요?"}</p>
      </div>
      <form className={styles.form} onSubmit={submit} noValidate>
        {signup && <div className={styles.field}>
          <label htmlFor={id("nickname")}>닉네임</label>
          <input id={id("nickname")} name="nickname" autoComplete="nickname" placeholder="이야기에 남길 이름" required minLength={2} maxLength={20} aria-invalid={Boolean(errors.nickname)} aria-describedby={errors.nickname ? `${id("nickname")}-error` : undefined} onChange={() => clearField("nickname")} />
          {errors.nickname && <p className={styles.error} id={`${id("nickname")}-error`}>{errors.nickname}</p>}
        </div>}
        <div className={styles.field}>
          <label htmlFor={id("email")}>이메일</label>
          <input id={id("email")} name="email" type="email" autoComplete="email" inputMode="email" autoCapitalize="none" spellCheck={false} placeholder="you@example.com" required aria-invalid={Boolean(errors.email)} aria-describedby={errors.email ? `${id("email")}-error` : undefined} onChange={() => clearField("email")} />
          {errors.email && <p className={styles.error} id={`${id("email")}-error`}>{errors.email}</p>}
        </div>
        <div className={styles.field}>
          <label htmlFor={id("password")}>비밀번호</label>
          <div className={styles.passwordBox}>
            <input id={id("password")} name="password" type={visible ? "text" : "password"} autoComplete={signup ? "new-password" : "current-password"} placeholder={signup ? "8자 이상 입력해 주세요" : "비밀번호를 입력해 주세요"} required minLength={signup ? 8 : undefined} aria-invalid={Boolean(errors.password)} aria-describedby={errors.password ? `${id("password")}-error` : undefined} onChange={() => clearField("password")} />
            <button type="button" className={styles.visibility} onClick={() => setVisible((value) => !value)} aria-label="비밀번호 표시" aria-pressed={visible} aria-controls={id("password")}>{visible ? "숨기기" : "보기"}</button>
          </div>
          {errors.password && <p className={styles.error} id={`${id("password")}-error`}>{errors.password}</p>}
        </div>
        {signup && <div className={styles.field}>
          <label htmlFor={id("confirmation")}>비밀번호 확인</label>
          <div className={styles.passwordBox}>
            <input id={id("confirmation")} name="confirmation" type={confirmationVisible ? "text" : "password"} autoComplete="new-password" placeholder="비밀번호를 한 번 더 입력해 주세요" required aria-invalid={Boolean(errors.confirmation)} aria-describedby={errors.confirmation ? `${id("confirmation")}-error` : undefined} onChange={() => clearField("confirmation")} />
            <button type="button" className={styles.visibility} onClick={() => setConfirmationVisible((value) => !value)} aria-label="비밀번호 확인 표시" aria-pressed={confirmationVisible} aria-controls={id("confirmation")}>{confirmationVisible ? "숨기기" : "보기"}</button>
          </div>
          {errors.confirmation && <p className={styles.error} id={`${id("confirmation")}-error`}>{errors.confirmation}</p>}
        </div>}
        {Object.keys(errors).some((field) => errors[field as FieldName]) && <p className={styles.srOnly} role="alert">입력 내용을 확인해 주세요.</p>}
        <button className={styles.submit} type="submit">{signup ? "회원가입" : "로그인"}<span aria-hidden="true">→</span></button>
        {notice && <p className={styles.notice} role="status">{notice}</p>}
      </form>
      <p className={styles.switch}>{signup ? "이미 함께하고 계신가요?" : "깃담이 처음이신가요?"} <Link href={signup ? "/login" : "/signup"}>{signup ? "로그인" : "회원가입"}</Link></p>
    </section>
  );
}

export function LoginForm() { return <AuthForm mode="login" />; }
export function SignupForm() { return <AuthForm mode="signup" />; }
