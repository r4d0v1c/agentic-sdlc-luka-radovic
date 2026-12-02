import { useState } from "react";

import type { CommandsApi, SessionApi } from "./api/apiClient";
import { CommandForm } from "./components/CommandForm";
import { GridView } from "./components/GridView";
import { PlateauForm } from "./components/PlateauForm";
import type { Session } from "./types";

interface AppProps {
  client: SessionApi & CommandsApi;
}

export function App({ client }: AppProps) {
  const [session, setSession] = useState<Session | null>(null);

  return (
    <main>
      <PlateauForm client={client} onSessionCreated={setSession} />
      {session && (
        <>
          <CommandForm
            roverCount={session.rovers.length}
            client={client}
            onCommandsSubmitted={() => undefined}
          />
          <GridView plateau={session.plateau} rovers={session.rovers} />
        </>
      )}
    </main>
  );
}
