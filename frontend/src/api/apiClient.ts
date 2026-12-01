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

interface ValidationIssue {
  loc: (string | number)[];
  msg: string;
}

function describeDetail(detail: string | ValidationIssue[]): string {
  if (typeof detail === "string") {
    return detail;
  }
  return detail.map((issue) => `${issue.loc.slice(1).join(".")}: ${issue.msg}`).join("; ");
}

export function createHttpClient(fetchFn: typeof fetch, baseUrl = ""): SessionApi {
  return {
    async createSession(request) {
      const response = await fetchFn(`${baseUrl}/api/v1/session`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      });
      const body = await response.json().catch(() => null);
      if (!response.ok) {
        const detail = body?.detail ?? `Request failed with status ${response.status}`;
        throw new ApiError(response.status, body?.error, describeDetail(detail));
      }
      return body;
    },
  };
}
