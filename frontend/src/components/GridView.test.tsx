import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { GridView } from "./GridView";

describe("MISSION-FE-001.2", () => {
  it("MISSION-FE-001.2-S1: given plateau 5x5 and two rovers when GridView renders then both rovers are shown at their cells and no other", () => {
    // GIVEN
    const plateau = { width: 5, height: 5 };
    const rovers = [
      { x: 1, y: 2, heading: "N" as const },
      { x: 3, y: 3, heading: "E" as const },
    ];

    // WHEN
    render(<GridView plateau={plateau} rovers={rovers} />);

    // THEN
    expect(screen.getAllByRole("gridcell")).toHaveLength(25);

    const cellOfRover0 = screen.getByRole("gridcell", { name: "Cell (1,2)" });
    expect(
      within(cellOfRover0).getByRole("img", { name: "Rover 0 facing N" }),
    ).toBeInTheDocument();

    const cellOfRover1 = screen.getByRole("gridcell", { name: "Cell (3,3)" });
    expect(
      within(cellOfRover1).getByRole("img", { name: "Rover 1 facing E" }),
    ).toBeInTheDocument();

    expect(screen.getAllByRole("img")).toHaveLength(2);
  });
});
