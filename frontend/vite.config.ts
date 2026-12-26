import { fileURLToPath, URL } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";
import { resolveApiBaseUrl } from "./src/lib/api/env";

export default defineConfig(({ command, mode }) => {
  if (command === "build" && mode === "production") {
    const env = loadEnv(mode, process.cwd(), "");
    resolveApiBaseUrl({
      rawUrl: env.VITE_API_BASE_URL ?? process.env.VITE_API_BASE_URL,
      isProd: true,
    });
  }

  return {
    plugins: [react()],
    resolve: {
      alias: {
        "@": fileURLToPath(new URL("./src", import.meta.url)),
      },
    },
  };
});
