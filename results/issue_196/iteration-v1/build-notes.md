# Build notes: issue 196, review-file spec base grammar

Docs only. Base `3e75efa` (`origin/main`). No test file: the brief names none.

Abbreviations: **RF** = `src/autobook/pipeline/review_file.py`, **RP** =
`src/autobook/pipeline/review_parser.py`, **TD** = `tests/test_decide.py`,
**TR** = `tests/test_review_file.py`, **v1** =
`docs/design/specs/review-file/v1.md`, **ch5** =
`docs/design/architecture/05-building-block-view.md`.

## Changes (base line numbers)

| Base location | Change |
|---|---|
| v1:12 | title, "review part" dropped |
| v1:18-26 | *Motivation* |
| v1:28-58 | *Scope*: two parts; rows :57 (hints) and :58 (framing, #196) removed; row format, split, parse-by-ID, strict parser, header/stale (merged) and `(none)` rows cut down to what R7–R13 leave to 0005 |
| v1:149-150 | *Conventions*: note on the example IDs |
| v1, after :1307 | R7–R13 |
| v1:1311-1313 | *Versioning* |
| v1:1330 | *Conformance*: C300–C322, E7 |
| v1, after :1723 | E7 |
| v1, after :1925 | cases C300–C322 |
| v1:1943-1944 | open question 5, new reason |
| v1, after :2296 | open questions 37–42 |
| v1:2353-2362 | link definitions (`[i196]` removed) |
| ch5:1412-1416 | "escaping (below)" pointed at a bullet that is gone; now names R11 |
| ch5:1432-1463 | replaced by a pointer. `reviews.gate_results` bullet kept |
| ch5:1543-1555 | replaced by a pointer. Keeps `MAX_FILE_BYTES`, `MAX_LINE_BYTES` |
| ch5:1775 | "the framing limits are the review file's" now names R7 |
| `docs/design/specs/README.md:20` | link text "Review file" |

Not touched: the `handback.py` bullet, the threat model, code, tests, 0005, 0002,
AGENTS.md. Front matter is still `draft` / `unstable`.

## Where code governed over the brief or ch5 (please check)

1. **White space in echoed text** (the brief asks me to mention it). ch5:1460-1461
   said only "white space in a column before the description". The code replaces
   it in accounts and currencies wherever shown, comments included (RF:456-458,
   :494, :510, :568). R11 says that; the ch5 sentence went with the pointer.
2. **The row's name.** The brief calls it "its payee and memo text". The file
   shows the staged `name` only (RF:774), which is the OFX `NAME`
   (`statement_source.py:1479`, `admission.py:1349`). The memo is never shown.
   R11 says so, and C314 says "name" where the brief's case table says "memo".
3. **"Best first" for kNN.** The renderer keeps the order it is handed
   (RF:493-496); the command hands it one candidate (RF:761-766). I wrote "best
   first" as the brief does; it is a property of the input, not a sort.
4. **R13 has two points the brief does not list.** Exit 5 also covers a file that
   is not private (RP is not involved: `cli.py:550-552`), so the table is not
   read as closing that off. A standard-output failure exits 2 *after* the review
   is recorded (`cli.py:539-540`, :876-881), so "writes and records nothing" is limited to
   refusals.
5. **`…` on a line with no description.** A row or candidate line whose columns
   alone exceed 4096 bytes gets `…` even with no description (RF:637-642). R7
   says MAY, since the parser never reads a description.
6. **E1–E6 note.** The brief asks to say their IDs are not of R9's form. I added
   that they are not byte-exact files either (no line 2, other padding), because
   R8 and R10 would otherwise read as contradicted by them.
7. **Open-question numbers** start at 37. The existing list skips 33; I did not
   renumber.
8. **R12 "keeps `doc_id` and `doc_match` only"** is written as "of the linked
   document". 0002 §7 and ch5 also plan a `doc_candidates` count column.

## For the human

- The threat model (`.oss-scanner/threat_model.md`, about :556-580) says
  `review-file` "writes no file its own parser refuses". #231 makes that untrue
  for a long posting line. It does not contradict R7 or R11, so I left it, as the
  brief says.
- I reproduced #231: a split with a 4100-byte account gives `…` on the `.1`
  posting line, which then has a token too many (RP:300-301).
- #211 and #215 also edit v1. Whichever lands later rebases.

## Normative statements and the code that does them

**R7.** UTF-8, no BOM: RP:233-243, RF:628. LF on every line, last included:
RP:251-252, RF:628. 4 MiB / 8192: RF:73-74, :745-749, RP:230-238. Forbidden
categories anywhere: RF:81, RP:244-250; renderer: RF:451-458 on every echoed
value. CR refused: RP:245-250. Cut at 4096 with `…`, between characters:
RF:75-76, :631-642. Comment lines not cut: RF:618-620. Posting lines: **not as
code does** (RF:621-626), open question 37. Over limit → nothing, exit 2:
RF:745-749, :801-810, `cli.py:531-532`. No normalisation: RP:365, :452-459,
:478-481, :631-638.

**R8.** Header form, trailing spaces: RP:62, :256-260, RF:613. 26 Crockford:
RF:61, :719-720. Exit 3: RP:259, :950-951, `decide.py:125`, `cli.py:579-580`.
Framing first: RP:263-266, :949-950, `cli.py:600-602`. Line 2: RF:614-615; parser
skips it: RP:355-356. No version tuple: `staging.py:1113-1116`. "The gate MUST
treat as stale" is an obligation on #46, not current code (ch5:1397-1399).

**R9.** Last 6, lengthened, not the first: RF:66, :702-710.
`row_revisions`: RF:831-835. ID forms, `<n>`: RP:65-67, RF:582, :599-603.
Exact look-up: RP:351, :335. Malformed/unknown: RP:336-342, :360-362. Twice:
RP:365-367. Parent missing: RP:386-396. Unlisted staged row → 3: RP:339-341.
Re-proposed → 3: RP:343-345. Omitted re-proposed row not decided: RP:961-964.

**R10.** Column order, posting line: RF:474-483, :599-603, RP:299-304, :317-330.
Padding, header widths, right alignment: RF:609-626. No trailing white space:
RF:637. Row order: RF:721. Candidate order: RF:564. Block order: RF:544-596.
Accepted spaces (U+0020 only), leading/trailing: RP:69, :357. Any order:
RP:283-291, :349-383. Blank and `#`: RP:355-359. Amount form and minor units: RF:465-471
(`_UNITS`, RF:63). Text comparison: RP:480, :513, :522, :533-535, :593,
:633, :654. One space written, more accepted: RF:471, RP:304, :330. `(orphaned
match)`: RP:328-329. Date: RF:551, RP:478, :631. Placeholders: RF:85-88,
RP:323-324. Description not read: RP:317-330.

**R11.** What is echoed: RF:491, :494, :506, :510-511, :541, :554, :568, :591-592,
:601. U+FFFD one for one: RF:451-453. Accounts and currencies: RF:456-458, :471.
Other text keeps spaces: RF:453 (`_shown` only: :491, :506, :511, :554, :592).
No `a`: RF:278-337. Left as written = staged: RP:445-453, :524, :595. Not in the
chart aborts: RP:456-458, :566-567. `(none)`: RP:454-455.

**R12.** `#` + 3 spaces: RF:532, :570. Parser ignores: RP:355-356. Order:
RF:490-531. Method forms: RF:490-499. Hint today: RF:500-504. Queued: :505-506.
Trade: :507-508. FX gate: :509-515. Pause: :516-521. Held: :522-527.
No-create/evidence-only, gate inside: :513-515, :528-531. Candidate comment:
:565-570. The document hint form, lookup and storage rules are the maintainer's
decision, **not built** (stated in R12; open question 42).

**R13.** First error: every check raises (RP:96-116, :228-253). Nothing
recorded: `cli.py:612-613`, RP:948-966 is pure. Exit codes: `cli.py:62-78`,
:531-536, :579-582. Message with line or row ID: RP:96-107. No quoting: fixed
reasons throughout RP; `cli.py:531-533`, :589-593. Proposal ID of an unshowable
row: RF:790-798.

## Cases and existing tests

| Case | Test | Gap (follow-up) |
|---|---|---|
| C300 | TD:1450 (`_abused` TD:1383) | bidi control *in a comment line*: no test |
| C301 | TD:1450 | |
| C302 | TD:1611 | |
| C303 | TD:1628 | |
| C304 | TD:711 | |
| C305 | TR:1016, TR:190 | E7 itself: no test |
| C306 | TD:391 | |
| C307 | TR:201 | parser accepting the lengthened file: no test |
| C308 | TD:1450, TD:632 (`ABORTS` TD:554) | |
| C309 | TD:711 | |
| C310 | TR:190, TR:1016 | line without description: no test |
| C311 | TR:638 | two candidates on one date: no test |
| C312 | partly TD:391 (`_edit` puts two spaces between number and currency) | one-space columns, `(orphaned match)` spacing, blank line, added `#`: **no test** |
| C313 | TD:1450 (no-break space) | `-42.90`, `+42,90`: **no test** |
| C314 | TD:1593 | |
| C315 | TD:1450 | |
| C316 | partly TR:918, TR:1135, TD:900 | U+FFFD for space and bidi in column and `knn:`: **no test** |
| C317 | TR:264 | |
| C318 | partly TR:638 | the four-comment order: **no test** |
| C319 | | **no test** |
| C320 | | **no test** (D3; TR:901 pins today's form) |
| C321 | | **no test** |
| C322 | TD:196-204 (`World.refused`), TR:1194 | |

I also ran the gap cases C307, C310–C313, C316, C318 and C319 against the
production renderer and, where the case parses a file, the parser, over synthetic
rows (throwaway stdin scripts, not kept). All behaved as the cases say. The
`(orphaned match)` part of C312 needs the review's recorded baseline: the parser
takes the `orphan` offer from it, so a test of that case must pass it in. These
runs are not tests; the gaps above stay open.

## E7 script

Run with `PYTHONPATH=src python3` from the Autobook checkout. The E7 block in v1
is byte-identical to its output (compared after the last edit).

```python
import datetime

from autobook.pipeline.review_file import Gates, Posting, ReviewRow, write_review_file

PASSED = Gates(batch=True, fx_leg=True, auto=True, unambiguous=True, unqueued=True)


def row(proposal_id, day, amount, description, **fields):
    values = {
        "proposal_id": proposal_id,
        "date": datetime.date(2026, 7, day),
        "amount": amount,
        "currency": "EUR",
        "source_account": "Aktiva:Bank:Girokonto",
        "description": description,
        "gates": PASSED,
        "multi_currency": False,
    }
    return ReviewRow(**(values | fields))


rows = [
    row(
        "AB-01KXF3M8Q27QWM3XKD9PT5R9WE", 14, -4290, "MUSTERMARKT SAGT DANKE",
        destination="Ausgaben:Lebensmittel", method="rule", rule_id="lebensmittel",
    ),
    row(
        "AB-01KXF3M8Q2C4HNZ8VY2AM7K3DF", 16, -1850, "KLETTERHALLE MUSTERSTADT",
        destination="Ausgaben:Freizeit", method="knn",
        knn=(("Ausgaben:Freizeit", 0.81), ("Ausgaben:Haushalt", 0.07)),
    ),
    row(
        "AB-01KXF3M8Q2R2TJ6BQE5S9XH4NC", 18, -18900, "MUSTER VERSICHERUNG AG",
        method="rule", rule_id="versicherung",
        splits=(
            Posting("Ausgaben:Versicherung:Haftpflicht", 6250, "EUR"),
            Posting("Ausgaben:Versicherung:Hausrat", 12650, "EUR"),
        ),
    ),
    row(
        "AB-01KXF3M8Q2G9DAV1PM8ZB6W2QJ", 20, 125000, "MUSTER ERSTATTUNG",
        queue_reason="no-match",
        gates=Gates(batch=True, fx_leg=True, auto=True, unambiguous=True, unqueued=False),
    ),
]
print(write_review_file("01KXF3N5T7XCH5R9VD8TAWB4NE", rows).text, end="")
```

## Verification

- Criteria 1, 5, 6: base prints 0, 2, 5; patched prints 7, 0, 0.
- Criterion 7: the five commands exit 0 on the patched file (ownership diff: 0
  changed, 0 problems, for `pending` and `unverified`).
- Criterion 9: `./engine/nox.sh gate` on the worktree: success (3192 passed, 15
  deselected; typos and docs checks ran).
- The 21 anchored links in v1's definitions match a heading (checked by script;
  `docs_links.py` does not check anchors).
- Commit hooks: `gitleaks stdin` on the three files finds nothing. I did not run
  the `pre-commit` hook itself, which needs staged files.
- Criteria 2 and 3 have no command. The statement table above is for that.

## Refuting the check

- **(a) Genuine red?** Yes for criteria 1, 5, 6: on the base file contents they
  print 0, 2, 5. Criterion 7 and the gate are guards and are green on both.
- **(b) Production path?** The deliverable is the document; the greps read it.
  Behaviour claims were probed against the production renderer and parser, with
  no stand-ins.
- **(c) Fault included?** Probes used the faulty inputs themselves: forbidden
  characters, a no-break space, a wrong decimal mark, an over-long posting line
  (#231). The greps cannot show that a statement is *true*; only the review can.

C4-verify will report UNVERIFIABLE (docs only), as the brief expects.
