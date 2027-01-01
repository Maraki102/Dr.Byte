#!/usr/bin/env python3
"""Shared helpers for Swiss business documents (offers, order confirmations, invoices).

Free: reportlab only (Helvetica is built in). Used by swiss_invoice.py and /offer.

  python3 scripts/swiss_docs.py pdf <in.md> <out.pdf> [--agency clients/agency.json]

Renders a small Markdown subset (#/##/### headings, paragraphs, - lists, | tables |,
**bold**, *italic*, ---, and a page break line `<<<pagebreak>>>`) on an A4 letterhead.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENCY_FILE = ROOT / "clients" / "agency.json"
AGENCY_EXAMPLE = ROOT / "clients" / "agency.example.json"

MONTHS = {
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
           "September", "Oktober", "November", "Dezember"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
           "septembre", "octobre", "novembre", "décembre"],
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
           "settembre", "ottobre", "novembre", "dicembre"],
}


def lang2(locale: str | None) -> str:
    """'fr-CH' -> 'fr'; default 'de'."""
    code = (locale or "de").split("-")[0].lower()
    return code if code in MONTHS else "de"


def load_agency(path: str | Path | None = None) -> tuple[dict, bool]:
    """Return (agency data, is_sample). Falls back to the example file."""
    p = Path(path) if path else AGENCY_FILE
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8")), False
    return json.loads(AGENCY_EXAMPLE.read_text(encoding="utf-8")), True


def money(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def round_5rp(x) -> Decimal:
    """Swiss cash rounding to 5 Rappen."""
    return (Decimal(str(x)) * 20).quantize(Decimal("1"), rounding=ROUND_HALF_UP) / 20


def fmt_chf(x, currency: bool = False) -> str:
    """1234.5 -> 1'234.50 (Swiss style)."""
    v = money(x)
    sign = "-" if v < 0 else ""
    whole, frac = f"{abs(v):.2f}".split(".")
    whole = f"{int(whole):,}".replace(",", "'")
    s = f"{sign}{whole}.{frac}"
    return f"CHF {s}" if currency else s


def fmt_date(d: date | str, lang: str = "de") -> str:
    if isinstance(d, str):
        d = date.fromisoformat(d)
    lang = lang2(lang)
    m = MONTHS[lang][d.month - 1]
    return f"{d.day}. {m} {d.year}" if lang == "de" else f"{d.day} {m} {d.year}"


def address_lines(a: dict) -> list[str]:
    lines = [a.get("name", "")]
    if a.get("contact"):
        lines.append(a["contact"])
    street = " ".join(x for x in (a.get("street", ""), a.get("house_num", "")) if x)
    if street:
        lines.append(street)
    city = " ".join(x for x in (a.get("pcode", ""), a.get("city", "")) if x)
    if a.get("country", "CH") not in ("CH", ""):
        city = f"{a['country']}-{city}"
    lines.append(city)
    return [line for line in lines if line]


# --------------------------------------------------------------------------- PDF
def _rl():
    from reportlab.lib.units import mm
    from reportlab.lib.colors import HexColor
    return mm, HexColor


def draw_letterhead(c, agency: dict, sample: bool) -> None:
    """Agency name and contact line at the top of an A4 page (Swiss minimal style)."""
    mm, HexColor = _rl()
    c.setFillColor(HexColor("#111111"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(20 * mm, 277 * mm, agency.get("name", ""))
    c.setFont("Helvetica", 8)
    c.setFillColor(HexColor("#555555"))
    street = " ".join(x for x in (agency.get("street"), agency.get("house_num")) if x)
    line1 = " · ".join(x for x in (street, f"{agency.get('pcode', '')} {agency.get('city', '')}".strip()) if x)
    line2 = " · ".join(x for x in (agency.get("email"), agency.get("phone"), agency.get("website")) if x)
    c.drawString(20 * mm, 272 * mm, line1)
    c.drawString(20 * mm, 268 * mm, line2)
    if agency.get("uid"):
        uid = agency["uid"] + (" MWST" if agency.get("vat_registered") and "MWST" not in agency["uid"] else "")
        c.drawString(20 * mm, 264 * mm, uid)
    c.setStrokeColor(HexColor("#DA291C"))
    c.setLineWidth(1.2)
    c.line(20 * mm, 260 * mm, 30 * mm, 260 * mm)
    if sample:
        c.saveState()
        c.setFont("Helvetica-Bold", 60)
        c.setFillColor(HexColor("#DA291C"))
        c.setFillAlpha(0.08)
        c.translate(105 * mm, 160 * mm)
        c.rotate(30)
        c.drawCentredString(0, 0, "MUSTER")
        c.restoreState()


def _inline(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", text)
    return text


def md_to_pdf(md: str, out: str | Path, agency: dict, sample: bool = False, title: str = "") -> Path:
    """Render a Markdown subset to an A4 PDF with letterhead on the first page."""
    from reportlab.lib.enums import TA_RIGHT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)
    mm, HexColor = _rl()
    ink, grey, rule = HexColor("#111111"), HexColor("#555555"), HexColor("#D0D0D0")
    base = ParagraphStyle("base", fontName="Helvetica", fontSize=9.5, leading=13.5, textColor=ink)
    st = {
        "h1": ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=17, leading=21, spaceAfter=6),
        "h2": ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                             spaceBefore=10, spaceAfter=3),
        "h3": ParagraphStyle("h3", parent=base, fontName="Helvetica-Bold", fontSize=9.5, spaceBefore=6),
        "p": ParagraphStyle("p", parent=base, spaceAfter=5),
        "cell": ParagraphStyle("cell", parent=base, fontSize=9, leading=12),
        "cellr": ParagraphStyle("cellr", parent=base, fontSize=9, leading=12, alignment=TA_RIGHT),
        "small": ParagraphStyle("small", parent=base, fontSize=8, textColor=grey),
    }

    def is_num(s: str) -> bool:
        return bool(re.fullmatch(r"[-+]?(CHF\s*)?[\d'’.,]+(\s*%)?|\*\*.*\d.*\*\*", s.strip()))

    flow, lines, i = [], md.splitlines(), 0
    para: list[str] = []

    def flush():
        if para:
            # keep single line breaks (address blocks, sign-off)
            flow.append(Paragraph("<br/>".join(_inline(x) for x in para), st["p"]))
            para.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            flush()
        elif s == "<<<pagebreak>>>":
            flush()
            flow.append(PageBreak())
        elif s.startswith("<!--"):
            while i < len(lines) and "-->" not in lines[i]:
                i += 1
        elif re.match(r"^-{3,}$", s):
            flush()
            t = Table([[""]], colWidths=[170 * mm], rowHeights=[2])
            t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 0.5, rule)]))
            flow += [Spacer(1, 4), t, Spacer(1, 4)]
        elif m := re.match(r"^(#{1,3})\s+(.*)", s):
            flush()
            flow.append(Paragraph(_inline(m.group(2)), st[f"h{len(m.group(1))}"]))
        elif s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [x.strip() for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", x) for x in cells):
                    rows.append(cells)
                i += 1
            i -= 1
            ncol = max(len(r) for r in rows)
            rows = [r + [""] * (ncol - len(r)) for r in rows]
            def cell(c, j, header):
                txt = _inline(c)
                return Paragraph(f"<b>{txt}</b>" if header and txt else txt,
                                 st["cellr"] if (j and (is_num(c) or (header and ncol > 1 and j == ncol - 1))) else st["cell"])
            data = [[cell(c, j, k == 0) for j, c in enumerate(r)] for k, r in enumerate(rows)]
            full = 170 * mm
            lens = [max(len(re.sub(r"\*", "", r[j])) for r in rows) for j in range(ncol)]
            wide = lens.index(max(lens))
            widths = [min(max(n * 1.9 * mm + 5 * mm, 12 * mm), 42 * mm) for n in lens]
            widths[wide] = full - (sum(widths) - widths[wide])
            t = Table(data, colWidths=widths, repeatRows=1)
            t.setStyle(TableStyle([
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("LINEBELOW", (0, 0), (-1, 0), 0.8, ink),
                ("LINEBELOW", (0, 1), (-1, -1), 0.3, rule),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
            ]))
            flow += [Spacer(1, 3), t, Spacer(1, 6)]
        elif re.match(r"^[-*]\s+", s):
            flush()
            items = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(ListItem(Paragraph(_inline(re.sub(r"^\s*[-*]\s+", "", lines[i])), st["p"]),
                                      leftIndent=10))
                i += 1
            i -= 1
            flow.append(ListFlowable(items, bulletType="bullet", start="–", leftIndent=10, bulletFontSize=9))
        elif s.startswith("_") and s.endswith("_") and len(s) > 2:
            flush()
            flow.append(Paragraph(_inline(s[1:-1]), st["small"]))
        else:
            para.append(s)
        i += 1
    flush()

    def first_page(c, doc):
        draw_letterhead(c, agency, sample)
        footer(c, doc)

    def footer(c, doc):
        c.setFont("Helvetica", 7.5)
        c.setFillColor(grey)
        c.drawString(20 * mm, 12 * mm, agency.get("name", ""))
        c.drawRightString(190 * mm, 12 * mm, str(doc.page))

    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm - 6, rightMargin=20 * mm - 6,
                            topMargin=45 * mm, bottomMargin=22 * mm, title=title or out.stem,
                            author=agency.get("name", ""))
    doc.build([KeepTogether([])] + flow, onFirstPage=first_page, onLaterPages=footer)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pdf", help="Markdown -> letterhead PDF")
    p.add_argument("md")
    p.add_argument("out")
    p.add_argument("--agency")
    a = ap.parse_args(argv)
    agency, sample = load_agency(a.agency)
    md = Path(a.md).read_text(encoding="utf-8")
    title = next((ln[2:].strip() for ln in md.splitlines() if ln.startswith("# ")), "")
    out = md_to_pdf(md, a.out, agency, sample, title)
    if sample:
        print("note: clients/agency.json missing - sample data used, PDF is marked MUSTER", file=sys.stderr)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
