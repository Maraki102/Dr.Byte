#!/usr/bin/env python3
"""Find leads that got an offer N+ days ago with no answer, and record sent follow-ups.

  python3 scripts/followup.py due  [--csv clients/swiss-leads.csv] [--days 4] [--max 2] [--today YYYY-MM-DD]
  python3 scripts/followup.py mark <lead id> [--today YYYY-MM-DD]     (after Maria sent the reminder)

A lead is due when status == offer_sent, the last contact (offer or last reminder) is at least
--days ago, and fewer than --max reminders were sent (no pressure: max 2 reminders, then pause).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "clients" / "swiss-leads.csv"
FIELDS = ["id", "company", "contact", "email", "language", "city", "offer_sent_date", "offer_amount_chf",
          "status", "last_contact_date", "followups_sent", "notes"]


def read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path: Path, rows: list[dict]) -> None:
    fields = list(rows[0].keys()) if rows else FIELDS
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def due(rows: list[dict], today: date, days: int = 4, max_followups: int = 2) -> list[dict]:
    out = []
    for r in rows:
        if r.get("status", "").strip().lower() != "offer_sent":
            continue
        last = r.get("last_contact_date") or r.get("offer_sent_date")
        if not last:
            continue
        waited = (today - date.fromisoformat(last.strip())).days
        sent = int(r.get("followups_sent") or 0)
        if waited >= days and sent < max_followups:
            out.append({**r, "days_waiting": waited, "followup_number": sent + 1,
                        "days_since_offer": (today - date.fromisoformat(r["offer_sent_date"].strip())).days
                        if r.get("offer_sent_date") else None})
    return sorted(out, key=lambda r: -r["days_waiting"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["due", "mark"])
    ap.add_argument("lead_id", nargs="?")
    ap.add_argument("--csv", default=str(CSV))
    ap.add_argument("--days", type=int, default=4)
    ap.add_argument("--max", type=int, default=2)
    ap.add_argument("--today", default=date.today().isoformat())
    a = ap.parse_args(argv)
    path, today = Path(a.csv), date.fromisoformat(a.today)
    if not path.exists():
        print(f"missing {path} - copy clients/swiss-leads.example.csv and fill it in", file=sys.stderr)
        return 2
    rows = read(path)
    if a.cmd == "due":
        print(json.dumps(due(rows, today, a.days, a.max), ensure_ascii=False, indent=2))
        return 0
    for r in rows:
        if r["id"] == a.lead_id:
            r["followups_sent"] = str(int(r.get("followups_sent") or 0) + 1)
            r["last_contact_date"] = today.isoformat()
            write(path, rows)
            print(f"{r['id']} {r['company']}: follow-up #{r['followups_sent']} recorded")
            return 0
    print(f"lead {a.lead_id} not found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
