export class ApiError extends Error {
  constructor(public readonly status: number) {
    super(`API 요청 실패: ${status}`);
    this.name = "ApiError";
  }
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL.replace(/\/$/, "")}/api${path}`, { credentials: "include", ...init });
  if (!res.ok) {
    throw new ApiError(res.status);
  }
  return res.json();
}
