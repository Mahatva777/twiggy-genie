import { defineConfig, devices } from "@playwright/test";

const PORT = 8123;

// Build the web app first: the server shows web/dist. Its model is a script, so no key is needed.
export default defineConfig({
  testDir: "e2e",
  timeout: 45_000,
  forbidOnly: Boolean(process.env.CI),
  use: { baseURL: `http://127.0.0.1:${PORT}`, trace: "retain-on-failure" },
  projects: [{ name: "chromium", use: devices["Desktop Chrome"] }],
  webServer: {
    command: `uv run python e2e_server.py ${PORT}`,
    cwd: "../backend",
    url: `http://127.0.0.1:${PORT}/health`,
    timeout: 60_000,
  },
});
