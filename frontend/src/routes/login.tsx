import { createFileRoute } from "@tanstack/react-router";
import { redirectIfLoggedIn } from "../auth/loginRequired";
import { LoginPage } from "../components/pages/LoginPage";

export const Route = createFileRoute("/login")({
  beforeLoad: redirectIfLoggedIn,
  component: LoginPage,
});
