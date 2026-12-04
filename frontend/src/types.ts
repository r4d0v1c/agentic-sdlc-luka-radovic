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

export interface CommandsRequest {
  rover_index: number;
  commands: string;
}

export interface Step {
  rover_index: number;
  operation: string;
  resulting_position: { x: number; y: number };
  resulting_heading: Heading;
  rejection: string | null;
}

export interface CommandsResponse {
  operations: string[];
  rovers: Rover[];
  steps: Step[];
}

export interface HistoryResponse {
  initial_rovers: Rover[];
  history: Step[];
}
