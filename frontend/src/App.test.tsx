import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "./api/apiClient";
import { App } from "./App";

type Client = Parameters<typeof App>[0]["client"];

afterEach(() => localStorage.clear());

function makeClient(overrides: Partial<Client> = {}): Client {
  return {
    createSession: vi.fn(),
    submitCommands: vi.fn(),
    fetchHistory: vi.fn(),
    resetSession: vi.fn(),
    ...overrides,
  };
}

const TWO_ROVER_SESSION = {
  plateau: { width: 5, height: 5 },
  rovers: [
    { x: 1, y: 2, heading: "N" },
    { x: 3, y: 3, heading: "E" },
  ],
  history: [],
};

describe("SIMULATION-FE-001.1", () => {
  it("SIMULATION-FE-001.1-S1: given an active session when the player submits LMLMLMLMM for Rover 0 then the grid shows Rover 0 at 1 3 N and Rover 1 unchanged", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue(TWO_ROVER_SESSION);
    const submitCommands = vi.fn().mockResolvedValue({
      operations: ["TURN_LEFT", "MOVE_FORWARD"],
      rovers: [
        { x: 1, y: 3, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
      steps: [
        {
          rover_index: 0,
          operation: "TURN_LEFT",
          resulting_position: { x: 1, y: 2 },
          resulting_heading: "W",
          rejection: null,
        },
      ],
    });
    render(<App client={makeClient({ createSession, submitCommands })} />);

    // create the session
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN: submit LMLMLMLMM for Rover 0
    await user.selectOptions(await screen.findByLabelText("Rover"), "0");
    await user.type(screen.getByLabelText("Commands"), "LMLMLMLMM");
    await user.click(await screen.findByRole("button", { name: "Send commands" }));

    // THEN: Grid View renders Rover 0 at (1,3) facing N
    expect(
      await within(
        await screen.findByRole("gridcell", { name: "Cell (1,3)" }),
      ).findByRole("img", { name: "Rover 0 facing N" }),
    ).toBeInTheDocument();

    // Rover 1 icon remains at (3,3) facing E
    expect(
      within(screen.getByRole("gridcell", { name: "Cell (3,3)" })).getByRole("img", {
        name: "Rover 1 facing E",
      }),
    ).toBeInTheDocument();

    // No error message is displayed
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("SIMULATION-FE-001.1-S2: given an active session when the player submits L for Rover 0 then the grid shows Rover 0 at 2 2 W", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 2, y: 2, heading: "N" }],
      history: [],
    });
    const submitCommands = vi.fn().mockResolvedValue({
      operations: ["TURN_LEFT"],
      rovers: [{ x: 2, y: 2, heading: "W" }],
      steps: [
        {
          rover_index: 0,
          operation: "TURN_LEFT",
          resulting_position: { x: 2, y: 2 },
          resulting_heading: "W",
          rejection: null,
        },
      ],
    });
    render(<App client={makeClient({ createSession, submitCommands })} />);

    // create the session with Rover 0 at 2 2 N
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "2 2 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN: submit command L for Rover 0
    await user.selectOptions(await screen.findByLabelText("Rover"), "0");
    await user.type(screen.getByLabelText("Commands"), "L");
    await user.click(await screen.findByRole("button", { name: "Send commands" }));

    // THEN: Grid View renders Rover 0 at cell (2,2) facing W
    expect(
      await within(
        screen.getByRole("gridcell", { name: "Cell (2,2)" }),
      ).findByRole("img", { name: "Rover 0 facing W" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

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
    render(<App client={makeClient({ createSession })} />);

    // WHEN
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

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

  it("MISSION-FE-001.1-S5: given a created session locks the Plateau Form when the player resets it then the form is enabled again for a new mission", async () => {
    // GIVEN: a session with plateau 5 5 and Rover 0 at 1 2 N
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" }],
      history: [],
    });
    const resetSession = vi.fn().mockResolvedValue(null);
    render(<App client={makeClient({ createSession, resetSession })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));
    await screen.findByRole("grid");
    expect(screen.getByRole("button", { name: "Add rover" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Create session" })).toBeDisabled();

    // WHEN
    await user.click(screen.getByRole("button", { name: "Reset session" }));

    // THEN
    expect(screen.getByLabelText("Plateau")).toBeEnabled();
    expect(screen.getByLabelText("Rover 0")).toBeEnabled();
    expect(screen.getByRole("button", { name: "Add rover" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "Create session" })).toBeEnabled();
  });

  it("MISSION-FE-001.1-S6: given the browser remembers plateau 5 5 and the server still has the session when the page reloads then the grid is restored from the history and the form stays locked", async () => {
    // GIVEN: Rover 0 started at 1 2 N and moved once
    localStorage.setItem("mars-rover.plateau", JSON.stringify({ width: 5, height: 5 }));
    const fetchHistory = vi.fn().mockResolvedValue({
      initial_rovers: [{ x: 1, y: 2, heading: "N" }],
      history: [
        {
          rover_index: 0,
          operation: "MOVE_FORWARD",
          resulting_position: { x: 1, y: 3 },
          resulting_heading: "N",
          rejection: null,
        },
      ],
    });

    // WHEN: the page loads
    render(<App client={makeClient({ fetchHistory })} />);

    // THEN
    expect(
      within(await screen.findByRole("gridcell", { name: "Cell (1,3)" })).getByRole("img", {
        name: "Rover 0 facing N",
      }),
    ).toBeInTheDocument();
    expect(screen.getAllByRole("gridcell")).toHaveLength(36);
    expect(screen.getByLabelText("Plateau")).toBeDisabled();
    expect(screen.getByRole("button", { name: "Create session" })).toBeDisabled();
  });

  it("MISSION-FE-001.1-S7: given the browser remembers a plateau but the server answers 404 when the page reloads then no grid is shown, the form is enabled and the plateau is forgotten", async () => {
    // GIVEN
    localStorage.setItem("mars-rover.plateau", JSON.stringify({ width: 5, height: 5 }));
    const fetchHistory = vi
      .fn()
      .mockRejectedValue(new ApiError(404, "SESSION_NOT_FOUND", "No active session"));

    // WHEN: the page loads
    render(<App client={makeClient({ fetchHistory })} />);

    // THEN
    await vi.waitFor(() => expect(localStorage.getItem("mars-rover.plateau")).toBeNull());
    expect(fetchHistory).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("grid")).not.toBeInTheDocument();
    expect(screen.getByLabelText("Plateau")).toBeEnabled();
    expect(screen.getByRole("button", { name: "Create session" })).toBeEnabled();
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
    render(<App client={makeClient({ createSession, submitCommands })} />);

    // create a session so CommandForm appears
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN
    // CommandForm is now visible; submit a command
    await user.selectOptions(await screen.findByLabelText("Rover"), "0");
    await user.type(screen.getByLabelText("Commands"), "LMLMLMLMM");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    expect(submitCommands).toHaveBeenCalledWith({
      rover_index: 0,
      commands: "LMLMLMLMM",
    });
  });
});

const UNKNOWN_COMMAND_DETAIL = "Unrecognised character 'X' at position 2";

async function createOneRoverSession(user: ReturnType<typeof userEvent.setup>) {
  await user.type(screen.getByLabelText("Plateau"), "5 5");
  await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
  await user.click(screen.getByRole("button", { name: "Create session" }));
}

describe("COMMAND-FE-002.1", () => {
  it("COMMAND-FE-002.1-S1: given the API rejects LMX with UNKNOWN_COMMAND when the player submits it through App then the Command Form shows the detail and keeps the input", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" }],
      history: [],
    });
    const submitCommands = vi
      .fn()
      .mockRejectedValue(new ApiError(422, "UNKNOWN_COMMAND", UNKNOWN_COMMAND_DETAIL));
    render(<App client={makeClient({ createSession, submitCommands })} />);
    await createOneRoverSession(user);

    // WHEN
    await user.type(await screen.findByLabelText("Commands"), "LMX");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent(UNKNOWN_COMMAND_DETAIL);
    expect(screen.getByRole("alert")).not.toHaveTextContent("422");
    expect(screen.getByLabelText("Commands")).toHaveValue("LMX");
  });

  it("COMMAND-FE-002.1-S2: given the Command Form shows an UNKNOWN_COMMAND error when the player resubmits LM and the API accepts it then no error is shown", async () => {
    // GIVEN
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 2, y: 2, heading: "N" }],
      history: [],
    });
    const submitCommands = vi
      .fn()
      .mockRejectedValueOnce(new ApiError(422, "UNKNOWN_COMMAND", UNKNOWN_COMMAND_DETAIL))
      .mockResolvedValueOnce({
        operations: ["TURN_LEFT", "MOVE_FORWARD"],
        rovers: [{ x: 1, y: 2, heading: "W" }],
        steps: [],
      });
    render(<App client={makeClient({ createSession, submitCommands })} />);
    await createOneRoverSession(user);
    await user.type(await screen.findByLabelText("Commands"), "LMX");
    await user.click(screen.getByRole("button", { name: "Send commands" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(UNKNOWN_COMMAND_DETAIL);

    // WHEN
    await user.clear(screen.getByLabelText("Commands"));
    await user.type(screen.getByLabelText("Commands"), "LM");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    expect(
      await within(
        await screen.findByRole("gridcell", { name: "Cell (1,2)" }),
      ).findByRole("img", { name: "Rover 0 facing W" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

describe("SIMULATION-FE-002.1", () => {
  it("SIMULATION-FE-002.1-S1: given Rover 0 at 0 0 S when the API answers M with an OUT_OF_BOUNDS step then the grid keeps the rover at (0,0) facing S and marks it out of bounds", async () => {
    // GIVEN: plateau 5 5 with Rover 0 at 0 0 S
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 0, y: 0, heading: "S" }],
      history: [],
    });
    const submitCommands = vi.fn().mockResolvedValue({
      operations: ["MOVE_FORWARD"],
      rovers: [{ x: 0, y: 0, heading: "S" }],
      steps: [
        {
          rover_index: 0,
          operation: "MOVE_FORWARD",
          resulting_position: { x: 0, y: 0 },
          resulting_heading: "S",
          rejection: "OUT_OF_BOUNDS",
        },
      ],
    });
    render(<App client={makeClient({ createSession, submitCommands })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "0 0 S");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN: the player sends M to Rover 0
    await user.type(await screen.findByLabelText("Commands"), "M");
    await user.click(await screen.findByRole("button", { name: "Send commands" }));

    // THEN: the rover is unchanged and its cell carries the out-of-bounds indicator
    const cell = await screen.findByRole("gridcell", { name: "Cell (0,0)" });
    expect(within(cell).getByRole("img", { name: "Rover 0 facing S" })).toBeInTheDocument();
    expect(await within(cell).findByRole("status")).toHaveTextContent("Out of bounds");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

describe("SIMULATION-FE-003.1", () => {
  it("SIMULATION-FE-003.1-S1: given Rover 1 in front of Rover 0 when the API answers M with a COLLISION step then the grid keeps both rovers and marks the collision", async () => {
    // GIVEN: plateau 5 5 with Rover 0 at 2 2 N and Rover 1 at 2 3 N
    const user = userEvent.setup();
    const rovers = [
      { x: 2, y: 2, heading: "N" },
      { x: 2, y: 3, heading: "N" },
    ];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers,
      history: [],
    });
    const submitCommands = vi.fn().mockResolvedValue({
      operations: ["MOVE_FORWARD"],
      rovers,
      steps: [
        {
          rover_index: 0,
          operation: "MOVE_FORWARD",
          resulting_position: { x: 2, y: 2 },
          resulting_heading: "N",
          rejection: "COLLISION",
        },
      ],
    });
    render(<App client={makeClient({ createSession, submitCommands })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "2 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "2 3 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN: the player sends M to Rover 0
    await user.type(await screen.findByLabelText("Commands"), "M");
    await user.click(await screen.findByRole("button", { name: "Send commands" }));

    // THEN: Rover 0 stays and is marked, Rover 1 is untouched, no error is shown
    const cell = await screen.findByRole("gridcell", { name: "Cell (2,2)" });
    expect(within(cell).getByRole("img", { name: "Rover 0 facing N" })).toBeInTheDocument();
    expect(await within(cell).findByRole("status")).toHaveTextContent("Collision");
    const other = screen.getByRole("gridcell", { name: "Cell (2,3)" });
    expect(within(other).getByRole("img", { name: "Rover 1 facing N" })).toBeInTheDocument();
    expect(within(other).queryByRole("status")).not.toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});

describe("MISSION-FE-003.2", () => {
  it("MISSION-FE-003.2-S1: given rovers that already moved when the player clicks Replay then the history is fetched and the grid shows the initial positions", async () => {
    // GIVEN: a session whose Rover 0 moved from 1 2 N to 1 3 N
    const user = userEvent.setup();
    const initial = [
      { x: 1, y: 2, heading: "N" },
      { x: 3, y: 3, heading: "E" },
    ];
    const moved = [{ x: 1, y: 3, heading: "N" }, initial[1]];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: initial,
      history: [],
    });
    const submitCommands = vi.fn().mockResolvedValue({ operations: [], rovers: moved, steps: [] });
    const fetchHistory = vi.fn().mockResolvedValue({ initial_rovers: initial, history: [] });
    render(<App client={makeClient({ createSession, submitCommands, fetchHistory })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));
    await user.type(await screen.findByLabelText("Commands"), "M");
    await user.click(await screen.findByRole("button", { name: "Send commands" }));
    await screen.findByRole("img", { name: "Rover 0 facing N" });

    // WHEN
    await user.click(screen.getByRole("button", { name: "Replay" }));

    // THEN
    expect(fetchHistory).toHaveBeenCalledTimes(1);
    const start = await screen.findByRole("gridcell", { name: "Cell (1,2)" });
    expect(await within(start).findByRole("img", { name: "Rover 0 facing N" })).toBeInTheDocument();
    const other = screen.getByRole("gridcell", { name: "Cell (3,3)" });
    expect(within(other).getByRole("img", { name: "Rover 1 facing E" })).toBeInTheDocument();
  });

  it("MISSION-FE-003.2-S2: given the session is gone on the server when the player clicks Replay then the error is shown and no replay starts", async () => {
    // GIVEN: the API answers the history request with 404 SESSION_NOT_FOUND
    const user = userEvent.setup();
    const rovers = [{ x: 1, y: 2, heading: "N" }];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers,
      history: [],
    });
    const fetchHistory = vi
      .fn()
      .mockRejectedValue(new ApiError(404, "SESSION_NOT_FOUND", "SESSION_NOT_FOUND"));
    render(<App client={makeClient({ createSession, fetchHistory })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN
    await user.click(await screen.findByRole("button", { name: "Replay" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent("SESSION_NOT_FOUND");
    expect(screen.queryByRole("button", { name: "Next Step" })).not.toBeInTheDocument();
  });
});

describe("MISSION-FE-003.1", () => {
  it("MISSION-FE-003.1-S1: given a replay at cursor 0 when the player clicks Next Step then the cursor moves to 1 and the grid shows the state after the first step without an API call", async () => {
    // GIVEN: Rover 0 at 1 2 N with a two-step history (L then M)
    const user = userEvent.setup();
    const initial = [{ x: 1, y: 2, heading: "N" }];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: initial,
      history: [],
    });
    const fetchHistory = vi.fn().mockResolvedValue({
      initial_rovers: initial,
      history: [
        {
          rover_index: 0,
          operation: "TURN_LEFT",
          resulting_position: { x: 1, y: 2 },
          resulting_heading: "W",
          rejection: null,
        },
        {
          rover_index: 0,
          operation: "MOVE_FORWARD",
          resulting_position: { x: 0, y: 2 },
          resulting_heading: "W",
          rejection: null,
        },
      ],
    });
    const submitCommands = vi.fn();
    render(<App client={makeClient({ createSession, fetchHistory, submitCommands })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));
    await user.click(await screen.findByRole("button", { name: "Replay" }));

    // WHEN
    await user.click(await screen.findByRole("button", { name: "Next Step" }));

    // THEN
    expect(screen.getByText("Step 1 / 2")).toBeInTheDocument();
    const cell = screen.getByRole("gridcell", { name: "Cell (1,2)" });
    expect(within(cell).getByRole("img", { name: "Rover 0 facing W" })).toBeInTheDocument();
    expect(fetchHistory).toHaveBeenCalledTimes(1);
    expect(submitCommands).not.toHaveBeenCalled();
  });
});

describe("MISSION-STORY-003", () => {
  it("MISSION-STORY-003-S3: given a rejected step in the history when the replay steps onto it then the rover stays and the grid shows the out-of-bounds indicator", async () => {
    // GIVEN: Rover 0 at 0 0 S whose M was rejected as OUT_OF_BOUNDS
    const user = userEvent.setup();
    const initial = [{ x: 0, y: 0, heading: "S" }];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: initial,
      history: [],
    });
    const fetchHistory = vi.fn().mockResolvedValue({
      initial_rovers: initial,
      history: [
        {
          rover_index: 0,
          operation: "MOVE_FORWARD",
          resulting_position: { x: 0, y: 0 },
          resulting_heading: "S",
          rejection: "OUT_OF_BOUNDS",
        },
      ],
    });
    render(<App client={makeClient({ createSession, fetchHistory })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "0 0 S");
    await user.click(screen.getByRole("button", { name: "Create session" }));
    await user.click(await screen.findByRole("button", { name: "Replay" }));
    const cell = screen.getByRole("gridcell", { name: "Cell (0,0)" });
    expect(within(cell).queryByRole("status")).not.toBeInTheDocument();

    // WHEN
    await user.click(screen.getByRole("button", { name: "Next Step" }));

    // THEN
    expect(within(cell).getByRole("img", { name: "Rover 0 facing S" })).toBeInTheDocument();
    expect(within(cell).getByRole("status")).toHaveTextContent("Out of bounds");
  });
});

describe("MISSION-FE-004.1", () => {
  it("MISSION-FE-004.1-S1: given a session in replay when the player resets it then the grid and the replay disappear and the Plateau Form stays available", async () => {
    // GIVEN: a session with two rovers and a replay in progress
    const user = userEvent.setup();
    const rovers = [
      { x: 1, y: 2, heading: "N" },
      { x: 3, y: 3, heading: "E" },
    ];
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers,
      history: [],
    });
    const fetchHistory = vi.fn().mockResolvedValue({ initial_rovers: rovers, history: [] });
    const resetSession = vi.fn().mockResolvedValue(null);
    render(<App client={makeClient({ createSession, fetchHistory, resetSession })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));
    await user.click(await screen.findByRole("button", { name: "Replay" }));
    await screen.findByRole("button", { name: "Next Step" });

    // WHEN
    await user.click(screen.getByRole("button", { name: "Reset session" }));

    // THEN
    expect(resetSession).toHaveBeenCalledTimes(1);
    expect(screen.queryByRole("grid")).not.toBeInTheDocument();
    expect(screen.queryAllByRole("img")).toHaveLength(0);
    expect(screen.queryByRole("button", { name: "Next Step" })).not.toBeInTheDocument();
    expect(screen.getByLabelText("Plateau")).toBeInTheDocument();
  });

  it("MISSION-FE-004.1-S2: given the session is gone on the server when the player resets then the detail is shown and the grid stays", async () => {
    // GIVEN: the API answers the reset with 404 and a detail text
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [{ x: 1, y: 2, heading: "N" }],
      history: [],
    });
    const resetSession = vi
      .fn()
      .mockRejectedValue(new ApiError(404, "SESSION_NOT_FOUND", "No active session"));
    render(<App client={makeClient({ createSession, resetSession })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN
    await user.click(await screen.findByRole("button", { name: "Reset session" }));

    // THEN
    expect(await screen.findByRole("alert")).toHaveTextContent("No active session");
    expect(screen.getByRole("img", { name: "Rover 0 facing N" })).toBeInTheDocument();
  });
});

describe("SIMULATION-FE-001.1 (state report)", () => {
  it("SIMULATION-FE-001.1-S1: given the kata sample when both command strings are sent then the Rovers panel reports 1 3 N and 5 1 E", async () => {
    // GIVEN: plateau 5 5 with Rover 0 at 1 2 N and Rover 1 at 3 3 E
    const user = userEvent.setup();
    const createSession = vi.fn().mockResolvedValue({
      plateau: { width: 5, height: 5 },
      rovers: [
        { x: 1, y: 2, heading: "N" },
        { x: 3, y: 3, heading: "E" },
      ],
      history: [],
    });
    const submitCommands = vi
      .fn()
      .mockResolvedValueOnce({
        operations: [],
        rovers: [
          { x: 1, y: 3, heading: "N" },
          { x: 3, y: 3, heading: "E" },
        ],
        steps: [],
      })
      .mockResolvedValueOnce({
        operations: [],
        rovers: [
          { x: 1, y: 3, heading: "N" },
          { x: 5, y: 1, heading: "E" },
        ],
        steps: [],
      });
    render(<App client={makeClient({ createSession, submitCommands })} />);
    await user.type(screen.getByLabelText("Plateau"), "5 5");
    await user.type(screen.getByLabelText("Rover 0"), "1 2 N");
    await user.click(screen.getByRole("button", { name: "Add rover" }));
    await user.type(screen.getByLabelText("Rover 1"), "3 3 E");
    await user.click(screen.getByRole("button", { name: "Create session" }));

    // WHEN: LMLMLMLMM for Rover 0, then MMRMMRMRRM for Rover 1
    await user.type(await screen.findByLabelText("Commands"), "LMLMLMLMM");
    await user.click(screen.getByRole("button", { name: "Send commands" }));
    await user.selectOptions(screen.getByLabelText("Rover"), "1");
    await user.clear(screen.getByLabelText("Commands"));
    await user.type(screen.getByLabelText("Commands"), "MMRMMRMRRM");
    await user.click(screen.getByRole("button", { name: "Send commands" }));

    // THEN
    const report = await screen.findByRole("region", { name: "Rovers" });
    expect(await within(report).findByText("5 1 E")).toBeInTheDocument();
    expect(within(report).getByText("1 3 N")).toBeInTheDocument();
  });
});
