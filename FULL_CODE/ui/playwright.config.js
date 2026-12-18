import { defineConfig } from "@playwright/test";
const externalUrl = process.env.LAUNCHIQ_TEST_URL;
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  use: { baseURL: externalUrl || "http://127.0.0.1:8042", channel: "chrome" },
  webServer: externalUrl ? undefined : {
    command:
      `cd .. && "${process.env.LAUNCHIQ_TEST_PYTHON || (process.platform === "win32" ? ".venv\\Scripts\\python.exe" : ".venv/bin/python")}" -m uvicorn launchiq.api:app --port 8042`,
    url: "http://127.0.0.1:8042/api/health",
    timeout: 60000,
  },
});
