import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { GridView } from "./GridView";

describe("MISSION-FE-001.2", () => {
  it("MISSION-FE-001.2-S1: given plateau 5 5 and two rovers when GridView renders then a 6x6 grid shows both rovers at their cells and no other", () => {
    // GIVEN
    const plateau = { width: 5, height: 5 };
    const rovers = [
      { x: 1, y: 2, heading: "N" as const },
      { x: 3, y: 3, heading: "E" as const },
    ];

    // WHEN
    render(<GridView plateau={plateau} rovers={rovers} />);

    // THEN
    expect(screen.getAllByRole("gridcell")).toHaveLength(36);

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

  it("MISSION-FE-001.2-S2: given plateau 3 3 and a single rover when GridView renders then a 4x4 grid shows one rover at (0,0) facing south", () => {
    // GIVEN
    const plateau = { width: 3, height: 3 };
    const rovers = [{ x: 0, y: 0, heading: "S" as const }];

    // WHEN
    render(<GridView plateau={plateau} rovers={rovers} />);

    // THEN
    expect(screen.getAllByRole("gridcell")).toHaveLength(16);

    const cell = screen.getByRole("gridcell", { name: "Cell (0,0)" });
    const icon = within(cell).getByRole("img", { name: "Rover 0 facing S" });
    expect(icon).toHaveStyle({ transform: "rotate(180deg)" });

    expect(screen.getAllByRole("img")).toHaveLength(1);
  });
});

describe("SIMULATION-FE-003.1", () => {
  it("SIMULATION-FE-003.1-S2: given one COLLISION and one OUT_OF_BOUNDS rejection when GridView renders then the two indicators are distinguishable", () => {
    // GIVEN
    const plateau = { width: 5, height: 5 };
    const rovers = [
      { x: 2, y: 2, heading: "N" as const },
      { x: 0, y: 0, heading: "S" as const },
    ];

    // WHEN
    render(
      <GridView
        plateau={plateau}
        rovers={rovers}
        rejections={{ 0: "COLLISION", 1: "OUT_OF_BOUNDS" }}
      />,
    );

    // THEN
    const collision = within(screen.getByRole("gridcell", { name: "Cell (2,2)" })).getByRole("status");
    const outOfBounds = within(screen.getByRole("gridcell", { name: "Cell (0,0)" })).getByRole("status");
    expect(collision).toHaveTextContent("Collision");
    expect(outOfBounds).toHaveTextContent("Out of bounds");
    expect(collision.textContent).not.toBe(outOfBounds.textContent);
  });
});
