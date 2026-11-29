export const siteUrl = "https://princetonwealthacademy.com";

export const organizationId = `${siteUrl}/#organization`;

export const founderId = `${siteUrl}/about/sharon-deng/#person`;

export const organizationSchema = {
  "@context": "https://schema.org",
  "@type": "Organization",
  "@id": organizationId,
  name: "Princeton Wealth Academy",
  url: `${siteUrl}/`
};

export const personSchema = {
  "@type": "Person",
  "@id": founderId,
  name: "Sharon R. Deng",
  honorificSuffix: "MBA",
  url: `${siteUrl}/about/sharon-deng/`
};