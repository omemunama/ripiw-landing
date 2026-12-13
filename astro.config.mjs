// @ts-check
import { defineConfig } from "astro/config";

// Situs statis ripiw.id. CSS dan skrip selalu jadi berkas terpisah agar CSP tidak perlu 'unsafe-inline'
// (script-src hanya 'self').
export default defineConfig({
  site: "https://ripiw.id",
  output: "static",
  trailingSlash: "never",
  build: { format: "file", inlineStylesheets: "never" },
  vite: { build: { assetsInlineLimit: 0 } },
  devToolbar: { enabled: false },
});
