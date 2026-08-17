# The LOT library (`~/Desktop/LOT`)

Read PDFs with `scripts/pdftext.py`, presentations with `scripts/pptxtext.py`. Both accept a filename fragment,
so `pdftext.py "SOP P2008" --pages 30-34` is enough — no need to type the hashed prefixes.

## Tecnam P2008 — the aircraft you are training on

| File (fragment to pass to pdftext.py) | Pages | What it is | Use it for |
|---|---|---|---|
| `SOP P2008` | 64 | **LOT Flight Academy Standard Operating Procedures**, Rev. 02 – 07/2023, for P2008JC and P2008 MK2, VFR day and night | The primary source for procedures, checklists, callouts, briefings, limitations references, traffic-pattern rules. See `sop-map.md` |
| `Tecnam P208 - checklist` | 2 | The printed cockpit checklist (normal checklists only) | Checklist recitation drills; matches SOP §2.1 |
| `AFM P2008 SP-LFK` | 196 | Aircraft Flight Manual, SP-LFK | Authoritative limitations, V-speeds, systems, performance tables. SOP §1.0 explicitly defers to AFM Section 2 |
| `AFM SP-LFO` | 202 | Aircraft Flight Manual, SP-LFO | Same, other airframe |
| `Flight Manual_ver1.0` | 523 | ALSIM ALX "Medium METJ (EFIS)" flight model manual — **simulator, not the Tecnam** | Only for Medium Jet sim questions |
| `Performance Guide` | 26 | Performance guide (Polish): takeoff phase from brake release to 50 ft, landing, corrections | Performance calculation practice, exercise prep |
| `OFP_ver1.0` | 1 | **Operational Flight Plan form** for the single-engine fleet (SP-LFB…SP-LFO), with mass & balance block, fuel block, route table | Mass & balance and fuel-planning drills. Empty weights 423–437 kg, MTOM 650 kg (630 for one airframe); arm data and C.G. limits are on the sheet |
| `OFP P2006 TWIN` | 1 | OFP form for the P2006 twin | MEP phase only |
| `Poster - ALSIM Medium Jet Cockpit` | 1 | Cockpit poster | Panel familiarisation (sim) |

## Theory and procedures

| File | Pages | What it is | Use it for |
|---|---|---|---|
| `ppla.pdf` | 424 | **The ULC PPL(A) question bank** — 2044 questions in Polish, 4 answers each, subject-coded `PL0xx-nnnn` | All theory quizzing. Do not page through it by hand; use `qbank.py`. See `exam.md` |
| `Prezentacja Wyposazenie radiowe_Frazeologia` | 50 | Radio equipment + aeronautical phraseology (Polish) | Subject 090 Communications, R/T drills |
| `Prezentacja wypelnianie PDT 2023` | 21 | How to fill the Pokładowy Dziennik Techniczny (aircraft technical log) | Pre/post-flight paperwork drills |
| `Okolnik_doradczy.pdf` | 17 | ULC Advisory Circular 001/2010 — **standard aerodrome traffic circuit** in Polish airspace | Traffic-pattern rules, joining/leaving procedures; pairs with SOP §2.14 and §4.16 |

## Exercise briefings (PPL(A) syllabus)

Only two are in the folder — if the user asks about another exercise, say it is missing and work from the SOP
plus the pattern these two establish (what we'll learn → lesson plan → completion standards → knowledge required).

| File | Exercise | Topic |
|---|---|---|
| `Exercise D3` | D3 | Principle of control surfaces, turns: taxiing, straight & level with speed changes, turns, configuration changes, coordination, trim. Includes HASELL check, VR/VX/VY/best glide, EPPT AIP questions |
| `Exercise D20` | D20 | Navigation flight with instructor to a **controlled** airport: flight plan, AUP, NOTAMs, ATIS copying, clearances, 5T rule, CTWO+ briefings. Completion standards: altitude ±200 ft, heading ±10° |

Both briefings expect the student to prepare from AIP VFR (`ais.pansa.pl/publikacje/aip-vfr/`), the SOP and the
AFM, and both require contacting the instructor ≥24 h before the flight.

## Flight Planning Guide (`.ppsx`, read with pptxtext.py)

| File | Slides | Content |
|---|---|---|
| `Flight Planning Guide part 1` | 30 | Tools (VFR map 1:500 000, plotter, protractor, aviation calculator, kneeboard, OFP, time scale), map sectors, how to start a route |
| `Flight Planning Guide part 2` | — | Continuation of the route-planning workflow |
| `Flight Planning Guide part 3` | — | Continuation / completion |

Not in the folder, but the training expects them: AIP VFR/IFR (ais.pansa.pl), NOTAMs, GAMET/METAR/TAF/SIGWX
(awiacja.imgw.pl), ULC phraseology manual, flight-plan filling rules. Name these instead of inventing content.

## Duplicates

`Tecnam P208 - checklist`, `AFM SP-LFO`, `Performance Guide`, `SOP P2008` each exist as a second `... copy.pdf`
with identical page counts. Either copy is fine; `pdftext.py` picks the first match and prints the others.
