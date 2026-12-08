// @ts-check
import { defineConfig } from "astro/config";

// Situs statis ripiw.id. CSS selalu jadi berkas terpisah agar CSP tidak perlu 'unsafe-inline'.
export default defineConfig({
  site: "https://ripiw.id",
  output: "static",
  trailingSlash: "never",
  build: { format: "file", inlineStylesheets: "never" },
  devToolbar: { enabled: false },
});
