import { describe, expect, it, vi } from "vitest";

import { ApiError, createHttpClient } from "./apiClient";

describe("MISSION-FE-001.1 API Client (Chapter 5.2, 8.3)", () => {
  it("MISSION-FE-001.1-API: given a 200 response when createSession is called then it POSTs the request as JSON to /api/v1/session and returns the confirmed session", async () => {
    // GIVEN
    const confirmed = {
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" }],
      history: [],
    };
    const fetchFn = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => confirmed,
    });
    const client = createHttpClient(fetchFn);
    const request = {
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" as const }],
    };

    // WHEN
    const session = await client.createSession(request);

    // THEN
    expect(fetchFn).toHaveBeenCalledWith("/api/v1/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
    expect(session).toEqual(confirmed);
  });

  it("MISSION-FE-001.1-API: given a 422 response with error and detail when createSession is called then it rejects with an ApiError carrying status, code and detail", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => ({
        error: "OVERLAPPING_ROVERS",
        detail: "Two or more rovers share the same initial cell",
      }),
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    const result = client.createSession({
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 2, y: 2, heading: "N" },
        { x: 2, y: 2, heading: "E" },
      ],
    });

    // THEN
    await expect(result).rejects.toMatchObject({
      name: "ApiError",
      status: 422,
      code: "OVERLAPPING_ROVERS",
      message: "Two or more rovers share the same initial cell",
    });
    await expect(result).rejects.toBeInstanceOf(ApiError);
  });

  it("MISSION-FE-001.1-API: given a base URL when createSession is called then the request goes to the base URL followed by /api/v1/session", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ plateau: { width: 3, height: 3 }, rovers: [], history: [] }),
    });
    const client = createHttpClient(fetchFn, "http://localhost:8080");

    // WHEN
    await client.createSession({ plateau: { width: 3, height: 3 }, rovers: [] });

    // THEN
    expect(fetchFn.mock.calls[0][0]).toBe("http://localhost:8080/api/v1/session");
  });

  it("MISSION-FE-001.1-API: given a 422 schema validation body when createSession is called then the ApiError message names the offending field", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      json: async () => ({
        detail: [
          { type: "missing", loc: ["body", "rovers", 1, "heading"], msg: "Field required" },
        ],
      }),
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    const result = client.createSession({ plateau: { width: 5, height: 5 }, rovers: [] });

    // THEN
    await expect(result).rejects.toMatchObject({
      name: "ApiError",
      status: 422,
      message: "rovers.1.heading: Field required",
    });
  });

  it("MISSION-FE-001.1-API: given a non-JSON error response when createSession is called then the ApiError message states the HTTP status", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: false,
      status: 500,
      json: async () => {
        throw new SyntaxError("Unexpected token 'I'");
      },
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    const result = client.createSession({ plateau: { width: 5, height: 5 }, rovers: [] });

    // THEN
    await expect(result).rejects.toMatchObject({
      name: "ApiError",
      status: 500,
      message: "Request failed with status 500",
    });
  });
});

describe("MISSION-FE-003.2 API Client (Chapter 6.5)", () => {
  it("MISSION-FE-003.2-S1: given a 200 response when fetchHistory is called then it GETs /api/v1/session/history and returns the replay data", async () => {
    // GIVEN
    const replayData = { initial_rovers: [{ x: 1, y: 2, heading: "N" }], history: [] };
    const fetchFn = vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => replayData });
    const client = createHttpClient(fetchFn, "http://localhost:8080");

    // WHEN
    const result = await client.fetchHistory();

    // THEN
    expect(fetchFn).toHaveBeenCalledWith("http://localhost:8080/api/v1/session/history");
    expect(result).toEqual(replayData);
  });

  it("MISSION-FE-003.2-S2: given a 404 with only an error code when fetchHistory is called then the ApiError message names SESSION_NOT_FOUND", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: false,
      status: 404,
      json: async () => ({ error: "SESSION_NOT_FOUND" }),
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    const result = client.fetchHistory();

    // THEN
    await expect(result).rejects.toMatchObject({
      status: 404,
      code: "SESSION_NOT_FOUND",
      message: "SESSION_NOT_FOUND",
    });
  });
});

describe("MISSION-FE-004.1 API Client (Chapter 5.1)", () => {
  it("MISSION-FE-004.1-S1: given a 204 response when resetSession is called then it sends DELETE to /api/v1/session", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: true,
      status: 204,
      json: async () => {
        throw new SyntaxError("Unexpected end of JSON input");
      },
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    await client.resetSession();

    // THEN
    expect(fetchFn).toHaveBeenCalledWith("/api/v1/session", { method: "DELETE" });
  });
});

describe("MISSION-FE-005.1", () => {
  it("MISSION-FE-005.1-S1: given the server cannot be reached when createSession is called then it rejects with Cannot reach server and hides the network error", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockRejectedValue(new TypeError("Failed to fetch"));
    const client = createHttpClient(fetchFn);

    // WHEN
    const result = client.createSession({ plateau: { width: 5, height: 5 }, rovers: [] });

    // THEN
    await expect(result).rejects.toThrow("Cannot reach server");
    await expect(result).rejects.not.toThrow("Failed to fetch");
  });

  it("MISSION-FE-005.1-S2: given a 503 SERVICE_UNAVAILABLE response when submitCommands is called then it rejects with status 503, the code and the detail", async () => {
    // GIVEN
    const fetchFn = vi.fn().mockResolvedValue({
      ok: false,
      status: 503,
      json: async () => ({
        error: "SERVICE_UNAVAILABLE",
        detail: "Command Service is unavailable",
      }),
    });
    const client = createHttpClient(fetchFn);

    // WHEN
    const error = await client
      .submitCommands({ rover_index: 0, commands: "M" })
      .catch((e: unknown) => e);

    // THEN
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 503,
      code: "SERVICE_UNAVAILABLE",
      message: "Command Service is unavailable",
    });
  });
});
