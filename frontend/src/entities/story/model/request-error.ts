import { ApiError } from "@/shared/api";

export function getStoryErrorMessage(error: Error): string {
  if (error instanceof ApiError) {
    if (error.status === 501) return "동화 생성 서비스를 준비 중이에요. 잠시 후 다시 시도해 주세요.";
    if (error.status === 404) return "이야기를 찾을 수 없어요. 주소를 확인하거나 새 이야기를 시작해 주세요.";
    if (error.status === 400 || error.status === 422) return "저장소 주소를 확인해 주세요.";
    if (error.status === 401) return "로그인이 필요해요. 로그인 후 다시 시도해 주세요.";
    if (error.status === 403) return "이 요청에 접근할 권한이 없어요.";
    if (error.status === 429) return "요청이 많아요. 잠시 후 다시 시도해 주세요.";
  }
  if (error.name === "TimeoutError" || error.name === "AbortError") return "응답을 기다리는 시간이 길어졌어요. 생성 요청은 서버에서 처리 중일 수 있어요.";
  return "요청을 처리하지 못했어요. 연결 상태를 확인하고 다시 시도해 주세요.";
}
