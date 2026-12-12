export type AuthField = "nickname" | "email" | "password" | "confirmation";
export type AuthErrors = Partial<Record<AuthField, string>>;

export function validateAuthFields(mode: "login" | "signup", input: {
  nickname: string; email: string; password: string; confirmation: string;
}, emailValid: boolean): AuthErrors {
  const errors: AuthErrors = {};
  if (mode === "signup") {
    const length = Array.from(input.nickname.trim()).length;
    if (length < 1 || length > 30) errors.nickname = "닉네임은 1~30자로 입력해 주세요.";
  }
  if (!input.email.trim() || !emailValid) errors.email = "올바른 이메일 주소를 입력해 주세요.";
  if (!input.password) errors.password = "비밀번호를 입력해 주세요.";
  else if (mode === "signup") {
    if (Array.from(input.password).length < 8) errors.password = "비밀번호는 8자 이상으로 입력해 주세요.";
    else if (new TextEncoder().encode(input.password).length > 72) errors.password = "비밀번호는 72바이트 이내로 입력해 주세요. 한글은 보통 한 글자에 3바이트예요.";
  }
  if (mode === "signup" && (!input.confirmation || input.confirmation !== input.password)) errors.confirmation = "비밀번호가 일치하지 않아요.";
  return errors;
}
