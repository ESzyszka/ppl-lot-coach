#!/usr/bin/env python3
"""Read text out of any LOT training PDF (poppler/pdftotext is NOT installed on this Mac,
so the Read tool cannot open these PDFs directly — use this instead).

Examples
  python3 pdftext.py "SOP P2008" --pages 20-26          # fuzzy filename match inside ~/Desktop/LOT
  python3 pdftext.py ppla.pdf --pages 261                # one page of the question bank
  python3 pdftext.py --list                              # show the LOT library with page counts
  python3 pdftext.py "QRH Medium Jet" --grep "STALL"     # find pages containing a term
"""
import argparse
import re
import sys
from pathlib import Path

LOT = Path.home() / "Desktop/LOT"


def resolve(pattern):
    pdfs = sorted(LOT.glob("*.pdf"))
    exact = [p for p in pdfs if p.name == pattern]
    if exact:
        return exact[0]
    hits = [p for p in pdfs if pattern.lower() in p.name.lower()]
    if not hits:
        sys.exit(f"no PDF in {LOT} matching {pattern!r} (try --list)")
    if len(hits) > 1:
        print(f"# {len(hits)} matches, using the first:", file=sys.stderr)
        for h in hits:
            print(f"#   {h.name}", file=sys.stderr)
    return hits[0]


def page_range(spec, npages):
    if not spec:
        return range(1, npages + 1)
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), min(int(b), npages) + 1))
        else:
            out.append(int(part))
    return [p for p in out if 1 <= p <= npages]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", nargs="?", help="file name or a fragment of it")
    ap.add_argument("--pages", help="e.g. 3  |  10-18  |  2,5,9-11 (default: all)")
    ap.add_argument("--grep", help="print only pages matching this regex (case-insensitive)")
    ap.add_argument("--list", action="store_true", help="list the LOT PDFs with page counts")
    a = ap.parse_args()

    from pypdf import PdfReader

    if a.list or not a.pdf:
        for p in sorted(LOT.glob("*.pdf")):
            try:
                n = len(PdfReader(str(p)).pages)
            except Exception as e:
                n = f"? ({e})"
            print(f"{n:>5}  {p.name}")
        return

    path = resolve(a.pdf)
    reader = PdfReader(str(path))
    print(f"# {path.name} — {len(reader.pages)} pages")
    for n in page_range(a.pages, len(reader.pages)):
        text = reader.pages[n - 1].extract_text() or ""
        if a.grep and not re.search(a.grep, text, re.I):
            continue
        print(f"\n----- page {n} -----")
        print(text.strip())


if __name__ == "__main__":
    main()
