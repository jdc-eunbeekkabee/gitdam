import { ApiError } from "@/shared/api";

export function getAuthErrorMessage(error: Error): string {
  if (error instanceof ApiError) {
    if (error.status === 401) return "이메일 또는 비밀번호가 올바르지 않아요.";
    if (error.status === 409) return "이미 사용 중인 이메일이에요. 다른 이메일로 가입하거나 로그인해 주세요.";
    if (error.status === 422) return "이메일 형식과 입력 조건을 다시 확인해 주세요.";
    if (error.status === 429) return "요청이 많아요. 잠시 후 다시 시도해 주세요.";
    return "인증 요청을 처리하지 못했어요. 잠시 후 다시 시도해 주세요.";
  }
  if (error.name === "TimeoutError") return "응답이 지연되고 있어요. 가입을 요청했다면 로그인 화면에서 가입 여부를 확인해 주세요.";
  if (error instanceof TypeError) return "인증 서버에 연결할 수 없어요. 서버 실행 상태와 연결을 확인해 주세요.";
  return "인증 응답을 확인하지 못했어요. 잠시 후 다시 시도해 주세요.";
}
