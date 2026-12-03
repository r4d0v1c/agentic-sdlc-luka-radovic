import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "../api/apiClient";
import { PlateauForm } from "./PlateauForm";

describe("MISSION-FE-001.1", () => {
  it("MISSION-FE-001.1-S1: given an empty form when the player submits plateau 5 5 and two rovers then the API client is called with the session request", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({});
    render(<PlateauForm client={{ createSession }} onSessionCreated={vi.fn()} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // THEN
    expect(createSession).toHaveBeenCalledWith({
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 1, y: 2, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
    });
  });

  it("MISSION-FE-001.1-S2: given the API rejects overlapping rovers when the player submits two rovers at the same cell then the form shows the detail text and stays open", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi
      .fn()
      .mockRejectedValue(
        new ApiError(422, "OVERLAPPING_ROVERS", "Two or more rovers share the same initial cell"),
      );
    render(<PlateauForm client={{ createSession }} onSessionCreated={vi.fn()} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "2 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "2 2 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Two or more rovers share the same initial cell",
    );
    expect(screen.getByLabelText("Plateau")).toHaveValue("5 5");
    expect(screen.getByRole("button", { name: "Create session" })).toBeInTheDocument();
  });

  it("MISSION-FE-001.1-S3: given the API rejects an out of bounds rover when the player submits Rover 0 at 5 5 N on plateau 3 3 then the form shows the detail text and stays open", async () => {
    // GIVEN
    const user = userEvent.setup();
    const detail = "Rover 0 position (5, 5) is outside the plateau (3, 3)";
    const createSession = vi
      .fn()
      .mockRejectedValue(new ApiError(422, "ROVER_OUT_OF_BOUNDS", detail));
    render(<PlateauForm client={{ createSession }} onSessionCreated={vi.fn()} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "3 3");
    await user.type(screen.getByLabelText("Rover 0"), "5 5 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent(detail);
    expect(screen.getByLabelText("Plateau")).toHaveValue("3 3");
    expect(screen.getByLabelText("Rover 0")).toHaveValue("5 5 N");
    expect(screen.getByRole("button", { name: "Create session" })).toBeInTheDocument();
  });

  it("MISSION-FE-001.1 supporting test: given an unused empty rover field when the player submits then the API client is called without that rover", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({});
    render(<PlateauForm client={{ createSession }} onSessionCreated={vi.fn()} />);

    // WHEN: Rover 1 is added but left empty
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // THEN
    expect(createSession).toHaveBeenCalledWith({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" }],
    });
  });

  it("MISSION-FE-001.1-S4: given an active session when the Plateau Form is rendered then its inputs and buttons are disabled and it hints to reset first", () => {
    // GIVEN
    const createSession = vi.fn();
    render(<PlateauForm client={{ createSession }} onSessionCreated={vi.fn()} locked />);

    // WHEN: the player looks at the form

    // THEN
    expect(screen.getByLabelText("Plateau")).toBeDisabled();
    expect(screen.getByLabelText("Rover 0")).toBeDisabled();
    expect(screen.getByRole("button", { name: "Add rover" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Create session" })).toBeDisabled();
    expect(screen.getByText("Reset the session to start a new mission")).toBeInTheDocument();
  });
});
