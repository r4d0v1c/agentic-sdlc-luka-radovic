import type { Rover } from "../types";

interface RoverStatusProps {
  rovers: Rover[];
}

export function RoverStatus({ rovers }: RoverStatusProps) {
  return (
    <section aria-label="Rovers">
      <h2>Rovers</h2>
      <ul>
        {rovers.map((rover, index) => (
          <li key={index}>
            <span>Rover {index}</span> <strong>{`${rover.x} ${rover.y} ${rover.heading}`}</strong>
          </li>
        ))}
      </ul>
    </section>
  );
}
