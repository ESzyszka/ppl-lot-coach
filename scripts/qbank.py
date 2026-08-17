#!/usr/bin/env python3
"""PPL(A) question-bank tool for the ppl-lot-coach skill.

Subcommands
  build   parse ~/Desktop/LOT/ppla.pdf  ->  study/questions.jsonl
  draw    pick questions to quiz (spaced-repetition ordering), answers shuffled
  log     append an attempt to study/attempts.jsonl
  stats   per-subject coverage and accuracy

Requires: pip3 install pypdf   (only for `build`)
"""
import argparse
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

LOT = Path.home() / "Desktop/LOT"
STUDY = LOT / "study"
BANK = STUDY / "questions.jsonl"
ATTEMPTS = STUDY / "attempts.jsonl"

FIELDS = ("q", "a1", "a2", "a3", "a4")

SUBJECTS = {
    "010": "Prawo lotnicze / Air Law",
    "020": "Ogólna wiedza o statku powietrznym / Aircraft General Knowledge",
    "030": "Osiągi i planowanie lotu / Flight Performance and Planning",
    "040": "Człowiek – możliwości i ograniczenia / Human Performance",
    "050": "Meteorologia / Meteorology",
    "060": "Nawigacja / Navigation",
    "070": "Procedury operacyjne / Operational Procedures",
    "080": "Zasady lotu / Principles of Flight",
    "090": "Łączność / Communications",
    "099": "Bezpieczeństwo lotów – mieszane / Flight Safety (mixed)",
    "100": "Przepisy krajowe – uzupełniające / National rules (supplementary)",
}

norm = lambda s: re.sub(r"\s+", " ", s).strip()


# --------------------------------------------------------------------------- build
def _col(y):
    """ppla.pdf pages are rotated 90°: the y coordinate identifies the table column."""
    if y < 100:
        return "lp"
    if y < 200:
        return "code"
    if y < 300:
        return "q"
    if y < 400:
        return "a1"
    if y < 500:
        return "a2"
    if y < 620:
        return "a3"
    return "a4"


def _confidence(clean, fields):
    answers_ok = all(len(fields[k]) > 2 for k in ("a1", "a2", "a3", "a4"))
    if not (clean and answers_ok and len(fields["q"]) > 12):
        return "check"
    return "high" if fields["q"].rstrip().endswith((":", "?")) else "medium"


def c_lp(y):
    return _col(y) == "lp"


def _strip_suffix(text, suffix):
    """drop `suffix` from the end of `text`, ignoring whitespace differences"""
    if not suffix:
        return text
    t = text.rstrip()
    stripped = re.sub(r"\s+", "", t)
    if not stripped.endswith(suffix):
        return text
    keep = len(stripped) - len(suffix)
    count, cut = 0, len(t)
    for i, ch in enumerate(t):
        if not ch.isspace():
            count += 1
            if count > keep:
                cut = i
                break
    return t[:cut].strip()


def _code_re(code):
    c = re.sub(r"\s+", "", code)
    m = re.match(r"PL(\d{3})-?(\d{4})", c)
    return None if not m else re.compile(r"PL\s?" + m.group(1) + r"\s?-\s?" + m.group(2))


class _Strip:
    """space-insensitive index over a string (the PDF injects spaces mid-word)"""

    def __init__(self, s):
        self.s = s
        chars, idx = [], []
        for i, ch in enumerate(s):
            if not ch.isspace():
                chars.append(ch)
                idx.append(i)
        self.stripped = "".join(chars)
        self.map = idx

    def find(self, needle, from_orig):
        n = re.sub(r"\s+", "", needle)
        if not n:
            return -1, -1
        lo = 0
        while lo < len(self.map) and self.map[lo] < from_orig:
            lo += 1
        j = self.stripped.find(n, lo)
        if j < 0:
            return -1, -1
        return self.map[j], self.map[j + len(n) - 1] + 1


def build(pdf_path, dest):
    from pypdf import PdfReader

    reader = PdfReader(str(pdf_path))
    out = []
    for pageno, page in enumerate(reader.pages, 1):
        items = []
        page.extract_text(
            visitor_text=lambda t, cm, tm, fd, fs: items.append((round(tm[4], 1), round(tm[5], 1), t.strip()))
            if t.strip() else None)
        plain = norm(page.extract_text() or "")
        starts = sorted({x for x, y, t in items if _col(y) == "code" and re.match(r"PL\s?\d{3}", t)})
        if not starts:
            continue

        lead = defaultdict(list)  # tail of a record that began on the previous page
        for x, y, t in sorted(items):
            if x < starts[0] - 0.6 and _col(y) in FIELDS:
                lead[_col(y)].append(t)
        if lead and out:
            prev = out[-1]
            for c, parts in lead.items():
                prev[c] = norm(prev.get(c, "") + " " + " ".join(parts))

        recs = []
        for x0 in starts:
            firsts, code, lp = {}, [], []
            for x, y, t in sorted(items):
                if abs(x - x0) < 0.6:
                    c = _col(y)
                    if c == "code":
                        code.append(t)
                    elif c in FIELDS and c not in firsts:
                        firsts[c] = t          # first rendered line of each cell = split anchor
                # the row number sits in two chunks at x0 and x0+~13; it leaks into the
                # previous record's last answer, so keep it in order to strip it again
                if c_lp(y) and x0 - 0.6 <= x < x0 + 20:
                    lp.append(t)
            recs.append({"code": re.sub(r"\s+", "", "".join(code)), "firsts": firsts,
                         "lp": re.sub(r"\s+", "", "".join(lp))})

        cur = 0
        for rec in recs:
            cre = _code_re(rec["code"])
            m = cre.search(plain, cur) if cre else None
            rec["code_start"] = m.start() if m else -1
            rec["code_end"] = m.end() if m else cur
            if m:
                cur = m.end()

        for i, rec in enumerate(recs):
            lo = rec["code_end"]
            hi = recs[i + 1]["code_start"] if i + 1 < len(recs) and recs[i + 1]["code_start"] >= 0 else len(plain)
            if hi < lo:
                hi = len(plain)
            span = plain[lo:hi]
            sidx = _Strip(span)
            cuts, cursor, clean = [], 0, True
            for c in FIELDS:
                anchor = rec["firsts"].get(c, "")
                s, e = sidx.find(anchor, cursor)
                if s < 0:
                    stripped = re.sub(r"\s+", "", anchor)
                    for n in (24, 16, 12, 8):
                        if len(stripped) > n:
                            s, e = sidx.find(stripped[:n], cursor)
                            if s >= 0:
                                break
                if s < 0:
                    clean = False
                    s = e = cursor
                cuts.append(s)
                cursor = e
            cuts.append(len(span))
            fields = {c: norm(span[cuts[k]:cuts[k + 1]]) for k, c in enumerate(FIELDS)}
            if i + 1 < len(recs):      # trailing row number of the next record
                fields["a4"] = _strip_suffix(fields["a4"], recs[i + 1]["lp"])
            m = re.match(r"PL(\d{3})-?(\d{4})", rec["code"])
            if not m:
                continue
            out.append({
                "id": f"PL{m.group(1)}-{m.group(2)}",
                "subject": m.group(1),
                "page": pageno,
                "question": fields["q"],
                # SOURCE ORDER — answer 0 is the correct one in this bank. Never show in this order.
                "answers": [fields["a1"], fields["a2"], fields["a3"], fields["a4"]],
                "correct_index": 0,
                # "check" => the row split may be imperfect: read the PDF page (see `page`)
                # with scripts/pdftext.py before putting this question in front of the student.
                "clean": clean,
                # high   = row split cleanly, stem reads as a complete question
                # medium = answers look right but the stem may be missing its tail — read it out
                #          from the PDF page before asking
                # check  = split failed; do not ask until verified against the PDF page
                "confidence": _confidence(clean, fields),
                **fields,
            })

    for q in out:                      # drop the working fields
        for f in FIELDS:
            q.pop(f, None)
    seen, uniq = set(), []
    for q in out:
        if q["id"] not in seen:
            seen.add(q["id"])
            uniq.append(q)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w") as fh:
        for q in uniq:
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")
    print(f"wrote {len(uniq)} questions -> {dest}")
    counts = defaultdict(lambda: defaultdict(int))
    for q in uniq:
        counts[q["subject"]][q["confidence"]] += 1
        counts[q["subject"]]["total"] += 1
    print(f"  {'subj':4s} {'subject':58s} {'total':>6s} {'high':>6s} {'medium':>7s} {'check':>6s}")
    for s in sorted(counts):
        c = counts[s]
        print(f"  {s:4s} {SUBJECTS.get(s,'?'):58s} {c['total']:6d} {c['high']:6d} "
              f"{c['medium']:7d} {c['check']:6d}")
    print('  medium = answers fine, stem may be cut short -> read the PDF page before asking')


# --------------------------------------------------------------------------- helpers
def load_bank():
    if not BANK.exists():
        sys.exit(f"no question bank at {BANK} — run:  python3 {sys.argv[0]} build")
    return [json.loads(line) for line in BANK.open()]


def load_attempts():
    if not ATTEMPTS.exists():
        return []
    return [json.loads(line) for line in ATTEMPTS.open() if line.strip()]


def history(attempts):
    """qid -> {'seen': n, 'streak': consecutive correct, 'last': date, 'wrong': n}"""
    h = defaultdict(lambda: {"seen": 0, "streak": 0, "wrong": 0, "last": ""})
    for a in attempts:
        e = h[a["qid"]]
        e["seen"] += 1
        e["last"] = a.get("date", e["last"])
        if a.get("correct"):
            e["streak"] += 1
        else:
            e["streak"] = 0
            e["wrong"] += 1
    return h


# --------------------------------------------------------------------------- draw
def draw(subject, n, seed, mode, include_dirty, only_high=False):
    bank = load_bank()
    h = history(load_attempts())
    pool = [q for q in bank if not subject or q["subject"] == subject]
    allowed = {"high"} if only_high else {"high", "medium"}
    if include_dirty:
        allowed.add("check")
    pool = [q for q in pool if q.get("confidence", "check") in allowed]
    if mode == "wrong":
        pool = [q for q in pool if h[q["id"]]["wrong"] and h[q["id"]]["streak"] < 2]
    elif mode == "new":
        pool = [q for q in pool if h[q["id"]]["seen"] == 0]
    # priority: previously wrong -> never seen -> weakest streak -> least recently seen
    rnd = random.Random(seed)
    rnd.shuffle(pool)
    pool.sort(key=lambda q: (0 if h[q["id"]]["streak"] == 0 and h[q["id"]]["wrong"] else
                             1 if h[q["id"]]["seen"] == 0 else 2,
                             h[q["id"]]["streak"], h[q["id"]]["last"]))
    picked = pool[:n]
    out = []
    for q in picked:
        order = list(range(len(q["answers"])))
        rnd.shuffle(order)                     # ALWAYS shuffle: index 0 is the key in the source
        out.append({
            "id": q["id"],
            "subject": q["subject"],
            "subject_name": SUBJECTS.get(q["subject"], "?"),
            "pdf_page": q["page"],
            "confidence": q.get("confidence", "check"),
            "question": q["question"],
            "options": {"ABCD"[i]: q["answers"][o] for i, o in enumerate(order)},
            "correct_letter": "ABCD"[order.index(q["correct_index"])],
            "history": h[q["id"]],
        })
    print(json.dumps(out, ensure_ascii=False, indent=2))


# --------------------------------------------------------------------------- log / stats
def log(qid, correct, date, note):
    STUDY.mkdir(parents=True, exist_ok=True)
    with ATTEMPTS.open("a") as fh:
        fh.write(json.dumps({"qid": qid, "correct": bool(correct), "date": date,
                             "note": note or ""}, ensure_ascii=False) + "\n")
    print(f"logged {qid} {'OK' if correct else 'WRONG'} {date}")


def stats():
    bank = load_bank()
    h = history(load_attempts())
    per = defaultdict(lambda: {"total": 0, "seen": 0, "mastered": 0, "wrong": 0})
    for q in bank:
        e = per[q["subject"]]
        e["total"] += 1
        rec = h.get(q["id"])
        if rec and rec["seen"]:
            e["seen"] += 1
            if rec["streak"] >= 2:
                e["mastered"] += 1
            if rec["streak"] == 0 and rec["wrong"]:
                e["wrong"] += 1
    print(f"{'subj':5s} {'name':58s} {'bank':>6s} {'seen':>6s} {'mastered':>9s} {'due':>5s}")
    for s in sorted(per):
        e = per[s]
        print(f"{s:5s} {SUBJECTS.get(s,'?'):58s} {e['total']:6d} {e['seen']:6d} "
              f"{e['mastered']:9d} {e['wrong']:5d}")
    tot = sum(e["total"] for e in per.values())
    seen = sum(e["seen"] for e in per.values())
    mast = sum(e["mastered"] for e in per.values())
    print(f"\ntotal {tot} | seen {seen} ({100*seen/tot:.1f}%) | mastered {mast} ({100*mast/tot:.1f}%)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="parse ppla.pdf into questions.jsonl")
    b.add_argument("--pdf", default=str(LOT / "ppla.pdf"))
    b.add_argument("--out", default=str(BANK))

    d = sub.add_parser("draw", help="pick questions to ask (answers shuffled)")
    d.add_argument("--subject", help="010/020/030/040/050/060/070/080/090/099/100")
    d.add_argument("-n", type=int, default=10)
    d.add_argument("--seed", type=int, default=0, help="use a different seed each session")
    d.add_argument("--mode", choices=["mix", "wrong", "new"], default="mix")
    d.add_argument("--only-high", action="store_true",
                   help="draw only questions whose stem is verified complete")
    d.add_argument("--include-dirty", action="store_true",
                   help='also draw questions whose extraction confidence is "check"')

    l = sub.add_parser("log", help="record one answered question")
    l.add_argument("qid")
    l.add_argument("result", choices=["correct", "wrong"])
    l.add_argument("--date", required=True, help="YYYY-MM-DD (today's date)")
    l.add_argument("--note", default="")

    sub.add_parser("stats", help="coverage and accuracy per subject")

    a = ap.parse_args()
    if a.cmd == "build":
        build(Path(a.pdf), Path(a.out))
    elif a.cmd == "draw":
        draw(a.subject, a.n, a.seed, a.mode, a.include_dirty, a.only_high)
    elif a.cmd == "log":
        log(a.qid, a.result == "correct", a.date, a.note)
    else:
        stats()


if __name__ == "__main__":
    main()
