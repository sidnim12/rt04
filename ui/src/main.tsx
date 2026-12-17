import { createRoot } from "react-dom/client";
const response = await fetch("/api/health");
createRoot(document.getElementById("root")!).render(
  <main>LaunchIQ · {(await response.json()).status}</main>,
);
