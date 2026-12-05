const API_BASE_URL: string =
  import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";

export type FieldErrors = Record<string, string[]>;

export class ApiError extends Error {
  readonly status: number;
  readonly fieldErrors?: FieldErrors;

  constructor(message: string, status: number, fieldErrors?: FieldErrors) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

function getAccessToken(): string | null {
  try {
    return localStorage.getItem("access_token");
  } catch {
    return null;
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function parseFieldErrors(value: Record<string, unknown>): FieldErrors | null {
  const fieldErrors: FieldErrors = {};

  for (const [field, messages] of Object.entries(value)) {
    if (Array.isArray(messages)) {
      const normalized = messages
        .map((item) => String(item))
        .filter((item) => item.trim().length > 0);
      if (normalized.length > 0) {
        fieldErrors[field] = normalized;
      }
    } else if (typeof messages === "string" && messages.trim().length > 0) {
      fieldErrors[field] = [messages];
    }
  }

  return Object.keys(fieldErrors).length > 0 ? fieldErrors : null;
}

function parseErrorPayload(
  data: unknown,
  fallback: string,
): { message: string; fieldErrors?: FieldErrors } {
  if (!isRecord(data)) {
    return { message: fallback };
  }

  if (typeof data.details === "string" && data.details.trim().length > 0) {
    return { message: data.details };
  }

  if (isRecord(data.details)) {
    const fieldErrors = parseFieldErrors(data.details);
    if (fieldErrors) {
      const nonField = fieldErrors.non_field_errors?.join(" ");
      return {
        message: nonField || "Please correct the highlighted fields.",
        fieldErrors,
      };
    }
  }

  if (typeof data.detail === "string" && data.detail.trim().length > 0) {
    return { message: data.detail };
  }

  return { message: fallback };
}

export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);

  if (
    init.body !== undefined &&
    !(init.body instanceof FormData) &&
    !headers.has("Content-Type")
  ) {
    headers.set("Content-Type", "application/json");
  }

  const token = getAccessToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      // Response body is not valid JSON; fall back to status text.
    }

    const fallback = `Request failed (${response.status} ${response.statusText})`;
    const { message, fieldErrors } = parseErrorPayload(payload, fallback);
    throw new ApiError(message, response.status, fieldErrors);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
