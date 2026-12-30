import { educationCategories } from "./educationCategories";
import { getEducationCategoryZh } from "../i18n/educationCategoriesZh";

export function articleCategoryTitle(id: string, fallback: string): string {
  const zh = id.startsWith("zh/");
  const slug = id.split("/")[zh ? 1 : 0];

  return (
    (zh
      ? getEducationCategoryZh(slug)?.title
      : educationCategories.find((category) => category.slug === slug)
          ?.title) ?? fallback
  );
}
