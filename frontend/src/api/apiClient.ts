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
