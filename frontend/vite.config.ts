/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import { readFileSync } from "node:fs";
import react from "@vitejs/plugin-react";

// the security headers live in vercel.json; the local preview sends the same ones, so the browser tests cover them
const SECURITY_HEADERS = Object.fromEntries(
  JSON.parse(readFileSync(new URL("./vercel.json", import.meta.url), "utf8"))
    .headers[0].headers.map((h: { key: string; value: string }) => [h.key, h.value]));
const OCR_VERSION = JSON.parse(readFileSync(new URL("./node_modules/tesseract.js/package.json", import.meta.url), "utf8")).version;
const BACKEND = process.env.VITE_BACKEND ?? "http://127.0.0.1:8001";

export default defineConfig({
  plugins: [react()],
  define: { __OCR_DIR__: JSON.stringify(`/assets/ocr-${OCR_VERSION}`) }, // filled by scripts/copy-ocr.mjs
  server: { port: 5173, strictPort: true, proxy: { "/api": BACKEND } },
  preview: { port: 5173, strictPort: true, headers: SECURITY_HEADERS, proxy: { "/api": BACKEND } },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    css: false,
  },
});
