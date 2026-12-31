import js from "@eslint/js";
import astro from "eslint-plugin-astro";
import tseslint from "typescript-eslint";
import globals from "globals";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  globalIgnores(["dist/**", ".astro/**"]),

  {
    files: ["**/*.{js,mjs,cjs}"],
    extends: [js.configs.recommended],
  },

  {
    files: ["**/*.{ts,tsx,mts,cts}"],
    extends: [js.configs.recommended, tseslint.configs.recommended],
  },

  {
    files: ["*.{js,mjs,cjs,ts}", "scripts/**/*", "tests/**/*"],
    languageOptions: {
      globals: globals.node,
    },
  },

  {
    files: ["src/**/*.{js,ts}"],
    languageOptions: {
      globals: globals.browser,
    },
  },

  ...astro.configs.recommended,

  {
    files: ["**/*.astro"],
    languageOptions: {
      parserOptions: {
        parser: tseslint.parser,
      },
    },
  },
]);
