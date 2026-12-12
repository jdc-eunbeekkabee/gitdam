"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { signIn, signUp, type User } from "@/entities/user";

type AuthState =
  | { status: "idle" | "pending" }
  | { status: "success"; user: User }
  | { status: "error"; error: Error };

type AuthResult = { user: User; error?: never } | { error: Error; user?: never };

function useAuthMutation<T>(operation: (input: T, signal?: AbortSignal) => Promise<User>) {
  const [state, setState] = useState<AuthState>({ status: "idle" });
  const mounted = useRef(false);
  const active = useRef<AbortController | null>(null);
  useEffect(() => {
    mounted.current = true;
    return () => { mounted.current = false; active.current?.abort(); };
  }, []);

  const execute = useCallback(async (input: T): Promise<AuthResult | null> => {
    if (active.current) return null;
    const controller = new AbortController();
    active.current = controller;
    setState({ status: "pending" });
    const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), 15_000);
    try {
      const user = await operation(input, controller.signal);
      if (!mounted.current || controller.signal.aborted) return null;
      setState({ status: "success", user });
      return { user };
    } catch (cause) {
      if (!mounted.current || (controller.signal.aborted && controller.signal.reason?.name !== "TimeoutError")) return null;
      const error = cause instanceof Error ? cause : new Error("Authentication request failed");
      setState({ status: "error", error });
      return { error };
    } finally {
      clearTimeout(timeout);
      if (active.current === controller) active.current = null;
    }
  }, [operation]);

  return { execute, state, isPending: state.status === "pending" };
}

export function useSignIn() { return useAuthMutation(signIn); }
export function useSignUp() { return useAuthMutation(signUp); }
