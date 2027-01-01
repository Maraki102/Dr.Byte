# Web Studio

Agency-level websites and web apps, 100% free tools.

| Part | Tool |
|---|---|
| Stack | Next.js (App Router, TypeScript) + Tailwind CSS v4 + shadcn/ui |
| UI MCP | `shadcn` (`.mcp.json`) - browse/add registry components |
| QA MCP | `playwright` (`.mcp.json`, via `scripts/playwright_mcp.sh`) |
| QA script | `scripts/visual-check.mjs` - iPhone 15, iPhone SE, desktop 1440 |
| Hosting | Vercel (`npx vercel@69.2.0`) or Cloudflare Pages (`npx wrangler@4.173.1`), free tiers |

## New site
```bash
web-studio/scripts/new-site.sh <slug> [de-CH|fr-CH|it-CH|en]   # copies template/ to sites/<slug>/
cd web-studio/sites/<slug> && npm run dev
npx shadcn@latest add <component>                              # more UI parts
```
`src/lib/site.ts` = name, URL, language, currency. `src/lib/swiss.ts` = de-CH helpers
(`formatCHF` -> CHF 1'490.00, `formatDate`, `swissText`: ss instead of ß, «guillemets»).

## Check before delivery (mandatory)
```bash
cd web-studio/sites/<slug> && npm run build && npx next start -p 3123 &
node web-studio/scripts/visual-check.mjs http://localhost:3123 web-studio/qa/<slug> --lang de-CH
```
Fails on: horizontal scroll on mobile, broken images, console errors, failed requests,
missing title / description / viewport, wrong `lang`, "ß" on de-CH. Warns on: tap targets
under 24px, images without alt, missing og:title / canonical, not exactly one `<h1>`, load > 3 s.
Then look at every screenshot in `web-studio/qa/<slug>/` yourself.

## Live demo (only when Maria asks)
Tokens are network secrets in the environment settings (never in chat or git):
`VERCEL_TOKEN` for api.vercel.com, or a Cloudflare API token for api.cloudflare.com.
- Vercel preview link: `npx vercel@69.2.0 deploy --yes` (add `--prod` only on request)
- Cloudflare Pages: static sites only (`output: "export"` in `next.config.ts`), then
  `npx wrangler@4.173.1 pages deploy out --project-name <slug>`
