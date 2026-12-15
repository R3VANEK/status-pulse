import { useState, type FormEvent } from "react";
import { Link } from "@tanstack/react-router";
import { Button } from "../atoms/Button";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { AuthPanelLayout } from "../organisms/AuthPanelLayout";

export type RegistrationFormValues = {
  username: string;
  firstName: string;
  surname: string;
  email: string;
  phoneNumber: string;
  password: string;
};

type RegistrationPageProps = {
  onSubmit?: (values: RegistrationFormValues) => void | Promise<void>;
};

export function RegistrationPage({ onSubmit }: RegistrationPageProps) {
  const [errorMessage, setErrorMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage("");
    const formData = new FormData(event.currentTarget);
    setIsSubmitting(true);
    try {
      await onSubmit?.({
        username: String(formData.get("username") ?? "").trim(),
        firstName: String(formData.get("firstName") ?? "").trim(),
        surname: String(formData.get("surname") ?? "").trim(),
        email: String(formData.get("email") ?? "").trim(),
        phoneNumber: String(formData.get("phoneNumber") ?? "").trim(),
        password: String(formData.get("password") ?? ""),
      });
    } catch (error) {
      setErrorMessage(
        error instanceof Error
          ? error.message
          : "Nie udało się utworzyć konta.",
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <AuthPanelLayout>
      <section className="mt-8 md:mt-12">
        <h1 className="text-fg text-[28px] leading-tight font-bold">
          Utwórz konto
        </h1>
        <p className="text-fg-muted mt-1.5 text-sm">
          Dołącz do swojej przestrzeni projektowej.
        </p>

        <form onSubmit={handleSubmit} className="mt-6">
          <div className="flex flex-col gap-3">
            <FormField
              label="Username"
              htmlFor="registration-username"
              required
            >
              <TextInput
                id="registration-username"
                name="username"
                autoComplete="username"
                required
                placeholder="Wybierz nazwę użytkownika"
              />
            </FormField>
            <FormField label="Imię" htmlFor="registration-first-name" required>
              <TextInput
                id="registration-first-name"
                name="firstName"
                autoComplete="given-name"
                required
                placeholder="Wpisz imię"
              />
            </FormField>
            <FormField label="Nazwisko" htmlFor="registration-surname" required>
              <TextInput
                id="registration-surname"
                name="surname"
                autoComplete="family-name"
                required
                placeholder="Wpisz nazwisko"
              />
            </FormField>
            <FormField label="E-mail" htmlFor="registration-email" required>
              <TextInput
                id="registration-email"
                name="email"
                type="email"
                autoComplete="email"
                required
                placeholder="twoj@email.pl"
              />
            </FormField>
            <FormField
              label="Telefon (opcjonalny)"
              htmlFor="registration-phone"
            >
              <TextInput
                id="registration-phone"
                name="phoneNumber"
                type="tel"
                autoComplete="tel"
                placeholder="Wpisz numer telefonu"
              />
            </FormField>
            <FormField label="Hasło" htmlFor="registration-password" required>
              <TextInput
                id="registration-password"
                name="password"
                type="password"
                autoComplete="new-password"
                required
                placeholder="Utwórz hasło"
              />
            </FormField>
          </div>

          {errorMessage && (
            <p className="text-danger mt-3 text-sm" role="alert">
              {errorMessage}
            </p>
          )}

          <Button type="submit" className="mt-5 w-full" disabled={isSubmitting}>
            {isSubmitting ? "Tworzenie konta…" : "Utwórz konto"}
          </Button>
        </form>

        <p className="text-fg-muted mt-4 text-xs">
          Masz już konto?{" "}
          <Link to="/login" className="hover:text-primary">
            Zaloguj się
          </Link>
        </p>
      </section>
    </AuthPanelLayout>
  );
}
