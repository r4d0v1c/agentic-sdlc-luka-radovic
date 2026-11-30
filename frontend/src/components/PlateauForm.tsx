import { type FormEvent, useState } from "react";

import type { Heading, Plateau, Rover } from "./GridView";

export interface SessionRequest {
  plateau: Plateau;
  rovers: Rover[];
}

export interface Session {
  plateau: Plateau;
  rovers: Rover[];
  history: unknown[];
}

export interface SessionApi {
  createSession(request: SessionRequest): Promise<Session>;
}

interface PlateauFormProps {
  client: SessionApi;
  onSessionCreated: (session: Session) => void;
}

function parsePlateau(text: string): Plateau {
  const [width, height] = text.trim().split(/\s+/).map(Number);
  return { width, height };
}

function parseRover(text: string): Rover {
  const [x, y, heading] = text.trim().split(/\s+/);
  return { x: Number(x), y: Number(y), heading: heading as Heading };
}

export function PlateauForm({ client, onSessionCreated }: PlateauFormProps) {
  const [plateauText, setPlateauText] = useState("");
  const [roverTexts, setRoverTexts] = useState([""]);

  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    try {
      const session = await client.createSession({
        plateau: parsePlateau(plateauText),
        rovers: roverTexts.map(parseRover),
      });
      setError(null);
      onSessionCreated(session);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="plateau">Plateau</label>
      <input
        id="plateau"
        value={plateauText}
        onChange={(e) => setPlateauText(e.target.value)}
      />
      {roverTexts.map((text, index) => (
        <div key={index}>
          <label htmlFor={`rover-${index}`}>{`Rover ${index}`}</label>
          <input
            id={`rover-${index}`}
            value={text}
            onChange={(e) =>
              setRoverTexts(roverTexts.map((t, i) => (i === index ? e.target.value : t)))
            }
          />
        </div>
      ))}
      <button type="button" onClick={() => setRoverTexts([...roverTexts, ""])}>
        Add rover
      </button>
      <button type="submit">Submit</button>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
