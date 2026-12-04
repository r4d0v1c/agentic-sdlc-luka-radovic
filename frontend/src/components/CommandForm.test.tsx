import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ApiError } from "../api/apiClient";
import { CommandForm } from "./CommandForm";

describe("COMMAND-FE-001.1", () => {
  it("COMMAND-FE-001.1-S1: given an active session with two rovers when the player submits Rover 0 with LMLMLMLMM then the API client is called with rover_index 0 and commands string", async () => {
    // GIVEN
    const user = userEvent.setup();
    const submitCommands = vi.fn().mockResolvedValue({ operations: [] });
    render(
      <CommandForm
        roverCount={2}
        client={{ submitCommands }}
        onCommandsSubmitted={vi.fn()}
      />,
    );

    // WHEN
    await user.selectOptions(screen.getByLabelText("Rover"), "0");
    await user.type(screen.getByLabelText("Commands"), "LMLMLMLMM");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    expect(submitCommands).toHaveBeenCalledWith({
      rover_index: 0,
      commands: "LMLMLMLMM",
    });
  });

  it("COMMAND-FE-001.1-S2: given no active session when the player submits a command string and the API returns 404 SESSION_NOT_FOUND then the form shows the detail text", async () => {
    // GIVEN
    const user = userEvent.setup();
    const submitCommands = vi
      .fn()
      .mockRejectedValue(
        new ApiError(404, "SESSION_NOT_FOUND", "No active session"),
      );
    render(
      <CommandForm
        roverCount={1}
        client={{ submitCommands }}
        onCommandsSubmitted={vi.fn()}
      />,
    );

    // WHEN
    await user.type(screen.getByLabelText("Commands"), "M");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent("No active session");
    expect(screen.getByRole("button", { name: "Send commands" })).toBeInTheDocument();
  });
});
