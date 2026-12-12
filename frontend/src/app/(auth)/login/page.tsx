import type { Metadata } from "next";
import { LoginForm } from "@/feature/auth";

export const metadata: Metadata = { title: "로그인 | gitdam" };

export default function LoginPage() {
  return <LoginForm />;
}
