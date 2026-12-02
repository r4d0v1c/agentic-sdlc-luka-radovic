import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { App } from "./App";

describe("MISSION-FE-001.1", () => {
  it("MISSION-FE-001.1-S1: given the API confirms the session when the player submits the form then the grid view shows both rovers", async () => {
    // GIVEN
    const user = userEvent.setup();
    const confirmed = {
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 1, y: 2, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
      history: [],
    };
    const createSession = vi.fn().mockResolvedValue(confirmed);
    render(<App client={{ createSession, submitCommands: vi.fn() }} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Submit" }));

    // THEN
    expect(await screen.findAllByRole("img")).toHaveLength(2);
    expect(
      within(screen.getByRole("gridcell", { name: "Cell (1,2)" })).getByRole("img", {
        name: "Rover 0 facing N",
      }),
    ).toBeInTheDocument();
    expect(
      within(screen.getByRole("gridcell", { name: "Cell (3,3)" })).getByRole("img", {
        name: "Rover 1 facing E",
      }),
    ).toBeInTheDocument();
  });
});

describe("COMMAND-FE-001.1", () => {
  it("COMMAND-FE-001.1-S1: given an active session with two rovers when CommandForm is rendered through App then it shows the rover selector and commands input", async () => {
    // GIVEN
    const user = userEvent.setup();
    const confirmed = {
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 1, y: 2, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
      history: [],
    };
    const submitCommands = vi.fn().mockResolvedValue({ operations: [] });
    const createSession = vi.fn().mockResolvedValue(confirmed);
    render(<App client={{ createSession, submitCommands }} />);

    // create a session so CommandForm appears
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Submit" }));

    // WHEN
    // CommandForm is now visible; submit a command
    await user.selectOptions(await screen.findByLabelText("Rover"), "0");
    await user.type(screen.getByLabelText("Commands"), "LMLMLMLMM");
    await user.click(screen.getAllByRole("button", { name: "Submit" })[1]);

    // THEN
    expect(submitCommands).toHaveBeenCalledWith({
      rover_index: 0,
      commands: "LMLMLMLMM",
    });
  });
});
