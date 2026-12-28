import { redirect } from "@tanstack/react-router";
import { AuthError, getCurrentUser } from "../api/auth";

export async function loginRequired() {
  try {
    return await getCurrentUser();
  } catch (error) {
    if (error instanceof AuthError && error.status === 401) {
      throw redirect({ href: "/login" });
    }
    throw error;
  }
}

export async function redirectIfLoggedIn() {
  try {
    await getCurrentUser();
  } catch (error) {
    if (error instanceof AuthError && error.status === 401) return;
    throw error;
  }

  throw redirect({ href: "/projects" });
}
