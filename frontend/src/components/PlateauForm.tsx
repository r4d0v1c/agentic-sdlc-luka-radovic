import { type FormEvent, useState } from "react";

import type { SessionApi } from "../api/apiClient";
import type { Heading, Plateau, Rover, Session } from "../types";
import { roverColor } from "./roverColor";

interface PlateauFormProps {
  client: SessionApi;
  onSessionCreated: (session: Session) => void;
  /** An active session fixes its plateau and rovers until it is reset. */
  locked?: boolean;
}

function parsePlateau(text: string): Plateau {
  const [width, height] = text.trim().split(/\s+/).map(Number);
  return { width, height };
}

function parseRover(text: string): Rover {
  const [x, y, heading] = text.trim().split(/\s+/);
  return { x: Number(x), y: Number(y), heading: heading as Heading };
}

export function PlateauForm({ client, onSessionCreated, locked = false }: PlateauFormProps) {
  const [plateauText, setPlateauText] = useState("");
  const [roverTexts, setRoverTexts] = useState([""]);

  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    try {
      const session = await client.createSession({
        plateau: parsePlateau(plateauText),
        rovers: roverTexts.filter((text) => text.trim() !== "").map(parseRover),
      });
      setError(null);
      onSessionCreated(session);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <fieldset disabled={locked}>
        <label htmlFor="plateau">Plateau</label>
        <input
          id="plateau"
          value={plateauText}
          onChange={(e) => setPlateauText(e.target.value)}
        />
        {roverTexts.map((text, index) => (
          <div key={index} className="rover-field">
            <label htmlFor={`rover-${index}`}>{`Rover ${index}`}</label>
            <span className="dot" style={{ background: roverColor(index) }} />
            <input
              id={`rover-${index}`}
              value={text}
              onChange={(e) =>
                setRoverTexts(roverTexts.map((t, i) => (i === index ? e.target.value : t)))
              }
            />
          </div>
        ))}
        <div className="actions">
          <button type="button" onClick={() => setRoverTexts([...roverTexts, ""])}>
            Add rover
          </button>
          <button type="submit">Create session</button>
        </div>
      </fieldset>
      {locked && <p className="hint locked">Reset the session to start a new mission</p>}
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
