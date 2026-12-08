# Build notes — issue 113 / github-setup-onto-ledger

Target: Ralphovi/autobook @ main (`80f10c1`), worktree `autobook.pdca-wt-l0`. Wording-only slice; no behaviour changed, `_ACCOUNT_PATH` untouched.

## What changed (post-patch line numbers)

- `.github/ISSUE_TEMPLATE/enhancement.yml:11-31` — scope restated per 0005 §1 (`0005-beancount-ledger.md:94`): OFX in, owned Beancount file out; chart of accounts, commodities, assertions, prices and non-statement transactions are the user's; the driver is "a separate project" (no URL). Securities/FX in scope in phases (ADR-0006). Links 0005, with 0002 and 0004 as 0005 lists them (`0005:3436-3447`), and the architecture directory. Field `gnucash` → `handoff`, "Does the ledger, Fava or the driver already do this?" (`:51-54`).
- `config.yml:7-10` — GnuCash link dropped, security link kept. One parsing link: a wrong amount/date/FITID in the OFX is the converter's (the driver's); `kedder/ofxstatement` named as the converter framework. No bank/plugin/institution name, no driver URL.
- `bug.yml:16` "write to the ledger"; stage options `:42-53` follow ch.5 (`05-building-block-view.md:24-30`) incl. "Ledger (reader, or writer writing to the owned file)" and "The autobook command line"; Versions asks Autobook, Beancount, Python, OS; *Book backend* field removed.
- `PULL_REQUEST_TEMPLATE.md:17` — the `nox -s applier`/`live` box applies to the B1 conversion's export half (0005 §14) or paperless. This is the one remaining grep hit, and it names the one-off conversion as such.
- `.github/triage/prompt.md:1` per 0005 §3; `:16` critical restated from ch.14 §14.3 (`14-threat-model.md:66-112`) — scheduled-transaction, GnuCash session/lock and reconciled-flag clauses dropped, "other ledger file / entry Autobook did not create / owned file replaced without compare-before-exchange" added; `:25-26` ledger wording, "backend" example dropped; `:35` correlator without scheduled transactions (deliberate area-definition change — **PR body must name it**); `:41-42` contracts/book restated; `launcher` line removed; `:52` booking_integrity restated (meaning and P1 floor unchanged).
- `labels.json:4,10,11,23,24` — `sev:critical`, reach, `area:contracts`, `area:book` restated; `area:launcher` removed. `sev:critical` is exactly 100 chars (limit pinned by `test_label_descriptions_fit_github_limit`; my first, longer wording failed it, so I shortened it).
- `triage_priority.py:10,576-580,609-612`, `triage-priority.yml:17` — "ledger account path"; comment cites `Expenses:Medical` / `Ausgaben:Arzt`.
- ADR-0003 (status still Proposed): `:20,:23,:35,:44-45,:50,:70,:94,:114-116,:127` restated; worked examples are ledger cases, each with its original severity, reach and priority. Decision, table, override meaning/floors, job split unchanged.

## Verification

- Criterion 1 grep: RED on `80f10c1` (35 lines per brief) → 1 line now (`PULL_REQUEST_TEMPLATE.md:17`, names the B1 GnuCash conversion).
- Criterion 5: `python3 -I -m unittest discover -s .github/triage` → 137 tests OK; `nox -s gate` (target's noxfile; includes typos, `docs_links.py`, `adr_index.py`, fmt, lint) → success. Formatter hooks: `nox -s fmt` is part of gate and passed; the touched files are YAML/MD/JSON/one Python comment/string.
- Criteria 2–4 are a reading check against the cited sources (no code behaviour). C4-verify is UNVERIFIABLE by design (brief *Falsifiability*).

## Refute-your-own-test (no new test; the existing suite is a regression guard)

- (a) Genuine red? The binding check is the criterion-1 grep: red on `main`, green now. The unit suite *did* go red once with my change (label-description length), so it does bind label edits.
- (b) Production path? The suite imports the real `triage_priority.py` and reads the real `labels.json` / `prompt.md`; nothing is mocked for that.
- (c) Fixture includes the fault? The grep runs over the real files. The unit suite cannot detect GnuCash wording, so wording correctness rests on human reading at sign-off.

## Ruled out

- Renaming `area:book` or other label names: would orphan labels on existing issues (brief).
- Quoting a bank/plugin in config.yml: forbidden by #152.
- Adding a test asserting no GnuCash words in intake: not asked; the brief names no new test, and a wording test would pin prose.

## Human follow-ups (tracker actions, not in the patch; list in the PR body)

```
gh label delete area:launcher
gh label edit sev:critical --description "Unapproved, wrong, duplicated or lost entry; unverified write; other file changed; float money; leak"
gh label edit area:book --description "Ledger package: reader, writer, read-back, assertions, undo (5.3)"
gh label edit area:contracts --description "JSON contracts between the pipeline and the ledger package (architecture 5.1)"
```

PR body: Motivation section first (memory convention), then Problem, Change; name the `correlator` area-definition change. Commits need `-s` (DCO). Not pushed, no PR opened.
