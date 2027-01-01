# Agency site (de-CH)

Our own portfolio site: Web Design & KI-Automatisierung für KMU. Next.js + Tailwind + shadcn/ui,
Swiss design (grid, Inter / Inter Tight, black/white, one red accent; no Swiss cross - it is protected).

- Texts, prices, projects, legal data: `src/lib/content.ts` (all `[..]` are placeholders).
- Cal.com link: env `NEXT_PUBLIC_CAL_URL`; site URL: `NEXT_PUBLIC_SITE_URL` (see `.env.example`).
- Pages: `/`, `/datenschutz` (nDSG template), `/impressum`.
- No cookies, no tracking, fonts self-hosted.

Before go-live: fill every `[..]`, add real case studies (no invented ones), set the hosting provider in
the privacy policy and have it checked, then run the QA check for all three pages:
```bash
npm run build && npx next start -p 3124 &
for p in "" datenschutz impressum; do node ../web-studio/scripts/visual-check.mjs http://localhost:3124/$p ../web-studio/qa/agency-${p:-home} --lang de-CH; done
```
