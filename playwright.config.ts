import { defineConfig } from "@playwright/test";

// Set PATHFINDER_BASE_URL to run the same scenarios against an already running
// deployment (the Docker containers on http://127.0.0.1:8080, or the public
// site). No local servers are started in that case.
const externalBaseUrl = process.env.PATHFINDER_BASE_URL;

export default defineConfig({
  testDir: "./tests",
  reporter: [["list"], ["html", { open: "never" }], ["json", { outputFile: "test-results/results.json" }]],
  use: {
    baseURL: externalBaseUrl ?? "http://127.0.0.1:5173",
    viewport: { width: 1440, height: 1050 },
    channel: process.env.PLAYWRIGHT_CHANNEL,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  webServer: externalBaseUrl ? undefined : [
    {
      command: process.env.PATHFINDER_PYTHON
        ? `\"${process.env.PATHFINDER_PYTHON}\" -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
        : process.platform === "win32"
          ? ".venv\\Scripts\\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
          : ".venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000",
      cwd: "backend",
      url: "http://127.0.0.1:8000/health",
      reuseExistingServer: !process.env.CI,
    },
    {
      command: "npm run dev -- --port 5173 --strictPort",
      url: "http://127.0.0.1:5173",
      reuseExistingServer: !process.env.CI,
    },
  ],
});
