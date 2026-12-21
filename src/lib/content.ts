import { getCollection } from 'astro:content';

// Keep unpublished Markdown out of every production route and listing.
// The local Astro development server can preview drafts.
export async function getVisibleArticles() {
  return getCollection('insights', ({ data }) => import.meta.env.DEV || data.draft === false);
}

export async function getVisibleEvents() {
  return getCollection('events', ({ id, data }) =>
    id.startsWith(data.lang + '/') && (import.meta.env.DEV || data.draft === false)
  );
}
