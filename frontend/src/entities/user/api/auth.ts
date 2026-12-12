import { request, ApiError } from "@/shared/api";
import type { SignInInput, SignUpInput, User } from "../model/types";

function validateUser(user: User): User {
  if (!user || typeof user.userId !== "string" || !user.userId || typeof user.email !== "string" || typeof user.nickname !== "string") {
    throw new Error("Invalid user response");
  }
  return user;
}

export async function signIn(input: SignInInput, signal?: AbortSignal): Promise<User> {
  return validateUser(await request<User>("/signin", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: input.email.trim(), password: input.password }),
    signal,
  }));
}

export async function signUp(input: SignUpInput, signal?: AbortSignal): Promise<User> {
  return validateUser(await request<User>("/signup", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: input.email.trim(), password: input.password, nickname: input.nickname.trim() }),
    signal,
  }));
}

export async function getCurrentUser(signal?: AbortSignal): Promise<User | null> {
  try {
    return validateUser(await request<User>("/me", { signal, cache: "no-store" }));
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return null;
    throw error;
  }
}

export function signOut(signal?: AbortSignal): Promise<void> {
  return request<void>("/signout", { signal, cache: "no-store" });
}
