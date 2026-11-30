import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { PlateauForm } from "./PlateauForm";

describe("MISSION-FE-001.1", () => {
  it("MISSION-FE-001.1-S1: given an empty form when the player submits plateau 5 5 and two rovers then the API client is called with the session request", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({});
    render(<PlateauForm client={{ createSession }} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Submit" }));

    // THEN
    expect(createSession).toHaveBeenCalledWith({
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 1, y: 2, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
    });
  });
});
