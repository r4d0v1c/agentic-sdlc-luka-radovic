import type { Heading, Plateau, Rover } from "../types";
import { roverColor } from "./roverColor";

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

const WHEEL_ROWS = [15, 29, 43];

function RoverIcon({ color }: { color: string }) {
  return (
    <svg viewBox="0 0 64 64" aria-hidden="true">
      {WHEEL_ROWS.map((y) => (
        <g key={y} fill="#1f2330" stroke="#0b0d12" strokeWidth="1.5">
          <rect x="9" y={y} width="8" height="10" rx="3" />
          <rect x="47" y={y} width="8" height="10" rx="3" />
        </g>
      ))}
      <rect x="19" y="14" width="26" height="40" rx="6" fill={color} stroke="#1b0d07" strokeWidth="2" />
      <rect x="22" y="30" width="20" height="20" rx="2" fill="#2b3a5c" stroke="#16203a" strokeWidth="1.2" />
      <path d="M22 36.7 H42 M22 43.3 H42 M28.7 30 V50 M35.3 30 V50" stroke="#5a77b0" strokeWidth="1" />
      <rect x="30" y="8" width="4" height="10" rx="1.5" fill="#d9d4cc" stroke="#1b0d07" strokeWidth="1.2" />
      <rect x="25" y="3" width="14" height="8" rx="2.5" fill="#f4f1ec" stroke="#1b0d07" strokeWidth="1.5" />
      <circle cx="29" cy="7" r="1.8" fill="#16203a" />
      <circle cx="35" cy="7" r="1.8" fill="#16203a" />
      <circle cx="23.5" cy="17.5" r="1.8" fill="#fff6d6" />
      <circle cx="40.5" cy="17.5" r="1.8" fill="#fff6d6" />
    </svg>
  );
}

export function GridView({ plateau, rovers, rejections = {} }: GridViewProps) {
  const rows = Array.from({ length: plateau.height + 1 }, (_, i) => plateau.height - i);
  const columns = Array.from({ length: plateau.width + 1 }, (_, x) => x);
  const track = (count: number) => `repeat(${count}, var(--cell))`;

  return (
    <div className="board">
      <div className="axis axis-y" style={{ gridTemplateRows: track(rows.length) }}>
        {rows.map((y) => (
          <span key={y}>{y}</span>
        ))}
      </div>
      <div role="grid" className="grid" style={{ gridTemplateColumns: track(columns.length) }}>
        {rows.flatMap((y) =>
          columns.map((x) => {
            const roverIndex = rovers.findIndex((r) => r.x === x && r.y === y);
            const rover = rovers[roverIndex];
            const rejection = rover ? rejections[roverIndex] : undefined;
            return (
              <div
                key={`${x},${y}`}
                role="gridcell"
                aria-label={`Cell (${x},${y})`}
                className={`cell${(x + y) % 2 ? " alt" : ""}${x === 0 && y === 0 ? " origin" : ""}`}
              >
                {rover && (
                  <>
                    <span className="rover-tag" style={{ color: roverColor(roverIndex) }}>
                      R{roverIndex}
                    </span>
                    <span
                      role="img"
                      aria-label={`Rover ${roverIndex} facing ${rover.heading}`}
                      className="rover"
                      style={{ transform: `rotate(${ROTATION[rover.heading]}deg)` }}
                    >
                      <RoverIcon color={roverColor(roverIndex)} />
                    </span>
                  </>
                )}
                {rejection && (
                  <span
                    role="status"
                    className={`rejection ${rejection.toLowerCase().replace(/_/g, "-")}`}
                  >
                    {REJECTION_LABELS[rejection] ?? rejection}
                  </span>
                )}
              </div>
            );
          }),
        )}
      </div>
      <div className="axis axis-x" style={{ gridTemplateColumns: track(columns.length) }}>
        {columns.map((x) => (
          <span key={x}>{x}</span>
        ))}
      </div>
    </div>
  );
}
