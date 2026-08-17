# ppl-lot-coach

A [Claude Code](https://claude.com/claude-code) skill that turns a folder of flight-school PDFs into a
ground-school instructor: it quizzes you from the real ULC PPL(A) question bank, drills SOP procedures,
checklists, callouts and emergency memory items, preps exercise briefings — and keeps your progress and a
learning pile between sessions.

Built for PPL(A) training at LOT Flight Academy (Tecnam P2008JC / P2008 MK2, base EPPT Piotrków Trybunalski),
but the parsing tools and the session structure port to any school's material.

## What makes it more than a prompt

**It keeps state.** Three files under `~/Desktop/LOT/study/` survive between sessions, and the skill's session
SOP forces them to be read at the start and written at the end:

| File | Holds |
|---|---|
| `progress.md` | Session log, per-subject scores, current focus, next actions |
| `learning-pile.md` | Every miss: the actual mistake, the correct fact, its source, the next action. Items retire after two correct recalls on different days |
| `attempts.jsonl` | Machine log of every answered question — drives the spaced repetition |

**It solves two problems that would otherwise make the drilling worthless.**

1. *In the ULC question bank the correct answer is always listed first* (column `ODP1`). Quiz straight from the
   PDF and the first option is always right. `scripts/qbank.py draw` shuffles the options and hands the coach
   the key separately; the skill forbids reading the bank to the student directly.
2. *The bank's pages are rotated 90°*, so ordinary text extraction merges the seven table columns into mush.
   The parser reconstructs rows from text-matrix coordinates (the `y` coordinate identifies the column, the
   first rendered line of each cell is the split anchor) and tags every question with a confidence:
   `high` (ask as-is), `medium` (answers sound, stem may be cut short — read the source page first),
   `check` (split failed, excluded from draws by default). On the 424-page / 2044-question source that gives
   1487 `high`, 358 `medium`, 199 `check`.

## Install

```bash
git clone https://github.com/ESzyszka/ppl-lot-coach.git
mkdir -p ~/.claude/skills
cp -R ppl-lot-coach ~/.claude/skills/ppl-lot-coach       # SKILL.md must sit at the skill root
pip3 install pypdf
```

Point it at your material (the skill expects `~/Desktop/LOT`), then build the question bank:

```bash
python3 ~/.claude/skills/ppl-lot-coach/scripts/qbank.py build
cp study-templates/*.md ~/Desktop/LOT/study/
```

In Claude Code, run `/ppl-lot-coach` — or just say "quiz me on meteorology" and the skill triggers itself.

## The tools

All three run standalone, no Claude required.

```bash
qbank.py build                                     # parse ppla.pdf -> study/questions.jsonl
qbank.py draw --subject 050 -n 10 --seed 7         # spaced-repetition draw, options shuffled
qbank.py draw --mode wrong -n 10 --seed 7          # pure revision set
qbank.py log PL050-0007 wrong --date 2026-08-17    # record an attempt
qbank.py stats                                     # coverage and mastery per subject

pdftext.py --list                                  # the PDF library with page counts
pdftext.py "SOP P2008" --pages 30-34               # fuzzy filename match, page ranges
pdftext.py "QRH Medium Jet" --grep "STALL"         # only pages matching a regex

pptxtext.py "Flight Planning Guide part 1"         # .ppsx slides as text (zip + XML, no deps)
```

`pdftext.py` exists because `poppler` / `pdftotext` is often absent on macOS (no Homebrew, no Xcode extras),
which leaves most PDF tooling — including Claude Code's own file reader — unable to open these documents.
Everything here needs only `pypdf`, and `pptxtext.py` needs nothing at all.

## Subjects in the bank

| Code | Subject | Questions |
|---|---|---|
| 010 | Prawo lotnicze / Air Law | 549 |
| 020 | Ogólna wiedza o statku powietrznym / Aircraft General Knowledge | 230 |
| 030 | Osiągi i planowanie lotu / Flight Performance and Planning | 54 |
| 040 | Człowiek – możliwości i ograniczenia / Human Performance | 301 |
| 050 | Meteorologia / Meteorology | 135 |
| 060 | Nawigacja / Navigation | 182 |
| 070 | Procedury operacyjne / Operational Procedures | 74 |
| 080 | Zasady lotu / Principles of Flight | 360 |
| 090 | Łączność / Communications | 53 |
| 099 | Bezpieczeństwo lotów, mieszane / Flight Safety (mixed) | 99 |
| 100 | Przepisy krajowe / National rules (supplementary) | 7 |

## Repo layout

```
SKILL.md                     the coach: session SOP, drill modes, teaching rules
references/materials.md      the document library — what each file is for, which pages matter
references/sop-map.md        SOP P2008 structure: section → page, checklists, callouts, emergency index
references/exam.md           subject codes, bank sizes, extraction caveats
scripts/qbank.py             question-bank parser + spaced-repetition draw/log/stats
scripts/pdftext.py           read any training PDF by filename fragment
scripts/pptxtext.py          read .ppsx presentations
study-templates/             starting progress.md and learning-pile.md
```

## Source material

No training material is included in this repo, and none of it is mine to distribute. The skill reads documents
you already have from your own training: LOT Flight Academy's SOP and exercise briefings, Tecnam's AFM, the
ULC PPL(A) question bank (`ppla.pdf`) and ULC advisory circulars, PANSA's AIP. `references/` describes and
summarises those documents so the coach can navigate them; the documents themselves stay on your disk.
`.gitignore` keeps the generated `questions.jsonl` and your personal attempt log out of version control.

Aviation numbers are safety-critical. This is a study aid, not a source of truth — the AFM, the SOP, the AIP
and your instructor outrank anything here.

## Licence

MIT (see `LICENSE`) — applies to the skill and the scripts, not to any training material they read.
