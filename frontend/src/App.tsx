import { useState } from "react";

import { GridView } from "./components/GridView";
import { PlateauForm, type Session, type SessionApi } from "./components/PlateauForm";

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
