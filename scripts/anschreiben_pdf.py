"""Anschreiben (cover letter) Markdown -> A4 PDF with Maria's own letterhead.

    python scripts/anschreiben_pdf.py bewerbungen/<slug>/anschreiben.md

Sender data comes from bewerbungen/profil.json (gitignored). Without it the example file is used and the PDF
is marked MUSTER (never send that one). Reuses the Swiss letter layout of scripts/swiss_docs.py.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from swiss_docs import md_to_pdf  # noqa: E402


def main(md_path: str) -> Path:
    real = ROOT / "bewerbungen" / "profil.json"
    src = real if real.exists() else ROOT / "bewerbungen" / "profil.example.json"
    p = json.loads(src.read_text())
    head = {k: p.get(k, "") for k in ("name", "street", "house_num", "pcode", "city", "email", "phone", "website")}
    md = Path(md_path)
    return md_to_pdf(md.read_text(), md.with_suffix(".pdf"), head, sample=not real.exists(), title=f"Bewerbung {p.get('name', '')}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(main(sys.argv[1]))
