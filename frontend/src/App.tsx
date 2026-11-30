import { useState } from "react";

import type { SessionApi } from "./api/apiClient";
import { GridView } from "./components/GridView";
import { PlateauForm } from "./components/PlateauForm";
import type { Session } from "./types";

interface AppProps {
  client: SessionApi;
}

export function App({ client }: AppProps) {
  const [session, setSession] = useState<Session | null>(null);

  return (
    <main>
      <PlateauForm client={client} onSessionCreated={setSession} />
      {session && <GridView plateau={session.plateau} rovers={session.rovers} />}
    </main>
  );
}
