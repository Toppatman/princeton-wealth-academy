import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

const excludedPaths = new Set([
  '/admin/',
  '/admin/index.html',
  '/zh/insights/language-test/',
]);

export default defineConfig({
  site: 'https://princetonwealthacademy.com',
  integrations: [
    sitemap({
      filter: (page) =>
        !excludedPaths.has(new URL(page).pathname),
    }),
  ],
});
