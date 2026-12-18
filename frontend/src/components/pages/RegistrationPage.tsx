import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { register } from "../../api/auth";
import { Button } from "../atoms/Button";
import { TextInput } from "../atoms/TextInput";
import { FormField } from "../molecules/FormField";
import { AuthPanelLayout } from "../organisms/AuthPanelLayout";

export function RegistrationPage() {
  const navigate = useNavigate();
  const [errorMessage, setErrorMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage("");
    const formData = new FormData(event.currentTarget);
    setIsSubmitting(true);

    try {
      await register({
        username: String(formData.get("username") ?? "").trim(),
        firstName: String(formData.get("firstName") ?? "").trim(),
        surname: String(formData.get("surname") ?? "").trim(),
        email: String(formData.get("email") ?? "").trim(),
        phoneNumber: String(formData.get("phoneNumber") ?? "").trim(),
        password: String(formData.get("password") ?? ""),
      });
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
          Create an account
        </h1>
        <p className="text-fg-muted mt-1.5 text-sm">
          Join your project workspace.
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
                placeholder="Choose a username"
              />
            </FormField>
            <FormField
              label="First name"
              htmlFor="registration-first-name"
              required
            >
              <TextInput
                id="registration-first-name"
                name="firstName"
                autoComplete="given-name"
                required
                placeholder="Enter your first name"
              />
            </FormField>
            <FormField
              label="Last name"
              htmlFor="registration-surname"
              required
            >
              <TextInput
                id="registration-surname"
                name="surname"
                autoComplete="family-name"
                required
                placeholder="Enter your last name"
              />
            </FormField>
            <FormField label="Email" htmlFor="registration-email" required>
              <TextInput
                id="registration-email"
                name="email"
                type="email"
                autoComplete="email"
                required
                placeholder="you@email.com"
              />
            </FormField>
            <FormField label="Phone (optional)" htmlFor="registration-phone">
              <TextInput
                id="registration-phone"
                name="phoneNumber"
                type="tel"
                autoComplete="tel"
                placeholder="Enter your phone number"
              />
            </FormField>
            <FormField
              label="Password"
              htmlFor="registration-password"
              required
            >
              <TextInput
                id="registration-password"
                name="password"
                type="password"
                autoComplete="new-password"
                required
                placeholder="Create a password"
              />
            </FormField>
          </div>

          {errorMessage && (
            <p className="text-danger mt-3 text-sm" role="alert">
              {errorMessage}
            </p>
          )}

          <Button type="submit" className="mt-5 w-full" disabled={isSubmitting}>
            {isSubmitting ? "Creating account…" : "Create account"}
          </Button>
        </form>

        <p className="text-fg-muted mt-4 text-xs">
          Already have an account?{" "}
          <Link to="/login" className="hover:text-primary">
            Sign in
          </Link>
        </p>
      </section>
    </AuthPanelLayout>
  );
}
