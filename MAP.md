# MAP.md – which file controls what (read this FIRST, then open only what you must change)

The whole shop is ONE file: `site/index.html` (customer view). `source/index.html` = same shop + admin for the
Claude Artifact. Edit both the same way (`diff` should show only the admin parts). Find parts with Grep, never read all.

| Thing | Where in `site/index.html` (grep this) |
|---|---|
| Styles (colours, layout) | `<style>` from line ~11 |
| Header, burger, account + cart buttons | `<header>` ~437 (`#acctBtn`, `#cartBtn`) |
| Hero carousel / showroom video | `data-i18n="h1p"` ~464, `site/hero.*` |
| Footer, legal + company data | `<footer id="kontakt">` ~558; `renderLegalFoot`, `renderCoFoot` |
| Cart drawer + checkout steps | `#cartDrawer` ~593; `addToCart`, `renderCart`, `totals` |
| Product grid, search, modal | `renderStore`; photos `site/img/` |
| Texts / languages | `data-i18n` keys + `t()` / `tr()` |
| Customer accounts (Supabase) | `sb=window.supabase.createClient` ~1173; `renderAcct`, `renderAcctBtn`; SQL: `supabase-setup.sql` |
| Private or business mode, VAT, discount | `renderMode`, `totals` |
| Reviews, bar gallery | `renderProof`; admin tab `renderAdminR` |
| Social links, WhatsApp | `renderSocial` |
| Admin area (source only) | `renderAdmin` ~1028 |
| Logos, QR, palette | `brand/`, `site/logo-*.png` |

Not here: Dr. Byte (main branch), Academy (own repo). New websites/e-shops: stack in `CLAUDE.md`.
Rule: for any fix, read this map, then open ONLY that part. Update it when things move (max 30 lines).
