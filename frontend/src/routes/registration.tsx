import { createFileRoute } from "@tanstack/react-router";
import { redirectIfLoggedIn } from "../auth/loginRequired";
import { RegistrationPage } from "../components/pages/RegistrationPage";

export const Route = createFileRoute("/registration")({
  beforeLoad: redirectIfLoggedIn,
  component: RegistrationPage,
});
