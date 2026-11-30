import type { Session, SessionRequest } from "../types";

export interface SessionApi {
  createSession(request: SessionRequest): Promise<Session>;
}

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly code: string,
    detail: string,
  ) {
    super(detail);
    this.name = "ApiError";
  }
}

export function createHttpClient(fetchFn: typeof fetch, baseUrl = ""): SessionApi {
  return {
    async createSession(request) {
      const response = await fetchFn(`${baseUrl}/api/v1/session`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      });
      const body = await response.json();
      if (!response.ok) {
        throw new ApiError(response.status, body.error, body.detail);
      }
      return body;
    },
  };
}
