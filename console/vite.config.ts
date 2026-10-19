import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev: proxy API + WebSocket to the orchestrator on localhost:8765 (`make console`).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8765", "/ws": { target: "ws://127.0.0.1:8765", ws: true } } },
});
