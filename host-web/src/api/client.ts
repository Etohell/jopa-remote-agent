import { API_BASE_URL } from "../lib/constants";

export class ApiError extends Error {
  status: number;
  details: unknown;

  constructor(message: string, status: number, details?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.details = details;
  }
}

interface RequestOptions extends Omit<RequestInit, "body"> {
  token: string;
  body?: unknown;
}

export async function apiRequest<T>(path: string, options: RequestOptions): Promise<T> {
  const { token, body, headers, ...rest } = options;
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        Authorization: `Bearer ${token}`,
        ...headers,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch (error) {
    throw new ApiError("Could not reach the backend. Check that the API is running and reachable.", 0, error);
  }

  if (response.status === 204) {
    return null as T;
  }

  const text = await response.text();
  const parsed = text ? safeJsonParse(text) : null;

  if (!response.ok) {
    let message =
      (parsed && typeof parsed === "object" && "detail" in parsed && String(parsed.detail)) ||
      response.statusText ||
      "Request failed";

    if (response.status === 401 || response.status === 403) {
      message = "Host token is invalid or unauthorized for this backend.";
    }
    throw new ApiError(message, response.status, parsed);
  }

  return parsed as T;
}

function safeJsonParse(value: string) {
  try {
    return JSON.parse(value);
  } catch {
    return value;
  }
}
