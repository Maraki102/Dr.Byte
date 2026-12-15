---
description: Find leads with an offer sent 4+ days ago and no answer, and draft a kind, no-pressure reminder in each client's language
argument-hint: "[days, default 4]"
---

# /followup $ARGUMENTS

Answer Maria in Greek, short. Nothing is sent: you only write drafts; Maria sends them herself.

1. If `clients/swiss-leads.csv` does not exist, tell Maria (copy from `clients/swiss-leads.example.csv`
   or upload her file) and stop.
2. `python3 scripts/followup.py due --days ${ARGUMENTS:-4}` -> list of due leads (status `offer_sent`,
   last contact 4+ days ago, fewer than 2 reminders). If the list is empty, say so and stop.
3. For each lead write one email in its `language` (de-CH, fr-CH or it-CH; unknown -> de-CH and say so):
   - Subject: short and neutral, with the offer, e.g. "Ihre Offerte für die neue Website" /
     "Votre offre pour le nouveau site" / "La sua offerta per il nuovo sito".
   - Body max 90 words, formal address (Sie / vous / Lei) with the contact's name
     ("Guten Tag Frau …" / "Bonjour Madame …" / "Buongiorno Signora …"; no name -> "Guten Tag" etc.).
   - Refer to the offer and the day it was sent; offer to answer questions or adjust the scope;
     suggest a short call with the Cal.com link from `clients/agency.json` (`cal_url`) if it is set.
   - Give an easy way out ("Falls das Projekt im Moment nicht passt, ist das völlig in Ordnung -
     ein kurzes Wort genügt mir."). Reminder #2 is even shorter and says it is the last one.
   - Never: fake urgency or deadlines, invented discounts, guilt, "just checking in" filler, "ß".
   - Close with "Freundliche Grüsse" / "Meilleures salutations" / "Cordiali saluti", owner and agency.
4. Save all drafts in `clients/followups/<today>.md` (one section per lead: id, company, email, subject,
   body) and show them to Maria in the chat, each ready to copy.
5. When Maria says a reminder was sent: `python3 scripts/followup.py mark <id>` (raises the count and the
   last contact date). If a client answered, set its `status` to `replied`, `won`, `lost` or `paused`.
