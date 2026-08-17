# PPL(A) theory — the question bank in `ppla.pdf`

424 pages, a rotated landscape table: `L.p. | NUMER | PYTANIE | ODP1 | ODP2 | ODP3 | ODP4`.
`scripts/qbank.py build` parses it into `~/Desktop/LOT/study/questions.jsonl` — **2044 questions**.

## Subjects and bank size

| Code | Subject | Questions | high | medium | check |
|---|---|---|---|---|---|
| 010 | Prawo lotnicze / Air Law | 549 | 402 | 90 | 57 |
| 020 | Ogólna wiedza o statku powietrznym / Aircraft General Knowledge | 230 | 129 | 91 | 10 |
| 030 | Osiągi i planowanie lotu / Flight Performance and Planning | 54 | 9 | 39 | 6 |
| 040 | Człowiek – możliwości i ograniczenia / Human Performance | 301 | 229 | 36 | 36 |
| 050 | Meteorologia / Meteorology | 135 | 119 | 3 | 13 |
| 060 | Nawigacja / Navigation | 182 | 130 | 26 | 26 |
| 070 | Procedury operacyjne / Operational Procedures | 74 | 55 | 12 | 7 |
| 080 | Zasady lotu / Principles of Flight | 360 | 285 | 42 | 33 |
| 090 | Łączność / Communications | 53 | 46 | 2 | 5 |
| 099 | Bezpieczeństwo lotów, mieszane / Flight Safety (mixed) | 99 | 78 | 17 | 4 |
| 100 | Przepisy krajowe, uzupełniające / National rules (supplementary) | 7 | 5 | 0 | 2 |

Weight your drilling by bank size and by the user's weak spots, not evenly: 010, 080, 040 and 020 are 70% of
the bank. 099 and 100 overlap heavily with 010/070 — they are useful as mixed revision sets.

## Two caveats you must respect

1. **The source bank lists the correct answer first (ODP1).** `questions.jsonl` keeps source order with
   `"correct_index": 0`, and `qbank.py draw` shuffles into A–D and reports `correct_letter`. So: always quiz
   through `draw`, never by reading the PDF or the JSONL directly to the user — otherwise the first option is
   always right and the drill is worthless.
2. **The table does not extract perfectly** — tall cells wrap and their lines interleave — so every question
   carries a `confidence`:
   - `high` (1487 questions) — row split cleanly and the stem reads as a complete question. Ask as-is.
   - `medium` (358) — the four answers are sound but the stem may have lost its tail (the ULC bank asks many
     near-identical questions in a row, so a truncated stem is easy to miss). Read the source page and quote
     the full question.
   - `check` (199) — the split failed. `draw` skips these unless you pass `--include-dirty`, and they must be
     read from the PDF before use.

   `draw` returns high + medium by default; `--only-high` restricts it. Whenever a question looks truncated,
   garbled, or has an option that reads like a fragment of another, open the source row:
   `python3 scripts/pdftext.py ppla.pdf --pages <pdf_page>` (each question carries its `pdf_page`).
   Repair the wording in front of the user, then use it. Never quiz a question you cannot read cleanly.
   Note 030 is mostly calculation questions, so only 9 of its 54 are `high` — expect to read pages for that
   subject and treat it as a whiteboard drill rather than rapid-fire multiple choice.

## Question ids

`PL<subject>-<number>`, e.g. `PL050-0007`. The id is what you pass to `qbank.py log`, and what you should
record in `learning-pile.md` so an item is traceable back to the exact question.

## Spaced repetition built into the tool

`draw` orders the pool: previously-wrong-and-not-yet-relearned → never seen → weakest streak → least recently
seen, then shuffles inside those groups by `--seed`. Vary the seed per session. `--mode wrong` gives a pure
revision set; `--mode new` gives only unseen questions. "Mastered" in `qbank.py stats` means two consecutive
correct answers — so mastery needs a second session, which is exactly why the state files matter.

## Exam mechanics (confirm with ULC/the school before relying on these)

The ULC PPL(A) theory exam is written, multiple choice with four options, one correct, taken subject by subject;
the pass mark is **75% per subject**. Exact question counts, time limits, and the credit/validity window are
set by ULC and by LOT Flight Academy's own schedule — the folder does not contain the exam regulations, so
point the user at ULC (`ulc.gov.pl`) or the school office instead of quoting numbers with confidence.
Aircraft-specific numbers always come from the AFM, not from this bank.
