#!/usr/bin/env python3
"""Swiss invoice (Rechnung / Facture / Fattura) as A4 PDF with QR-bill payment part.

Free tools only: reportlab (layout) + qrbill (Swiss QR-bill data and validation, SIX standard).
  pip install "qrbill==1.3.1"

  python3 scripts/swiss_invoice.py <invoice.json> [-o out.pdf] [--agency clients/agency.json]
  python3 scripts/swiss_invoice.py --demo [-o out.pdf] [--lang de|fr|it]

invoice.json:
{
  "number": "2026-001", "date": "2026-12-15", "language": "de-CH",
  "period": "Dezember 2026",                    (optional: date/period of service, MWST rule)
  "project": "Website Muster AG",                (optional)
  "client": {"name": "Muster AG", "contact": "Anna Beispiel", "street": "Bahnhofstrasse",
             "house_num": "1", "pcode": "3000", "city": "Bern", "country": "CH"},
  "items": [{"text": "Webdesign Paket Business", "qty": 1, "unit": "Pauschal", "price": 4900}],
  "discount_percent": 0, "note": "", "reference": "auto"
}
Sender data (name, address, UID, MWST status and rate, IBAN) come from clients/agency.json.
With a QR-IBAN the reference is a QR reference (QRR), otherwise a creditor reference (SCOR, RF..).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from swiss_docs import (ROOT, address_lines, draw_letterhead, fmt_chf, fmt_date, lang2,  # noqa: E402
                        load_agency, money, round_5rp)

T = {
    "de": {"invoice": "Rechnung", "date": "Rechnungsdatum", "period": "Leistungszeitraum",
           "due": "Zahlbar bis", "project": "Projekt", "ref": "Referenz", "pos": "Pos.",
           "desc": "Beschreibung", "qty": "Menge", "unit": "Einheit", "price": "Preis CHF",
           "total": "Total CHF", "subtotal": "Zwischentotal", "discount": "Rabatt",
           "vat": "MWST", "on": "auf", "rounding": "Rundung", "grand": "Rechnungsbetrag",
           "no_vat": "Nicht mehrwertsteuerpflichtig.",
           "pay": "Zahlbar innert {d} Tagen netto mit dem QR-Einzahlungsschein unten. Vielen Dank für den Auftrag.",
           "client_no": "Kunde"},
    "fr": {"invoice": "Facture", "date": "Date de facture", "period": "Période de prestation",
           "due": "Payable jusqu'au", "project": "Projet", "ref": "Référence", "pos": "Pos.",
           "desc": "Description", "qty": "Quantité", "unit": "Unité", "price": "Prix CHF",
           "total": "Total CHF", "subtotal": "Sous-total", "discount": "Rabais",
           "vat": "TVA", "on": "sur", "rounding": "Arrondi", "grand": "Montant de la facture",
           "no_vat": "Non assujetti à la TVA.",
           "pay": "Payable dans les {d} jours net avec le bulletin de versement QR ci-dessous. Merci pour votre confiance.",
           "client_no": "Client"},
    "it": {"invoice": "Fattura", "date": "Data fattura", "period": "Periodo della prestazione",
           "due": "Pagabile entro il", "project": "Progetto", "ref": "Riferimento", "pos": "Pos.",
           "desc": "Descrizione", "qty": "Quantità", "unit": "Unità", "price": "Prezzo CHF",
           "total": "Totale CHF", "subtotal": "Subtotale", "discount": "Sconto",
           "vat": "IVA", "on": "su", "rounding": "Arrotondamento", "grand": "Importo fattura",
           "no_vat": "Non assoggettato all'IVA.",
           "pay": "Pagabile entro {d} giorni netto con la polizza di versamento QR qui sotto. Grazie per l'incarico.",
           "client_no": "Cliente"},
}


# ------------------------------------------------------------------ references
def is_qr_iban(iban: str) -> bool:
    iid = int(re.sub(r"\s", "", iban)[4:9])
    return 30000 <= iid <= 31999


def qrr_reference(number: str) -> str:
    """27-digit QR reference from the digits of an invoice number (mod 10 recursive)."""
    from stdnum.ch import esr
    digits = re.sub(r"\D", "", number)[-26:].zfill(26)
    return digits + esr.calc_check_digit(digits)


def scor_reference(number: str) -> str:
    """ISO 11649 creditor reference RFxx... from an invoice number."""
    body = re.sub(r"[^0-9A-Za-z]", "", number).upper()[:21] or "0"
    num = "".join(str(int(ch, 36)) for ch in body + "RF00")
    return f"RF{98 - int(num) % 97:02d}{body}"


# ------------------------------------------------------------------ totals
def compute(inv: dict, agency: dict) -> dict:
    lines, subtotal = [], Decimal(0)
    for n, it in enumerate(inv["items"], 1):
        qty = Decimal(str(it.get("qty", 1)))
        price = money(it["price"])
        total = money(qty * price)
        subtotal += total
        lines.append({"pos": n, "text": it["text"], "qty": qty, "unit": it.get("unit", ""),
                      "price": price, "total": total, "rate": it.get("vat_rate")})
    disc_pct = Decimal(str(inv.get("discount_percent", 0) or 0))
    discount = money(subtotal * disc_pct / 100)
    net = subtotal - discount
    vat = []
    if agency.get("vat_registered"):
        default = Decimal(str(agency.get("vat_rate", 8.1)))
        by_rate: dict[Decimal, Decimal] = {}
        for ln in lines:
            r = Decimal(str(ln["rate"])) if ln["rate"] is not None else default
            share = ln["total"] - (money(ln["total"] * disc_pct / 100) if disc_pct else 0)
            by_rate[r] = by_rate.get(r, Decimal(0)) + share
        vat = [(r, money(b), money(b * r / 100)) for r, b in sorted(by_rate.items()) if r]
    gross = net + sum((v for _, _, v in vat), Decimal(0))
    grand = round_5rp(gross)
    return {"lines": lines, "subtotal": money(subtotal), "discount": discount, "disc_pct": disc_pct,
            "net": money(net), "vat": vat, "rounding": money(grand - gross), "grand": money(grand)}


# ------------------------------------------------------------------ QR bill
def build_bill(inv: dict, agency: dict, amount: Decimal, lang: str):
    try:
        from qrbill import QRBill
    except ImportError:
        sys.exit('qrbill is missing: pip install "qrbill==1.3.1"')
    iban = re.sub(r"\s", "", agency["iban"])
    ref = inv.get("reference", "auto")
    if ref in (None, "", "auto"):
        ref = qrr_reference(inv["number"]) if is_qr_iban(iban) else scor_reference(inv["number"])
    elif ref == "none":
        ref = None
    creditor = {k: agency.get(k, "") for k in ("name", "street", "house_num", "pcode", "city", "country")}
    c = inv["client"]
    debtor = {k: c.get(k, "") for k in ("name", "street", "house_num", "pcode", "city", "country")}
    debtor["country"] = debtor["country"] or "CH"
    info = f"{T[lang]['invoice']} {inv['number']}"
    return QRBill(account=iban, creditor=creditor, debtor=debtor, amount=f"{amount:.2f}",
                  currency="CHF", reference_number=ref, additional_information=info,
                  language=lang)


def draw_qr_bill(c, bill) -> None:
    """Receipt + payment part in the bottom 105 mm of an A4 page (layout per SIX QR-bill guidelines)."""
    from qrbill.bill import format_ref_number
    from reportlab.lib.colors import black, white
    from reportlab.lib.units import mm
    from stdnum import iban as std_iban
    import qrcode

    L = bill.label
    acct = std_iban.format(bill.account)
    cred = list(bill.creditor.as_paragraph())
    debt = list(bill.debtor.as_paragraph()) if bill.debtor else []
    ref = format_ref_number(bill)
    amount = fmt_chf(bill.amount).replace("'", " ")  # QR-bill: space as thousands separator

    # separation lines (plain paper)
    c.setFillColor(black)
    c.setStrokeColor(black)
    c.setLineWidth(0.3)
    c.setDash(2, 2)
    c.line(0, 105 * mm, 210 * mm, 105 * mm)
    c.line(62 * mm, 0, 62 * mm, 105 * mm)
    c.setDash()
    c.setFont("Helvetica", 7)
    c.drawCentredString(105 * mm, 106.5 * mm, L("Separate before paying in"))

    def block(x, y, items, head, body, lh):
        for title, values in items:
            if not values:
                continue
            c.setFont("Helvetica-Bold", head)
            c.drawString(x, y, title)
            y -= lh
            c.setFont("Helvetica", body)
            for v in values:
                c.drawString(x, y, v)
                y -= lh
            y -= lh * 0.6
        return y

    # receipt
    x0 = 5 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x0, 105 * mm - 5 * mm - 11, L("Receipt"))
    block(x0, 105 * mm - 12 * mm - 6, [
        (L("Account / Payable to"), [acct] + cred),
        (L("Reference"), [ref] if ref else []),
        (L("Payable by"), debt),
    ], 6, 8, 9)
    c.setFont("Helvetica-Bold", 6)
    c.drawString(x0, 105 * mm - 68 * mm - 6, L("Currency"))
    c.drawString(x0 + 12 * mm, 105 * mm - 68 * mm - 6, L("Amount"))
    c.setFont("Helvetica", 8)
    c.drawString(x0, 105 * mm - 68 * mm - 16, bill.currency)
    c.drawString(x0 + 12 * mm, 105 * mm - 68 * mm - 16, amount)
    c.setFont("Helvetica-Bold", 6)
    c.drawRightString(57 * mm, 105 * mm - 82 * mm - 6, L("Acceptance point"))

    # payment part
    x1 = 67 * mm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x1, 105 * mm - 5 * mm - 11, L("Payment part"))
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    qr.add_data(bill.qr_data())
    qr.make(fit=True)
    matrix = qr.get_matrix()
    n, size = len(matrix), 46 * mm
    cell = size / n
    qx, qy = x1, 105 * mm - 17 * mm - size
    c.setFillColor(black)
    for r, row in enumerate(matrix):
        for col, on in enumerate(row):
            if on:
                c.rect(qx + col * cell, qy + size - (r + 1) * cell, cell + 0.05, cell + 0.05, stroke=0, fill=1)
    # Swiss cross 7x7 mm in the centre
    cx, cy, s = qx + size / 2, qy + size / 2, 7 * mm
    c.setFillColor(white)
    c.rect(cx - s / 2, cy - s / 2, s, s, stroke=0, fill=1)
    b = s * 0.86
    c.setFillColor(black)
    c.rect(cx - b / 2, cy - b / 2, b, b, stroke=0, fill=1)
    c.setFillColor(white)
    arm_l, arm_w = b * 0.62, b * 0.19
    c.rect(cx - arm_w / 2, cy - arm_l / 2, arm_w, arm_l, stroke=0, fill=1)
    c.rect(cx - arm_l / 2, cy - arm_w / 2, arm_l, arm_w, stroke=0, fill=1)
    c.setFillColor(black)

    c.setFont("Helvetica-Bold", 8)
    c.drawString(x1, 105 * mm - 68 * mm - 8, L("Currency"))
    c.drawString(x1 + 14 * mm, 105 * mm - 68 * mm - 8, L("Amount"))
    c.setFont("Helvetica", 10)
    c.drawString(x1, 105 * mm - 68 * mm - 20, bill.currency)
    c.drawString(x1 + 14 * mm, 105 * mm - 68 * mm - 20, amount)

    block(118 * mm, 105 * mm - 5 * mm - 8, [
        (L("Account / Payable to"), [acct] + cred),
        (L("Reference"), [ref] if ref else []),
        (L("Additional information"), [bill.additional_information] if bill.additional_information else []),
        (L("Payable by"), debt),
    ], 8, 10, 11)


# ------------------------------------------------------------------ invoice
def render(inv: dict, agency: dict, out: Path, sample: bool = False) -> Path:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, Table, TableStyle

    lang = lang2(inv.get("language"))
    t = T[lang]
    tot = compute(inv, agency)
    bill = build_bill(inv, agency, tot["grand"], lang)  # validates IBAN, addresses, amount
    inv_date = date.fromisoformat(inv.get("date") or date.today().isoformat())
    due = inv_date + timedelta(days=int(agency.get("payment_days", 30)))

    out.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(out), pagesize=A4)
    c.setTitle(f"{t['invoice']} {inv['number']}")
    c.setAuthor(agency.get("name", ""))
    draw_letterhead(c, agency, sample)
    ink, grey, rule = HexColor("#111111"), HexColor("#555555"), HexColor("#D0D0D0")

    # recipient (Swiss window envelope, window on the right)
    c.setFillColor(ink)
    c.setFont("Helvetica", 10)
    y = 297 * mm - 50 * mm
    for ln in address_lines(inv["client"]):
        c.drawString(118 * mm, y, ln)
        y -= 12.5

    c.setFont("Helvetica", 9.5)
    c.drawString(20 * mm, 212 * mm, f"{agency.get('city', '')}, {fmt_date(inv_date, lang)}")
    c.setFont("Helvetica-Bold", 17)
    c.drawString(20 * mm, 200 * mm, f"{t['invoice']} {inv['number']}")

    meta = [(t["date"], fmt_date(inv_date, lang)), (t["due"], fmt_date(due, lang))]
    if inv.get("period"):
        meta.insert(1, (t["period"], inv["period"]))
    if inv.get("project"):
        meta.append((t["project"], inv["project"]))
    y = 192 * mm
    for k, v in meta:
        c.setFont("Helvetica", 8.5)
        c.setFillColor(grey)
        c.drawString(20 * mm, y, k)
        c.setFillColor(ink)
        c.drawString(58 * mm, y, v)
        y -= 11

    def q(d: Decimal) -> str:
        s = f"{d.normalize():f}"
        return s.replace(".", "," if lang != "de" else ".")

    cell_style = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=10.5)
    rows = [[t["pos"], t["desc"], t["qty"], t["unit"], t["price"], t["total"]]]
    for ln in tot["lines"]:
        desc = Paragraph(ln["text"].replace("&", "&amp;").replace("<", "&lt;"), cell_style)
        rows.append([str(ln["pos"]), desc, q(ln["qty"]), ln["unit"], fmt_chf(ln["price"]), fmt_chf(ln["total"])])
    sums = [["", t["subtotal"], "", "", "", fmt_chf(tot["subtotal"])]]
    if tot["discount"]:
        sums.append(["", f"{t['discount']} {q(tot['disc_pct'])}%", "", "", "", fmt_chf(-tot["discount"])])
    for rate, basis, amount in tot["vat"]:
        sums.append(["", f"{t['vat']} {q(rate)}% {t['on']} {fmt_chf(basis)}", "", "", "", fmt_chf(amount)])
    if tot["rounding"]:
        sums.append(["", t["rounding"], "", "", "", fmt_chf(tot["rounding"])])
    sums.append(["", t["grand"], "", "", "CHF", fmt_chf(tot["grand"])])
    data = rows + sums
    nrows, nsum = len(rows), len(sums)
    table = Table(data, colWidths=[10 * mm, 82 * mm, 14 * mm, 18 * mm, 22 * mm, 24 * mm])
    table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), "Helvetica", 8.5),
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5),
        ("FONT", (0, -1), (-1, -1), "Helvetica-Bold", 10),
        ("ALIGN", (2, 0), (2, -1), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (4, 0), (5, -1), "RIGHT"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.8, ink),
        ("LINEBELOW", (0, 1), (-1, nrows - 1), 0.3, rule),
        ("LINEABOVE", (0, -1), (-1, -1), 0.8, ink),
        ("SPAN", (1, nrows), (4, nrows)),
        *[("SPAN", (1, nrows + k), (3, nrows + k)) for k in range(1, nsum)],
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    _, h = table.wrapOn(c, 170 * mm, 200 * mm)
    top = y - 6 * mm
    table.drawOn(c, 20 * mm, top - h)
    y = top - h - 8 * mm

    c.setFont("Helvetica", 8.5)
    c.setFillColor(ink)
    notes = []
    if not agency.get("vat_registered"):
        notes.append(t["no_vat"])
    if inv.get("note"):
        notes.append(inv["note"])
    notes.append(t["pay"].format(d=agency.get("payment_days", 30)))
    for note in notes:
        for chunk in _wrap(note, 105):
            c.drawString(20 * mm, y, chunk)
            y -= 11
    if agency.get("bank"):
        c.setFillColor(grey)
        c.drawString(20 * mm, y - 2, f"{agency['bank']} · IBAN {agency['iban']}")

    if y < 112 * mm:  # not enough room above the payment part -> own page
        c.showPage()
    draw_qr_bill(c, bill)
    c.showPage()
    c.save()
    return out


def _wrap(text: str, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + ([cur] if cur else [])


DEMO = {
    "number": "2026-001", "date": "2026-12-15", "language": "de-CH", "period": "Dezember 2026",
    "project": "Muster-Website",
    "client": {"name": "Muster AG", "contact": "Anna Beispiel", "street": "Bahnhofstrasse",
               "house_num": "1", "pcode": "3011", "city": "Bern", "country": "CH"},
    "items": [
        {"text": "Webdesign Paket «Business» (bis 6 Seiten, SEO, mobile-first)", "qty": 1,
         "unit": "Pauschal", "price": 4900},
        {"text": "KI-Automatisierung: Offertanfragen per E-Mail vorsortieren", "qty": 6,
         "unit": "Std.", "price": 140},
    ],
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("invoice", nargs="?", help="invoice JSON")
    ap.add_argument("-o", "--out")
    ap.add_argument("--agency", help="agency JSON (default clients/agency.json)")
    ap.add_argument("--demo", action="store_true", help="render a MUSTER invoice with sample data")
    ap.add_argument("--lang", help="override language (de, fr, it)")
    a = ap.parse_args(argv)
    if not a.invoice and not a.demo:
        ap.error("give an invoice JSON or --demo")
    inv = DEMO if a.demo else json.loads(Path(a.invoice).read_text(encoding="utf-8"))
    if a.lang:
        inv = {**inv, "language": a.lang}
    agency, sample = load_agency(a.agency)
    sample = sample or a.demo
    out = Path(a.out) if a.out else (
        ROOT / "clients" / "invoices" / f"rechnung-{inv['number']}.pdf" if a.demo
        else Path(a.invoice).with_suffix(".pdf"))
    try:
        render(inv, agency, out, sample)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if sample:
        print("note: sample data - PDF is marked MUSTER (fill clients/agency.json for real invoices)", file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
