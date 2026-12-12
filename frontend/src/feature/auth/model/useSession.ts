"use client";

import { useEffect, useRef, useState } from "react";
import { getCurrentUser, signOut, type User } from "@/entities/user";
import { getAuthErrorMessage } from "./error-message";

type SessionState = { kind: "loading" | "anonymous" } | { kind: "authenticated"; user: User } | { kind: "error" };

export function useSession() {
  const [state, setState] = useState<SessionState>({ kind: "loading" });
  const [version, setVersion] = useState(0);
  const [isLoggingOut, setLoggingOut] = useState(false);
  const [error, setError] = useState("");
  const checking = useRef<AbortController | null>(null);
  const logoutRequest = useRef<AbortController | null>(null);
  const mounted = useRef(false);

  useEffect(() => {
    mounted.current = true;
    const onFocus = () => { if (!logoutRequest.current) setVersion((value) => value + 1); };
    window.addEventListener("focus", onFocus);
    return () => { mounted.current = false; logoutRequest.current?.abort(); window.removeEventListener("focus", onFocus); };
  }, []);

  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    checking.current = controller;
    const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), 10_000);
    void getCurrentUser(controller.signal).then((user) => {
      if (active && !controller.signal.aborted) setState(user ? { kind: "authenticated", user } : { kind: "anonymous" });
    }).catch(() => {
      if (active && mounted.current && (!controller.signal.aborted || controller.signal.reason?.name === "TimeoutError")) setState({ kind: "error" });
    }).finally(() => clearTimeout(timeout));
    return () => { active = false; controller.abort(); clearTimeout(timeout); };
  }, [version]);

  async function logout() {
    if (logoutRequest.current) return;
    checking.current?.abort();
    const controller = new AbortController();
    logoutRequest.current = controller;
    setLoggingOut(true);
    setError("");
    const timeout = setTimeout(() => controller.abort(new DOMException("Request timed out", "TimeoutError")), 10_000);
    try {
      await signOut(controller.signal);
      if (mounted.current) setState({ kind: "anonymous" });
    } catch (cause) {
      if (mounted.current) setError(getAuthErrorMessage(cause instanceof Error ? cause : new Error("Logout failed")));
    } finally {
      clearTimeout(timeout);
      logoutRequest.current = null;
      if (mounted.current) { setLoggingOut(false); setVersion((value) => value + 1); }
    }
  }

  return { state, logout, isLoggingOut, error, refresh: () => setVersion((value) => value + 1) };
}
