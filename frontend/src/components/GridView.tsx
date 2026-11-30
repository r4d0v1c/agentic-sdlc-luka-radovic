export type Heading = "N" | "E" | "S" | "W";

export interface Plateau {
  width: number;
  height: number;
}

export interface Rover {
  x: number;
  y: number;
  heading: Heading;
}

interface GridViewProps {
  plateau: Plateau;
  rovers: Rover[];
}

const ROTATION: Record<Heading, number> = { N: 0, E: 90, S: 180, W: 270 };

export function GridView({ plateau, rovers }: GridViewProps) {
  const rows = Array.from({ length: plateau.height }, (_, i) => plateau.height - 1 - i);
  const columns = Array.from({ length: plateau.width }, (_, x) => x);

  return (
    <div
      role="grid"
      style={{
        display: "grid",
        gridTemplateColumns: `repeat(${plateau.width}, 3rem)`,
      }}
    >
      {rows.flatMap((y) =>
        columns.map((x) => {
          const roverIndex = rovers.findIndex((r) => r.x === x && r.y === y);
          const rover = rovers[roverIndex];
          return (
            <div
              key={`${x},${y}`}
              role="gridcell"
              aria-label={`Cell (${x},${y})`}
              style={{
                width: "3rem",
                height: "3rem",
                border: "1px solid #888",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              {rover && (
                <span
                  role="img"
                  aria-label={`Rover ${roverIndex} facing ${rover.heading}`}
                  style={{ transform: `rotate(${ROTATION[rover.heading]}deg)` }}
                >
                  ▲
                </span>
              )}
            </div>
          );
        }),
      )}
    </div>
  );
}
