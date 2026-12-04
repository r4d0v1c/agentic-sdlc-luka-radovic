import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ReplayControls } from "./ReplayControls";

describe("MISSION-FE-003.1", () => {
  it("MISSION-FE-003.1-S2: given the cursor at 0 when Replay Controls render then Previous Step is disabled and does nothing", async () => {
    // GIVEN
    const user = userEvent.setup();
    const onPrevious = vi.fn();

    // WHEN
    render(<ReplayControls cursor={0} total={3} onPrevious={onPrevious} onNext={vi.fn()} />);
    await user.click(screen.getByRole("button", { name: "Previous Step" }));

    // THEN
    expect(screen.getByRole("button", { name: "Previous Step" })).toBeDisabled();
    expect(onPrevious).not.toHaveBeenCalled();
  });

  it("MISSION-FE-003.1-S3: given the cursor at the last step when Replay Controls render then Next Step is disabled and does nothing", async () => {
    // GIVEN
    const user = userEvent.setup();
    const onNext = vi.fn();

    // WHEN
    render(<ReplayControls cursor={3} total={3} onPrevious={vi.fn()} onNext={onNext} />);
    await user.click(screen.getByRole("button", { name: "Next Step" }));

    // THEN
    expect(screen.getByRole("button", { name: "Next Step" })).toBeDisabled();
    expect(onNext).not.toHaveBeenCalled();
  });
});
