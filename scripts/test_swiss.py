"""Tests for the Swiss agency tools: python3 -m unittest scripts/test_swiss.py"""
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import followup  # noqa: E402
import swiss_docs  # noqa: E402
import swiss_invoice as inv  # noqa: E402


class Format(unittest.TestCase):
    def test_chf(self):
        self.assertEqual(swiss_docs.fmt_chf(1234567.5), "1'234'567.50")
        self.assertEqual(swiss_docs.fmt_chf(-40), "-40.00")

    def test_5_rappen(self):
        self.assertEqual(swiss_docs.round_5rp(Decimal("5304.79")), Decimal("5304.80"))
        self.assertEqual(swiss_docs.round_5rp(Decimal("10.02")), Decimal("10.00"))

    def test_dates(self):
        self.assertEqual(swiss_docs.fmt_date("2026-03-05", "de-CH"), "5. März 2026")
        self.assertEqual(swiss_docs.fmt_date("2026-03-05", "fr-CH"), "5 mars 2026")


class References(unittest.TestCase):
    def test_qrr_valid(self):
        from stdnum.ch import esr
        ref = inv.qrr_reference("2026-001")
        self.assertEqual(len(ref), 27)
        self.assertTrue(esr.is_valid(ref))

    def test_scor_valid(self):
        from stdnum import iso11649
        self.assertTrue(iso11649.is_valid(inv.scor_reference("2026-001")))

    def test_qr_iban(self):
        self.assertTrue(inv.is_qr_iban("CH44 3199 9123 0008 8901 2"))
        self.assertFalse(inv.is_qr_iban("CH93 0076 2011 6238 5295 7"))


class Totals(unittest.TestCase):
    def test_vat(self):
        agency = {"vat_registered": True, "vat_rate": 8.1}
        t = inv.compute({"items": [{"text": "x", "qty": 2, "price": 100}]}, agency)
        self.assertEqual(t["vat"][0][2], Decimal("16.20"))
        self.assertEqual(t["grand"], Decimal("216.20"))

    def test_no_vat(self):
        t = inv.compute({"items": [{"text": "x", "qty": 1, "price": 99.99}]}, {"vat_registered": False})
        self.assertEqual(t["vat"], [])
        self.assertEqual(t["grand"], Decimal("100.00"))
        self.assertEqual(t["rounding"], Decimal("0.01"))

    def test_invoice_pdf(self):
        agency, _ = swiss_docs.load_agency(swiss_docs.AGENCY_EXAMPLE)
        with tempfile.TemporaryDirectory() as d:
            for lang in ("de-CH", "fr-CH", "it-CH"):
                out = inv.render({**inv.DEMO, "language": lang}, agency, Path(d) / f"{lang}.pdf", True)
                self.assertGreater(out.stat().st_size, 5000)


class FollowUp(unittest.TestCase):
    def test_due(self):
        rows = followup.read(swiss_docs.ROOT / "clients" / "swiss-leads.example.csv")
        due = followup.due(rows, date(2026, 12, 15))
        self.assertEqual([r["id"] for r in due], ["L001"])
        self.assertEqual(followup.due(rows, date(2026, 12, 18))[-1]["id"], "L002")

    def test_max_reminders(self):
        row = {"id": "x", "status": "offer_sent", "offer_sent_date": "2026-01-01",
               "last_contact_date": "2026-01-01", "followups_sent": "2"}
        self.assertEqual(followup.due([row], date(2026, 2, 1)), [])


class Markdown(unittest.TestCase):
    def test_md_pdf(self):
        agency, _ = swiss_docs.load_agency(swiss_docs.AGENCY_EXAMPLE)
        md = "# Offerte\n\nA\nB\n\n| Pos. | Leistung | CHF |\n|---|---|---|\n| 1 | Web | 1'000.00 |\n\n- eins\n"
        with tempfile.TemporaryDirectory() as d:
            out = swiss_docs.md_to_pdf(md, Path(d) / "o.pdf", agency, True)
            self.assertTrue(out.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
