import { type FormEvent, useState } from "react";

import type { CommandsApi } from "../api/apiClient";
import type { CommandsResponse } from "../types";

interface CommandFormProps {
  roverCount: number;
  client: CommandsApi;
  onCommandsSubmitted: (roverIndex: number, result: CommandsResponse) => void;
}

export function CommandForm({ roverCount, client, onCommandsSubmitted }: CommandFormProps) {
  const [roverIndex, setRoverIndex] = useState(0);
  const [commandsText, setCommandsText] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    try {
      const result = await client.submitCommands({
        rover_index: roverIndex,
        commands: commandsText,
      });
      setError(null);
      onCommandsSubmitted(roverIndex, result);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <label htmlFor="rover-select">Rover</label>
      <select
        id="rover-select"
        value={roverIndex}
        onChange={(e) => setRoverIndex(Number(e.target.value))}
      >
        {Array.from({ length: roverCount }, (_, i) => (
          <option key={i} value={i}>
            Rover {i}
          </option>
        ))}
      </select>
      <label htmlFor="commands-input">Commands</label>
      <input
        id="commands-input"
        value={commandsText}
        onChange={(e) => setCommandsText(e.target.value)}
      />
      <div className="actions">
        <button type="submit">Send commands</button>
      </div>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
