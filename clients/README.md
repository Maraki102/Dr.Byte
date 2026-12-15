# clients/

The repository is **public**, so real client data never goes into git (see `.gitignore`).
Only the `*.example.*` files and this README are committed.

| File | What |
|---|---|
| `agency.json` | our sender data (name, address, UID/MWST, IBAN, Cal.com) - copy from `agency.example.json` |
| `swiss-leads.csv` | leads and sent offers - copy from `swiss-leads.example.csv` |
| `<client-slug>/` | offers, order confirmations, invoices (Markdown, JSON, PDF) |
| `followups/` | follow-up drafts per day |

`swiss-leads.csv` columns: `language` = de-CH / fr-CH / it-CH; `status` = `lead`, `offer_sent`,
`replied`, `won`, `lost`, `paused`; dates ISO `YYYY-MM-DD`.

The cloud container is wiped after a session: keep the real files somewhere private
(e.g. a private repository or Google Drive) and upload them at the start of a session.
