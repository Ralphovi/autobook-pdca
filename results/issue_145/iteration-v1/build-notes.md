# Build notes — issue 145 (threat-model-onto-0005)

Withheld from the reviewer. Line numbers are on `origin/main` `80f10c1` (the worktree HEAD).

## What I changed

`patch.diff`: two files.

1. `.oss-scanner/threat_model.md` rewritten onto proposal 0005, same section structure
   (*What this project does*, *Who or what causes harm*, *Where untrusted input enters*,
   *What must hold*, *Components that matter most*, *Known gaps*, *How to exercise it*,
   *How we rate severity*).
2. `SECURITY.md:42-43` reworded to the no-AI statement (criterion 6). Nothing else in
   SECURITY.md touched (out of scope per the brief).

No test: docs-only, as the brief says. C4-verify will report UNVERIFIABLE (77) to §6.

## Criterion by criterion

1. **Design reference** — opening paragraph: 0005 as the design; 0002 and 0004 "where 0005's
   *Relation to the other proposals* lists them" (0005 `:3423`, table rows `:3427-3453`: 0002 "still
   applies, with these changes", `:3450` 0004 "still applies, with one change"). Links ch.14 and
   SECURITY.md (reporting only). 0001 and 0003 appear once, as "superseded" (0005 `:3425`
   "0001 and 0003 are replaced").
2. **Grep** — on the patched file the grep returns 11 lines; every one is (a)–(e):
   - `:11` (d) "Proposal 0001 … superseded".
   - `:303-305` (b) import rule with the export-half `gnucash` exception, plus (a) the
     one-off conversion (AGENTS.md `:121-122`, rubric `:681-682`; 0005 §14).
   - `:354-355` (c) ofxstatement and plugins as the driver's converters, plus (a).
   - `:363-364`, `:366`, `:430` (e) leftovers: stubs `applier.py`, `session.py`, `exporter.py`, `tests/book/`,
     `book` image, `applier` nox session, the `gnucash` ban; "historical, do not extend … a patch
     that extends one is itself a finding" (AGENTS.md `:15-19`; ch.5 `05-building-block-view.md:30-33`).
   - `:466` (b) in the severity list: "`ofxstatement` is imported anywhere".
   I avoided `XDG_RUNTIME_DIR`, `$EDITOR`, "no network" and "Imbalance" altogether. The review file
   now says "the driver keeps it … opens it in an editor"; the privacy of its location is the driver's
   duty (ch.14 `:105`, `:161-166`).
   A word-boundary search for "book" (the GnuCash term) gives only the `book/` package name, the `book`
   image (e), and "GnuCash book" (a).
3. **Sketch and components** — diagram follows 0005 §3 (`:177-213`) and ch.5 §5.1: driver outside,
   OFX files with optional producer string and original checksum plus the saved review file, parse →
   admit → normalise → dedup → correlate → classify → dispose → batch gate → stage → review file, ledger
   package (reader/writer), main file + include + owned file with "every file is read; the owned file
   is the only one written". Built/designed judged on the tree:
   - Built: `book/reader.py` (702 lines), `autobook export` (`cli.py:70`, `:99`), `pipeline/normaliser.py`
     (390), kNN tier in `pipeline/classifier.py` (`KnnIndex`; `classify()` at `:447` is still a stub),
     `pipeline/trial.py` (940), `pipeline/paperless.py` (640), `pipeline/bill_matcher.py` (574).
   - Designed only (18-line stubs): `statement_source.py`, `admission.py`, `correlator.py`,
     `disposition.py`, `batch_gate.py`, `review_file.py`, `model_adapter.py`; writer/undo (`book/undo.py`
     etc. are 19-line stubs); `src/autobook/staging.py` does not exist (checked with `ls`); rule packs,
     LLM tail: no code.
   - Admission bullet follows 0005 §5 (`:420-`): own standard-library parser (§4.1 `:217-224`), whole or
     nothing, chained balance check, both-ways overlap, source holds (`:553-559`), original-checksum
     guard (`:425-446`; "never to admit or skip", §4.1 `:222`). No download, paperless checksum or
     ofxstatement.
   - Review file: stdout, driver keeps/opens editor (0005 §12; ch.14 `:105`, `:161-166`).
   - Kept bullets (paperless, bill matcher, linkage): identical except `:75` "applier" → "the writer" and
     `:81` "the book" → "the ledger". Verified with `git diff -U0`.
   - kNN gates stated as the code has them (brief's `Refs #140` note): `classifier.py:4-11` (two gates,
     abstain naming the failed gate, no default thresholds), `:327-336` (range errors, not clamps),
     `:433-436` (gate tests), `:12-13` (only `observed`/`corrected` rows; refusal is an error). I did
     not repeat the old "neighbour distance and vote margin" vaguely; it now says `max_distance` /
     `min_margin`.
4. **Untrusted inputs** — eight items in the brief's order; item 8 (downloaded originals) gone; Trusted
   list says "the ledger files and the live chart of accounts read from them" (ch.14 §14.2 `:43-64`; §14.3
   `:95-96` for the load-time code).
5. **What must hold** — each bullet traced:
   owned file/transactions only: 0005 §17 `:2740-2742`, AGENTS.md `:138-144`; no change to others' entries:
   §17, AGENTS.md `:152-154`; `autobook-id`: §17; money: §17 + AGENTS.md money bullet; compare/exchange:
   ch.14 `:71-74`; lock: ch.14 `:72`; journal/read-back/restore: ch.14 `:77`, `:79`; undo: ch.14 `:90`;
   `match_existing`/claims: ch.14 `:82-85`, §17; admission and holds: ch.14 `:93`, 0005 §5; import rule +
   (b): AGENTS.md `:121-122`; modes `0600`/`0700`: ch.14 `:87`; redaction: ch.14 `:103-104`.
   "A refusal never blocks opening GnuCash" → ch.14 `:110` (*A refusal blocks the user's bookkeeping*).
   I kept "Only rules produce splits" from the old file unchanged (AGENTS.md has no contrary rule;
   created-split rows come from rules/review).
6. **No-AI invariant** — worded exactly as the brief; terms defined with `paperless.py:419`,
   `trial.py:701`, `:878`, `paperless.py:13-14`, `_origin` `:326` (all re-read on this tree). The High item
   is reworded; SECURITY.md `:42-43` reworded to the same sentence.
7. **Components / gaps / exercise / severity** — ordering from the brief's list and ch.14 §14.3. "Little
   is built yet" points to 0005. `nox -s gate` runs against synthetic ledgers in temp dirs (ch.5 §5.1);
   `nox -s applier` appears only as a leftover (e). Severity Critical/High as the brief lists; Medium and
   Low adjusted (refusal row, reconciled flag removed, etc.). The bill-matcher *Known gaps* block is
   verbatim.
8. **Gate** — `./engine/nox.sh gate` run against this worktree: all 8 sessions green, typos OK,
   `docs_links: 154 relative links … 0 broken`, `adr_index: 0 problems`.

## Judgement calls

- Added "Driver and converter" and "The ledger's other writers" rows to *Who causes harm*, and a "Ledger's
  other writers" input (item 4): ch.14 §14.2 names both as trust boundaries; the brief's input list names the
  second.
- Added the *Known gaps* from ch.14 §14.4/§14.5 (edit lost under an open editor, self-consistent wrong file,
  orphaned claim, open items, review-file location). Not required verbatim by the brief, but "Known gaps"
  would otherwise stay silent on risks the design accepts, and a reviewer would report them.
- I described the diagram's "classify" with the tiers (`rules → kNN → LLM (tail)`), not 0005's wording
  exactly. The bill matcher sits beside classify in the code; I did not add a "link bills" box because the
  brief's list for the diagram does not have one.
- Line numbers are cited in the file only where the brief asked for them (the no-AI definitions). Everywhere
  else I used symbols and file names, which do not rot.
- I cannot see `T2-threat-model` patterns (harness-side); not relevant to the content.

## Rejected alternatives

- Minimal patch (swap GnuCash terms in place): rejected. The brief's invariant ("describes the design the
  code is built to") is violated by every section; a swap would leave `Statement admission` describing
  downloads, so I rewrote the sections. Cost: 299 insertions / 160 deletions in one file (`git diff --stat`).
- Dropping the old kNN/LLM abstention wording: kept, because the cascade is unchanged under 0005 §6.

## Forced refutation (no test, docs-only)

- **(a) Genuine red?** Yes, for the deterministic check. On `80f10c1` the criterion-2 grep returns 41 lines
  (re-run on `HEAD:` before editing: the unpatched file contains `:5` proposal 0001, `:26` GnuCash book/`$EDITOR`, `:53`
  `$XDG_RUNTIME_DIR`, `:224` "No-AI mode makes no network connection"). Patched: 11 lines, all (a)–(e).
  Reverting the patch brings the 41 back.
- **(b) Production path?** There is no test; the file is read against code. I re-read each cited code line
  (paperless.py `:13-14`, `:326`, `:419`; trial.py `:701`, `:878`; classifier.py gates; stubs' sizes).
- **(c) Fixture includes the fault?** N/A (no fixture). The grep is run over the real file.

Human check at sign-off: the prose accuracy of the rewrite against 0005 and ch.14 is a reading check; no gate can prove it.
C4-verify will report UNVERIFIABLE (77), as the brief expects.

## For the PR body (brief's instruction)

- Name the known follow-up: the rest of SECURITY.md (opening `:3`, `:14-17`, *Scope* `:73-82`) is still the
  GnuCash design; ask the human to open an issue.
- `Refs #140` (kNN-gate wording) and the #145 issue; Motivation section first.
