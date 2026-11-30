import { describe, expect, it, vi } from "vitest";

import { createHttpClient } from "./apiClient";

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
});
