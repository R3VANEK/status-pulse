import axios, { type AxiosRequestConfig, type AxiosResponse } from "axios";

export type AuthUser = {
  id: string;
  username: string;
  firstName: string;
  surname: string;
  email: string;
  phoneNumber: string | null;
};

export type RegistrationData = {
  username?: string;
  firstName?: string;
  surname?: string;
  email: string;
  phoneNumber?: string;
  password: string;
};

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "http://localhost:8009/api",
  withCredentials: true,
});

export class AuthError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "AuthError";
    this.status = status;
  }
}

function toAuthError(error: unknown): AuthError {
  if (!axios.isAxiosError(error)) {
    return new AuthError("Something went wrong.", 0);
  }

  const details = error.response?.data?.details;
  return new AuthError(
    typeof details === "string" ? details : "Request failed.",
    error.response?.status ?? 0,
  );
}

async function request<T = unknown>(
  config: AxiosRequestConfig,
): Promise<AxiosResponse<T>> {
  try {
    return await api.request<T>(config);
  } catch (error) {
    throw toAuthError(error);
  }
}

export async function login(identifier: string, password: string) {
  await request({
    method: "POST",
    url: "/auth/login",
    data: { identifier, password },
  });
}

export async function register(data: RegistrationData) {
  await request({ method: "POST", url: "/auth/registration", data });
}

let refreshInProgress: Promise<void> | null = null;

function refreshSession() {
  if (!refreshInProgress) {
    refreshInProgress = request({ method: "POST", url: "/auth/refresh" })
      .then(() => undefined)
      .finally(() => {
        refreshInProgress = null;
      });
  }
  return refreshInProgress;
}

export async function authenticatedRequest<T = unknown>(
  config: AxiosRequestConfig,
): Promise<AxiosResponse<T>> {
  try {
    return await request<T>(config);
  } catch (error) {
    if (!(error instanceof AuthError) || error.status !== 401) throw error;
  }

  try {
    await refreshSession();
  } catch {
    try {
      await request({ method: "POST", url: "/auth/logout" });
    } catch {
      // The session has expired; cookie cleanup is best effort.
    }
    throw new AuthError("Your session has expired.", 401);
  }

  return request<T>(config);
}

export async function getCurrentUser(): Promise<AuthUser> {
  const response = await authenticatedRequest<AuthUser>({ url: "/auth/me" });
  return response.data;
}

export async function logout() {
  await request({ method: "POST", url: "/auth/logout" });
}
