import type {
  CommandsRequest,
  CommandsResponse,
  HistoryResponse,
  Session,
  SessionRequest,
} from "../types";

export interface SessionApi {
  createSession(request: SessionRequest): Promise<Session>;
}

export interface CommandsApi {
  submitCommands(request: CommandsRequest): Promise<CommandsResponse>;
}

export interface HistoryApi {
  fetchHistory(): Promise<HistoryResponse>;
}

export interface ResetApi {
  resetSession(): Promise<void>;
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

async function call<T>(fetchFn: typeof fetch, url: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await (init ? fetchFn(url, init) : fetchFn(url));
  } catch {
    // A network failure has no response to read (Chapter 8.3)
    throw new Error("Cannot reach server");
  }
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail ?? body?.error ?? `Request failed with status ${response.status}`;
    throw new ApiError(response.status, body?.error, describeDetail(detail));
  }
  return body;
}

export function createHttpClient(
  fetchFn: typeof fetch,
  baseUrl = "",
): SessionApi & CommandsApi & HistoryApi & ResetApi {
  const post = <T>(path: string, payload: unknown) =>
    call<T>(fetchFn, `${baseUrl}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

  return {
    createSession: (request) => post("/api/v1/session", request),
    submitCommands: (request) => post("/api/v1/session/commands", request),
    fetchHistory: () => call(fetchFn, `${baseUrl}/api/v1/session/history`),
    resetSession: () => call(fetchFn, `${baseUrl}/api/v1/session`, { method: "DELETE" }),
  };
}
