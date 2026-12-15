---
description: Swiss offer (Offerte) + short order confirmation (Auftragsbestätigung) for a client, in the client's language (de-CH, fr-CH, it-CH), as Markdown and PDF
argument-hint: "[client name] [amount in CHF]"
---

# /offer $ARGUMENTS

Make a professional Swiss offer and a short, clear order confirmation for **$ARGUMENTS**.
Answer Maria in Greek, short. Nothing is sent to anyone: the files are drafts for Maria.

## 1. Inputs
- The last number in the arguments is the amount in CHF (accept `4900`, `4'900`, `4900.-`, `4900.50`);
  everything before it is the client name. If one of them is missing, ask Maria and stop.
- Sender data: `clients/agency.json`. If it is missing, use `clients/agency.example.json`, say so, and the
  PDFs come out marked MUSTER (never send those).
- Client data: look for the company in `clients/swiss-leads.csv` (language, contact, email, city, notes).
  Language: `language` column; else guess from the city (Romandie -> fr-CH, Ticino -> it-CH, else de-CH)
  and say which one you used. Address unknown: leave `[Adresse]` and tell Maria.
- Scope: what Maria wrote in the chat or the lead's notes. If nothing is known, use the package in
  `agency-site/src/lib/content.ts` whose price is closest to the amount, and list this as an assumption.
  Never invent facts about the client, deadlines they did not give, or results the work will bring.

## 2. Numbers and files
- `SLUG` = client name in lowercase ASCII with dashes; folder `clients/<SLUG>/` (gitignored, the repo is public).
- Offer number `O-<year>-<NNN>`: next free number over all `clients/*/offerte-*.md`.
- Dates in the client's language (de: 15. Dezember 2026, fr: 15 décembre 2026, it: 15 dicembre 2026),
  valid `offer_valid_days` (agency.json), amounts in Swiss style `CHF 4'900.00`.
- MWST: if `vat_registered` is true, show the price excl. MWST, the line `MWST 8.1 %` (rate from agency.json)
  and the total incl. MWST, plus the UID `CHE-xxx.xxx.xxx MWST`. If false, write the amount as final and add
  "Nicht mehrwertsteuerpflichtig." / "Non assujetti à la TVA." / "Non assoggettato all'IVA.".
- Swiss writing: never "ß" (always "ss"), quotes «…», "Freundliche Grüsse" / "Meilleures salutations" /
  "Cordiali saluti", formal address (Sie / vous / Lei).

## 3. Offer (`clients/<SLUG>/offerte-<NR>.md`)
Title: Offerte / Offre / Offerta. Structure (headings in the client's language):
1. Recipient address block, place and date, `# Offerte <NR>`, project line.
2. Two to three sentences: what the client needs and what we propose (their goal, in plain words).
3. `## Leistungen` - table `| Pos. | Leistung | Betrag CHF |` with the parts of the work; the sum equals
   the amount given. Then subtotal / MWST / total rows as above.
4. `## Ablauf und Termine` - 3-5 steps (Kick-off, Entwurf, Umsetzung, Test auf iPhone und Desktop, Go-live),
   durations as "ca. x Wochen ab Erhalt der Inhalte", no fixed dates unless Maria gave them.
5. `## Nicht enthalten` - hosting/domain fees, paid licences, texts/photos by the client, extra rounds.
6. `## Konditionen` - validity, payment (`deposit_percent` % at order, rest at go-live, `payment_days` days net),
   2 correction rounds included, extra work per hour (ask Maria for the rate if unknown, else leave `[Stundensatz]`).
7. Closing: one friendly sentence, the Cal.com link (`cal_url`) if set, "Freundliche Grüsse", owner, agency.

## 4. Order confirmation (`clients/<SLUG>/auftragsbestaetigung-<NR>.md`)
Title: Auftragsbestätigung / Confirmation de commande / Conferma d'ordine. One page, short numbered clauses:
1. Parteien (agency + client), 2. Gegenstand (refers to offer <NR> and its date), 3. Preis und Zahlung,
4. Termine und Mitwirkung (content, images with usage rights, feedback within 5 working days),
5. Abnahme (tested together; counts as accepted 10 days after go-live without written defects),
6. Nutzungsrechte (client gets the rights to use the result after full payment; we may show it as reference
   unless the client says no), 7. Drittkosten (hosting, domain, licences contracted by the client),
8. Datenschutz (both follow the Swiss nDSG; for AI automations that handle personal data we act as processor
   under Art. 9 DSG and use only providers the client approved), 9. Haftung (limited to the order value,
   except intent or gross negligence), 10. Recht und Gerichtsstand (Swiss law, `jurisdiction` from agency.json).
End with two signature lines: Ort, Datum / Unterschrift for both sides.

## 5. PDF and check
```bash
python3 scripts/swiss_docs.py pdf clients/<SLUG>/offerte-<NR>.md clients/<SLUG>/offerte-<NR>.pdf
python3 scripts/swiss_docs.py pdf clients/<SLUG>/auftragsbestaetigung-<NR>.md clients/<SLUG>/auftragsbestaetigung-<NR>.pdf
pdftoppm -r 70 -png clients/<SLUG>/offerte-<NR>.pdf /tmp/offer-check   # look at every page yourself
```
Check: amounts add up, language and spelling consistent, no "ß", no leftover `[...]` except the ones you
report to Maria, nothing cut off. Fix and re-render before showing.

## 6. Hand-over
Send Maria both PDFs (SendUserFile) and say in Greek: language used, total, assumptions, open `[...]` fields.
Add or update the lead in `clients/swiss-leads.csv` with `offer_amount_chf` and status `lead`; once Maria
says she sent it, set `status=offer_sent`, `offer_sent_date` and `last_contact_date` to that day
(this feeds `/followup`). Once, the first time: remind her that the clauses are a template and a Swiss
lawyer or the trustee should check them before the first real use.
