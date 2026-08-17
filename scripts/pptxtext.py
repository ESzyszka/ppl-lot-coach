#!/usr/bin/env python3
"""Read text out of the LOT .ppsx presentations (Flight Planning Guide parts 1-3).
A .ppsx is a zip of PowerPoint XML, so no extra library is needed.

Examples
  python3 pptxtext.py --list
  python3 pptxtext.py "Flight Planning Guide part 1"
  python3 pptxtext.py "part 2" --slides 5-12
  python3 pptxtext.py "part 3" --grep "fuel"
"""
import argparse
import html
import re
import sys
import zipfile
from pathlib import Path

LOT = Path.home() / "Desktop/LOT"


def slide_text(data):
    xml = data.decode("utf-8", "ignore")
    parts = re.findall(r"<a:t>(.*?)</a:t>", xml, re.S)
    lines, buf = [], ""
    for p in parts:
        t = html.unescape(re.sub(r"<[^>]+>", "", p))
        buf += t
        if t.endswith((".", ":", "?", "!")) or len(buf) > 90:
            lines.append(buf.strip())
            buf = ""
    if buf.strip():
        lines.append(buf.strip())
    return [l for l in lines if l]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="file name or a fragment of it")
    ap.add_argument("--slides", help="e.g. 4  |  5-12  |  1,3,7-9 (default: all)")
    ap.add_argument("--grep", help="print only slides matching this regex (case-insensitive)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    shows = sorted(LOT.glob("*.pps*")) + sorted(LOT.glob("*.ppt*"))
    if a.list or not a.file:
        for s in shows:
            print(s.name)
        return
    hits = [s for s in shows if a.file.lower() in s.name.lower()]
    if not hits:
        sys.exit(f"no presentation in {LOT} matching {a.file!r} (try --list)")
    path = hits[0]

    want = None
    if a.slides:
        want = set()
        for part in a.slides.split(","):
            if "-" in part:
                lo, hi = part.split("-")
                want.update(range(int(lo), int(hi) + 1))
            else:
                want.add(int(part))

    with zipfile.ZipFile(path) as z:
        names = sorted((n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                       key=lambda n: int(re.search(r"(\d+)", n).group(1)))
        print(f"# {path.name} — {len(names)} slides")
        for n in names:
            num = int(re.search(r"(\d+)", n).group(1))
            if want and num not in want:
                continue
            lines = slide_text(z.read(n))
            body = "\n".join(lines)
            if a.grep and not re.search(a.grep, body, re.I):
                continue
            print(f"\n----- slide {num} -----")
            print(body)


if __name__ == "__main__":
    main()
