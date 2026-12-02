import type { Heading, Plateau, Rover } from "../types";

interface GridViewProps {
  plateau: Plateau;
  rovers: Rover[];
  rejections?: Record<number, string>;
}

const REJECTION_LABELS: Record<string, string> = {
  OUT_OF_BOUNDS: "Out of bounds",
  COLLISION: "Collision",
};

const ROTATION: Record<Heading, number> = { N: 0, E: 90, S: 180, W: 270 };

export function GridView({ plateau, rovers, rejections = {} }: GridViewProps) {
  const rows = Array.from({ length: plateau.height + 1 }, (_, i) => plateau.height - i);
  const columns = Array.from({ length: plateau.width + 1 }, (_, x) => x);

  return (
    <div
      role="grid"
      style={{
        display: "grid",
        gridTemplateColumns: `repeat(${columns.length}, 3rem)`,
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
              {rover && rejections[roverIndex] && (
                <span role="status">
                  {REJECTION_LABELS[rejections[roverIndex]] ?? rejections[roverIndex]}
                </span>
              )}
            </div>
          );
        }),
      )}
    </div>
  );
}
