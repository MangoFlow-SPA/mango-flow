import { defineConfig } from "vite";
import { resolve } from "path";

export default defineConfig({
  build: {
    lib: {
      entry: resolve(__dirname, "src/index.ts"),
      name: "MangoFlow",
      formats: ["es", "iife"],
      fileName: (format) => {
        if (format === "iife") return "mangoflow.min.js";
        return "mangoflow.esm.js";
      },
    },
    outDir: resolve(__dirname, "dist"),
    emptyOutDir: true,
    minify: "esbuild",
    sourcemap: true,
    rollupOptions: {
      output: {
        // No code splitting for the runtime — single bundle
        inlineDynamicImports: true,
      },
    },
  },
});
