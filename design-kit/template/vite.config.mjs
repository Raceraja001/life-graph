import path from "node:path"
import tailwindcss from "@tailwindcss/vite"
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

// Plain ESM, loaded natively (--configLoader native): Vite then writes no temporary
// bundle into node_modules, which is read-only in life-graph's UI-check sandbox.
// VITE_CACHE_DIR moves the dependency cache somewhere writable there too.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": path.resolve(import.meta.dirname, "src") } },
  cacheDir: process.env.VITE_CACHE_DIR || "node_modules/.vite",
})
