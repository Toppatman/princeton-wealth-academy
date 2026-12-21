import type { ResourceCategorySlug, ResourceLocale } from './resources';

/**
 * Add real resources here AFTER their titles, descriptions, URLs, and
 * translations have been approved. Keep unapproved entries as drafts.
 */
export interface ResourceEntry {
  // Set false only after approval. An omitted flag is also unpublished.
  draft?: boolean;
  id: string;
  category: ResourceCategorySlug;
  locale: ResourceLocale;
  title: string;
  description: string;
  href: string;
  format: 'PDF' | 'Article' | 'Video' | 'Webpage';
  external?: boolean;
}

export const resourceEntries: ResourceEntry[] = [];

/*
Example for the later content-upload phase (do not activate until the file exists):

export const resourceEntries: ResourceEntry[] = [
  {
    draft: false, // Only after approval and the file exists.
    id: 'sample-guide-en',
    category: 'guides',
    locale: 'en',
    title: 'Approved Guide Title',
    description: 'Approved summary of the guide.',
    href: '/resources/approved-guide.pdf',
    format: 'PDF',
  },
  {
    draft: false, // Only after approval and the file exists.
    id: 'sample-guide-zh',
    category: 'guides',
    locale: 'zh',
    title: '已审核的指南标题',
    description: '已审核的指南简介。',
    href: '/resources/approved-guide-zh.pdf',
    format: 'PDF',
  },
];

Place these PDFs in public/resources/ (or link to actual published pages).
*/
