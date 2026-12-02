import { useState } from "react";

import type { CommandsApi, HistoryApi, ResetApi, SessionApi } from "./api/apiClient";
import { CommandForm } from "./components/CommandForm";
import { GridView } from "./components/GridView";
import { PlateauForm } from "./components/PlateauForm";
import { ReplayControls } from "./components/ReplayControls";
import { RoverStatus } from "./components/RoverStatus";
import type { CommandsResponse, HistoryResponse, Rover, Session, Step } from "./types";

interface AppProps {
  client: SessionApi & CommandsApi & HistoryApi & ResetApi;
}

interface Replay extends HistoryResponse {
  cursor: number;
}

function rejectionsOf(steps: Step[]): Record<number, string> {
  return Object.fromEntries(
    steps
      .filter((step) => step.rejection)
      .map((step) => [step.rover_index, step.rejection as string]),
  );
}

function messageOf(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

function roversAt(replay: Replay): Rover[] {
  const rovers = [...replay.initial_rovers];
  for (const step of replay.history.slice(0, replay.cursor)) {
    rovers[step.rover_index] = {
      ...step.resulting_position,
      heading: step.resulting_heading,
    };
  }
  return rovers;
}

export function App({ client }: AppProps) {
  const [session, setSession] = useState<Session | null>(null);
  const [lastSteps, setLastSteps] = useState<Step[]>([]);
  const [replay, setReplay] = useState<Replay | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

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
    setReplay(null);
  }

  function handleSessionCreated(created: Session): void {
    setSession(created);
    setLastSteps([]);
    setReplay(null);
  }

  function moveCursor(delta: number): void {
    setReplay((current) => (current ? { ...current, cursor: current.cursor + delta } : current));
  }

  async function handleReset(): Promise<void> {
    try {
      await client.resetSession();
    } catch (error) {
      setActionError(messageOf(error));
      return;
    }
    setSession(null);
    setLastSteps([]);
    setReplay(null);
    setActionError(null);
  }

  async function handleReplay(): Promise<void> {
    // The history is fetched once; stepping never calls the backend (Chapter 6.5)
    try {
      const fetched = await client.fetchHistory();
      setReplay({ ...fetched, cursor: 0 });
      setActionError(null);
    } catch (error) {
      setReplay(null);
      setActionError(messageOf(error));
    }
  }


  const displayedRovers = session ? (replay ? roversAt(replay) : session.rovers) : [];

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
          <button type="button" onClick={handleReplay}>
            Replay
          </button>
          <button type="button" onClick={handleReset}>
            Reset session
          </button>
          {actionError && <p role="alert">{actionError}</p>}
          {replay && (
            <ReplayControls
              cursor={replay.cursor}
              total={replay.history.length}
              onPrevious={() => moveCursor(-1)}
              onNext={() => moveCursor(1)}
            />
          )}
          <GridView
            plateau={session.plateau}
            rovers={displayedRovers}
            rejections={rejectionsOf(replay ? replay.history.slice(replay.cursor - 1, replay.cursor) : lastSteps)}
          />
          <RoverStatus rovers={displayedRovers} />
        </>
      )}
    </main>
  );
}
