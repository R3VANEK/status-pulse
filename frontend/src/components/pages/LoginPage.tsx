import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { login } from "../../api/auth";
import { Button } from "../atoms/Button";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { AuthPanelLayout } from "../organisms/AuthPanelLayout";

export function LoginPage() {
  const navigate = useNavigate();
  const [errorMessage, setErrorMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage("");
    const formData = new FormData(event.currentTarget);
    setIsSubmitting(true);

    try {
      await login(
        String(formData.get("identifier") ?? "").trim(),
        String(formData.get("password") ?? ""),
      );
      await navigate({ to: "/projects" });
    } catch (error) {
      setErrorMessage(
        error instanceof Error ? error.message : "Something went wrong.",
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AuthPanelLayout>
      <section className="mt-8 md:mt-12">
        <h1 className="text-fg text-[28px] leading-tight font-bold">
          Welcome back
        </h1>
        <p className="text-fg-muted mt-1.5 text-sm">Sign in to continue.</p>

        <form onSubmit={handleSubmit} className="mt-6">
          <div className="flex flex-col gap-3">
            <FormField label="Username / Email" htmlFor="login-email" required>
              <TextInput
                id="login-email"
                name="identifier"
                autoComplete="username"
                required
                placeholder="Enter your username or email"
              />
            </FormField>
            <FormField label="Password" htmlFor="login-password" required>
              <TextInput
                id="login-password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                placeholder="Enter your password"
              />
            </FormField>
          </div>

          {errorMessage && (
            <p className="text-danger mt-3 text-sm" role="alert">
              {errorMessage}
            </p>
          )}

          <Button type="submit" className="mt-5 w-full" disabled={isSubmitting}>
            {isSubmitting ? "Signing in…" : "Sign in"}
          </Button>
        </form>

        <p className="text-fg-muted mt-4 text-xs">
          Don&apos;t have an account?{" "}
          <Link to="/registration" className="hover:text-primary">
            Register
          </Link>
        </p>
      </section>
    </AuthPanelLayout>
  );
}
