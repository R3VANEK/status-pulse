import { useState, type FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { Button } from "../atoms/Button";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { AuthPanelLayout } from "../organisms/AuthPanelLayout";

export type LoginFormValues = {
  identifier: string;
  password: string;
};

type LoginPageProps = {
  onSubmit?: (values: LoginFormValues) => void | Promise<void>;
};

export function LoginPage({ onSubmit }: LoginPageProps) {
  const [errorMessage, setErrorMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage("");
    const formData = new FormData(event.currentTarget);
    setIsSubmitting(true);
    try {
      await onSubmit?.({
        identifier: String(formData.get("identifier") ?? "").trim(),
        password: String(formData.get("password") ?? ""),
      });
    } catch (error) {
      setErrorMessage(
        error instanceof Error ? error.message : "Nie udało się zalogować.",
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AuthPanelLayout>
      <section className="mt-8 md:mt-12">
        <h1 className="text-fg text-[28px] leading-tight font-bold">
          Witaj ponownie
        </h1>
        <p className="text-fg-muted mt-1.5 text-sm">
          Zaloguj się, aby kontynuować pracę.
        </p>

        <form onSubmit={handleSubmit} className="mt-6">
          <div className="flex flex-col gap-3">
            <FormField label="Username / E-mail" htmlFor="login-email" required>
              <TextInput
                id="login-email"
                name="identifier"
                autoComplete="username"
                required
                placeholder="Wpisz nazwę użytkownika lub e-mail"
              />
            </FormField>
            <FormField label="Hasło" htmlFor="login-password" required>
              <TextInput
                id="login-password"
                name="password"
                type="password"
                autoComplete="current-password"
                required
                placeholder="Wpisz hasło"
              />
            </FormField>
          </div>

          {errorMessage && (
            <p className="text-danger mt-3 text-sm" role="alert">
              {errorMessage}
            </p>
          )}

          <Button type="submit" className="mt-5 w-full" disabled={isSubmitting}>
            {isSubmitting ? "Logowanie…" : "Zaloguj się"}
          </Button>
        </form>

        <p className="text-fg-muted mt-4 text-xs">
          Nie masz konta?{" "}
          <Link to="/registration" className="hover:text-primary">
            Zarejestruj się
          </Link>
        </p>
      </section>
    </AuthPanelLayout>
  );
}
