import { useEffect, useState } from "react";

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

// The history endpoint returns rovers and steps but not the plateau, so the
// browser remembers it to restore an active session after a reload
// (MISSION-FE-001.1-S6, MISSION-FE-001.1-S7).
const PLATEAU_KEY = "mars-rover.plateau";

function rejectionsOf(steps: Step[]): Record<number, string> {
  return Object.fromEntries(
    steps
      .filter((step) => step.rejection)
      .map((step) => [step.rover_index, step.rejection as string]),
  );
}

function plural(count: number, noun: string): string {
  return `${count} ${noun}${count === 1 ? "" : "s"}`;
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

  useEffect(() => {
    const remembered = localStorage.getItem(PLATEAU_KEY);
    if (!remembered) return;
    let cancelled = false;
    client
      .fetchHistory()
      .then((fetched) => {
        if (cancelled) return;
        setSession(
          (current) =>
            current ?? {
              plateau: JSON.parse(remembered),
              rovers: roversAt({ ...fetched, cursor: fetched.history.length }),
              history: fetched.history,
            },
        );
      })
      .catch(() => localStorage.removeItem(PLATEAU_KEY));
    return () => {
      cancelled = true;
    };
  }, [client]);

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
    localStorage.setItem(PLATEAU_KEY, JSON.stringify(created.plateau));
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
    localStorage.removeItem(PLATEAU_KEY);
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

  const rejections = rejectionsOf(
    replay ? replay.history.slice(replay.cursor - 1, replay.cursor) : lastSteps,
  );

  return (
    <>
      <header className="topbar">
        <div className="brand">
          <div className="planet" />
          <div>
            <h1>Mars Rover Mission Control</h1>
            <p>Deploy rovers, send L / R / M commands, replay every step</p>
          </div>
        </div>
        {session && (
          <div className="pills">
            <span className="pill live">Session active</span>
            <span className="pill">
              Plateau {session.plateau.width} {session.plateau.height} ·{" "}
              {(session.plateau.width + 1) * (session.plateau.height + 1)} cells
            </span>
            <span className="pill">
              {plural(session.rovers.length, "rover")} · {plural(session.history.length, "step")}
            </span>
          </div>
        )}
      </header>

      <main className="layout">
        <section>
          <div className="panel">
            <h2>1 · Setup</h2>
            <PlateauForm
              client={client}
              onSessionCreated={handleSessionCreated}
              locked={session !== null}
            />
            {session && (
              <button type="button" className="danger" onClick={handleReset}>
                Reset session
              </button>
            )}
          </div>
          <div className="panel">
            <h2>2 · Commands</h2>
            {session ? (
              <CommandForm
                roverCount={session.rovers.length}
                client={client}
                onCommandsSubmitted={handleCommandsSubmitted}
              />
            ) : (
              <p className="hint">Create a session to send commands to the rovers.</p>
            )}
          </div>
        </section>

        <section className="stage">
          <div className="stage-head">
            <h2>Plateau</h2>
            {session && (
              <span>
                x 0 to {session.plateau.width} · y 0 to {session.plateau.height} · lower-left
                is (0,0)
              </span>
            )}
          </div>
          {session ? (
            <>
              <GridView plateau={session.plateau} rovers={displayedRovers} rejections={rejections} />
              <div className="legend">
                <span>
                  <i style={{ background: "var(--warn)" }} />
                  Out of bounds
                </span>
                <span>
                  <i style={{ background: "var(--bad)" }} />
                  Collision
                </span>
              </div>
            </>
          ) : (
            <p className="empty">
              No session yet.
              <br />
              Enter the plateau and the rovers on the left, then create the session.
            </p>
          )}
        </section>

        <section>
          {session && (
            <>
              <RoverStatus rovers={displayedRovers} />
              <div className="panel">
                <h2>3 · Replay</h2>
                <button type="button" className="primary" onClick={handleReplay}>
                  Replay
                </button>
                {replay && (
                  <ReplayControls
                    cursor={replay.cursor}
                    total={replay.history.length}
                    onPrevious={() => moveCursor(-1)}
                    onNext={() => moveCursor(1)}
                  />
                )}
                {actionError && <p role="alert">{actionError}</p>}
              </div>
            </>
          )}
        </section>
      </main>
    </>
  );
}
