import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      "/agents": "http://localhost:8010",
      "/sessions": "http://localhost:8010",
      "/state": "http://localhost:8010",
      "/chat": "http://localhost:8010",
      "/healthz": "http://localhost:8010",
    },
  },
});
