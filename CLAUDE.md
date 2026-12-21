# Project rules – Clement's Bar Shop

Swiss bar-equipment e-shop (bar tools, glasses, shakers; private and business customers) for Sergio Clemente
Potenza's bar. This project lives ONLY on the orphan branch `clements-shop` of the repo `maraki102/dr.byte`
(no shared history with Dr. Byte). Start a session on this branch; commit and push only to `clements-shop`.
Dr. Byte (main branch of the same repo) and Clement's Bar Academy (repo `Clements-Bar-Academy/academy`) are
separate projects with their own sessions; do not mix them in here.

## Where things live
- `site/index.html` – the finished static website (customer view). Hosting: publish directory `site`, no build.
- `source/index.html` – the same shop with the admin area, as published to the Claude Artifact
  https://claude.ai/artifact/CYV65gy9Fiwih5s3krZi3L (latest version 38). Keep both files in step.
- `supabase-setup.sql` – customer accounts (profiles, private/company, UID, b2b approval); run by Maria in her
  Supabase SQL editor.
- `brand/` – logos, QR code (bit.ly/3VANtsy), palette, design drafts, logo concepts v2 (Bar & Gastro).
- Shop texts are in German (Swiss spelling, no ß) plus the other shop languages.

## Working with the owner (Maria)
- Always answer in Greek, short and plain, unless she asks for another language.
- Ask before any paid credits or paid API calls. Never publish, post or change any account without an explicit
  request; push only after her yes.
- Never ask for secrets or tokens in chat; she enters them herself in the environment settings.
- No fake reviews, ratings, numbers or fake urgency (UWG/EU). AI images are labelled; no brand labels on bottles.
- Do not touch Pinterest (it belongs to Temaro). Sergio's private data stays private. No model names in commits.

## Status (16.12.2026) – read this first in a new session
Done
- Black & Gold design: hero carousel and short showroom video, category icon bar, real Clement's QR logo header.
- Products incl. Parisienne Shaker 650 ml with second photo (dimensions); product modal with gallery.
- Customer accounts (register/login via Supabase), private | business bar, prices excl. VAT for companies with
  company discount, VAT note, WhatsApp, Instagram/Facebook links in the admin.
- Product search, shareable product links `#produkt/<slug>` and buy links `#kaufen/<slug>` (for Instagram/WhatsApp),
  reviews and bar photo gallery with an admin tab "Bewertungen & Fotos" (hidden for customers while empty).
- Payment options shown in the shop texts: TWINT, PayPal, card (Stripe) – not connected to live accounts.
- Seminar/Abo proposal for Sergio (Italian): https://claude.ai/artifact/EtAVHgfmaXDKfdu1cNAzyp (private; Maria
  shares it with Share).

Next steps (confirm the order with Maria)
1. Hosting and domain: choose host (e.g. Netlify, publish dir `site`), connect the domain, set `co.site` in the admin.
2. Check that `supabase-setup.sql` has been run in her Supabase project and that login works on the hosted site.
3. Connect real payments (TWINT/PayPal/Stripe or one provider) – keys only in her environment, never in git.
4. Real product list, prices and photos from Sergio; legal pages (Impressum, AGB, Datenschutz) checked.
5. Sergio's answer on the Seminar/Abo proposal.

## Working method (token-saving)
- Read `MAP.md` FIRST; then open ONLY the file/part that needs the change (Grep for the function, do not read all of `index.html`).
- Never open images in the chat to check them; use file sizes, scripts or a gallery page for Maria.

## Standard for NEW websites and e-shops (100% free stack, no monthly fees)
This shop itself stays a single static file. Anything NEW (company sites, e-shops) is built like this:
- Next.js + Tailwind CSS + `shadcn/ui`; premium look from the FREE components of Magic UI and Aceternity UI
  (copy-paste components only; skip anything marked Pro/paid). Pin exact versions, new packages at least 14 days old.
- Database, login, files: Supabase (RLS on every table; secret key only on the server, never `NEXT_PUBLIC_*`).
- Payments (e-shops): Stripe Checkout, no monthly subscription, only per-payment fees. Enable TWINT (CHF, Switzerland)
  plus card in Checkout. Test mode first; live keys are entered by Maria in the environment, never in chat or git.
  Check the current Stripe fees and TWINT availability in her Stripe dashboard before going live.
- Hosting: Netlify or Vercel free tier. Mobile-first (390 px), touch targets 44 px, Playwright check at 390x844 and 1440x900.
- Shop rules still apply: Swiss legal pages (Impressum, AGB, Datenschutz), prices incl./excl. VAT, no fake reviews or urgency.
