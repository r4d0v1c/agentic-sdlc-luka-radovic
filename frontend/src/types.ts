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

export interface SessionRequest {
  plateau: Plateau;
  rovers: Rover[];
}

export interface Session {
  plateau: Plateau;
  rovers: Rover[];
  history: unknown[];
}
