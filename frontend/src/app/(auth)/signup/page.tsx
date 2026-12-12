import type { Metadata } from "next";
import { SignupForm } from "@/feature/auth";

export const metadata: Metadata = { title: "회원가입 | gitdam" };

export default function SignupPage() {
  return <SignupForm />;
}
