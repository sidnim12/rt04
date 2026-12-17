import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  use: { baseURL: "http://127.0.0.1:8042", channel: "chrome" },
  webServer: {
    command:
      "cd .. && .venv\\Scripts\\python.exe -m uvicorn launchiq.api:app --port 8042",
    url: "http://127.0.0.1:8042/api/health",
    timeout: 60000,
  },
});
