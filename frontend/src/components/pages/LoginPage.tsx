import type { FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { Button } from "../atoms/Button";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { AuthPanelLayout } from "../organisms/AuthPanelLayout";

export function LoginPage() {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    console.log("Login form submitted");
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

          <Button type="submit" className="mt-5 w-full">
            Sign in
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
