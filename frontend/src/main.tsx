import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { createHttpClient } from "./api/apiClient";
import { App } from "./App";
import "./styles.css";

const client = createHttpClient(
  window.fetch.bind(window),
  import.meta.env.VITE_API_BASE_URL ?? "",
);

createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <App client={client} />
  </StrictMode>,
);
