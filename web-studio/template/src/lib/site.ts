// One place for the site's identity, language and SEO defaults.
// For a Swiss client set locale "de-CH" (or "fr-CH" / "it-CH") and currency "CHF".
export const site = {
  name: "Studio Vorlage",
  description:
    "Schnelle, mobile-first Website-Vorlage mit Next.js, Tailwind CSS und shadcn/ui.",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  locale: "de-CH",
  ogLocale: "de_CH",
  currency: "CHF",
} as const;
