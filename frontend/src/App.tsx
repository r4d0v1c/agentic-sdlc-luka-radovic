import { useState } from "react";

import type { CommandsApi, SessionApi } from "./api/apiClient";
import { CommandForm } from "./components/CommandForm";
import { GridView } from "./components/GridView";
import { PlateauForm } from "./components/PlateauForm";
import type { CommandsResponse, Session, Step } from "./types";

interface AppProps {
  client: SessionApi & CommandsApi;
}

export function App({ client }: AppProps) {
  const [session, setSession] = useState<Session | null>(null);
  const [lastSteps, setLastSteps] = useState<Step[]>([]);

  function handleCommandsSubmitted(
    _roverIndex: number,
    result: CommandsResponse,
  ): void {
    // App appends the new steps and adopts the updated rover states
    // (Chapter 6.2 step 8, SIMULATION-FE-001.1)
    setSession((current) =>
      current
        ? {
            ...current,
            rovers: result.rovers ?? current.rovers,
            history: [...current.history, ...(result.steps ?? [])],
          }
        : current,
    );
    setLastSteps(result.steps ?? []);
  }

  function handleSessionCreated(created: Session): void {
    setSession(created);
    setLastSteps([]);
  }

  const rejections = Object.fromEntries(
    lastSteps
      .filter((step) => step.rejection)
      .map((step) => [step.rover_index, step.rejection as string]),
  );

  return (
    <main>
      <PlateauForm client={client} onSessionCreated={handleSessionCreated} />
      {session && (
        <>
          <CommandForm
            roverCount={session.rovers.length}
            client={client}
            onCommandsSubmitted={handleCommandsSubmitted}
          />
          <GridView plateau={session.plateau} rovers={session.rovers} rejections={rejections} />
        </>
      )}
    </main>
  );
}
