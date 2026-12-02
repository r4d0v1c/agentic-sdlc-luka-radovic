import type { Rover } from "../types";
import { roverColor } from "./roverColor";

interface RoverStatusProps {
  rovers: Rover[];
}

export function RoverStatus({ rovers }: RoverStatusProps) {
  return (
    <section aria-label="Rovers" className="panel">
      <h2>Rovers</h2>
      <ul className="cards">
        {rovers.map((rover, index) => (
          <li key={index}>
            <span>
              <i className="dot" style={{ background: roverColor(index) }} />
              Rover {index}
            </span>
            <strong>{`${rover.x} ${rover.y} ${rover.heading}`}</strong>
          </li>
        ))}
      </ul>
    </section>
  );
}
