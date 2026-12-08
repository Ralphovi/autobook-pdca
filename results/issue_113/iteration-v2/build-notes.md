# Build notes — issue 113 / github-setup-onto-ledger (iteration 2)

Target: Ralphovi/autobook @ main (`80f10c1`), worktree `autobook.pdca-wt-l0`. This slice only changes wording. No behaviour changes, and `_ACCOUNT_PATH`, the priority table, the overrides' meaning and floors, and the job split are untouched.

## Iteration 2 — the carry-forward and what I did

I started from the v1 patch (`iteration-v1/patch.diff`), which the sign-off accepted on substance, re-applied it unchanged and made only the two changes the carry-forward asked for:

1. **`reach:edge` label: "backend" was ambiguous** (`.github/triage/labels.json:11`). It now reads "Needs an unusual ledger, statement, **model backend**, configuration or timing (ADR-0003)", which is 85 characters, under GitHub's limit of 100 (`test_label_descriptions_fit_github_limit`). The label now uses the same term as `prompt.md:26` and ADR-0003 `:45`, where "model backend" names the LLM backend and "plugins" sits inside the ledger's parentheses. A manual triager can no longer read it as a retired GnuCash storage backend. **Human follow-up:** the workflow never edits an existing label (`labels.json:2`), so the GitHub label needs `gh label edit reach:edge` (and `reach:common`, which v1 already restated), listed below.
2. **`triage_priority.py:127`** in the verdict schema's `severity` description, sent with every classify call: "user's **book** or data" is now "user's **ledger** or data". The one-word change made the line 98 columns, over the repo's ruff `line-length = 96` (`pyproject.toml:50`). So I wrapped it as an implicit concatenation (`:127-128`). The string the model receives is the same as before apart from book→ledger. The gate's lint session does not cover `.github/` (the file already has 76 ruff findings on `main`), but I checked that the edit adds none: `ruff check` reports 76 findings on `HEAD:triage_priority.py` and 76 after the patch.

**Declined, with reason:** the remaining bare "book" strings are in `.github/triage/test_triage_priority.py` (`:36`, `:646`, `:902`, `:1010`, e.g. "Whether the book is XML or SQL."). They are synthetic model replies in test fixtures. They shape no intake or triage, and the brief scopes the test file as a regression guard, not something to edit. Changing them would churn the suite for nothing. `area:book` as a label *name* stays, per the brief: renaming it would orphan the labels already on issues.

## What changed (post-patch line numbers, worktree)

- `.github/ISSUE_TEMPLATE/enhancement.yml:11-31`: the scope now follows 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:94`). OFX statements come in, and approved lines are written to one owned file of the user's Beancount ledger. The chart of accounts, commodities, assertions, prices and transactions that do not come from statements stay with the user, the ledger, Fava or the driver ("a separate project", no URL). Securities and foreign currency are in scope in phases (ADR-0006). The template links 0005, with 0002 and 0004 as 0005 lists them, plus `docs/design/architecture/`. The field `gnucash` becomes `handoff`: "Does the ledger, Fava or the driver already do this?" (`:51-54`).
- `config.yml:7-9`: the GnuCash link is dropped and the security link kept. There is one parsing link: an amount, date or FITID that is wrong in the OFX file is the converter's (the driver's) to fix, and `kedder/ofxstatement` is named as the converter framework. It names no bank, plugin or institution (#152), and gives no URL for the driver.
- `bug.yml:16` now says "write to the ledger". The stage options (`:42-53`) follow ch.5's blocks (`05-building-block-view.md:24-30`), including "Statement input / admission (OFX files)", "Ledger (reader, or writer writing to the owned file)" and "The autobook command line". "Versions" asks for Autobook, Beancount, Python and OS. The *Book backend* field is removed.
- `PULL_REQUEST_TEMPLATE.md:17`: the box now covers a change to the export half of the B1 conversion (0005 §14) or to paperless. This line is the only grep hit left, and it names the one-off conversion as such.
- `.github/triage/prompt.md`:
  - `:1` follows 0005 §3.
  - `:16` restates `critical` from ch.14 §14.3 (`14-threat-model.md:66-112`).
  - `:25-26` uses ledger wording. The storage-backend example is dropped, and "model backend" is kept.
  - `:35` drops "scheduled transactions" from `correlator`. This is a deliberate change to the area's definition, and **the PR body must name it**.
  - `:41-42` restates `contracts` and `book`. The `launcher` line is removed.
  - `:52` restates `booking_integrity` in ledger terms. Its meaning and the P1 floor are unchanged.
- `labels.json`: the descriptions at `:4` (`sev:critical`, exactly 100 characters), `:10-11` (reach), `:23` (`area:contracts`) and `:24` (`area:book`) are restated, and `area:launcher` is removed.
- `triage_priority.py:10`, `:127-128` and `:577-581` (comment), `:610-611` (held-back message), and `triage-priority.yml:17`: "ledger account path", with `Expenses:Medical` and `Ausgaben:Arzt` as examples.
- ADR-0003 (status stays **Proposed**): `:20`, `:23`, `:35`, `:44-45`, `:50`, `:70`, `:94`, `:114-116` and `:127` are restated. The worked examples are now ledger cases, each with its original severity, reach and priority. The decision is unchanged.

## Verification (run this iteration)

- **Criterion 1 grep:** 35 lines on `HEAD` (= `origin/main` `80f10c1`, run as `git grep … HEAD -- …`), 1 line in the patched worktree (`PULL_REQUEST_TEMPLATE.md:17`, which names the B1 GnuCash conversion). Red→green.
- **Criterion 5:** `python3 -I -m unittest discover -s .github/triage -v` (Python 3.14.4) ran 137 tests, all OK.
- **`engine/nox.sh gate`** with `PDCA_WORKTREE` set to this worktree: gate, fmt, lint, types, test-3.14, licences-3.14, typos and docs all succeed. The docs session covers `docs_links` (0 broken) and `adr_index` (7 ADRs, 0 problems).
- The patch reverse-applies cleanly to the worktree (`git apply -R --check`), and `test_triage_priority.py` is unchanged.
- **Commit-ready:** the target's pre-commit config is the secret guard (forbid machine-local files, plus gitleaks). The patch adds no credentials or machine-local files. Formatting and lint are covered by the gate's fmt and lint sessions, plus the ruff count check above for `.github/`.
- C4-verify reports UNVERIFIABLE by design (brief, *Falsifiability*). Criteria 2–4 are checked by reading.

## Refute-your-own-test

- **(a) Genuine red?** The binding check is the criterion-1 grep. Run against `HEAD` with no patch it returns 35 lines (red); with the patch it returns 1 allowed line (green). The unit suite binds label edits: in v1 a `sev:critical` wording over 100 characters failed `test_label_descriptions_fit_github_limit`. The suite cannot detect GnuCash wording; the brief accepts that.
- **(b) Production path?** Yes. The suite imports the real `triage_priority.py`, including `verdict_schema` with the changed string, and reads the real `labels.json`, from which `area_names` builds the schema enum, and `prompt.md`. Nothing is mocked there, and the grep reads the real files.
- **(c) Fixture includes the fault?** Yes. The grep runs over the real nine files on `HEAD`, which contain all 35 GnuCash-era lines. Nothing is curated out.

## Ruled out

- Renaming `area:book`: it would orphan labels already on issues (brief).
- Naming a bank or plugin in `config.yml`: forbidden by #152.
- A new wording-pinning test: the brief names none, and it would pin prose.
- Shortening the schema sentence to fit 96 columns instead of wrapping it: that changes the model-facing text beyond book→ledger. Wrapping is a +1-line diff with an identical string.

## Human follow-ups (tracker actions, not in the patch; list them in the PR body)

```
gh label delete area:launcher
gh label edit sev:critical --description "Unapproved, wrong, duplicated or lost entry; unverified write; other file changed; float money; leak"
gh label edit area:book --description "Ledger package: reader, writer, read-back, assertions, undo (5.3)"
gh label edit area:contracts --description "JSON contracts between the pipeline and the ledger package (architecture 5.1)"
gh label edit reach:common --description "Normal use with an ordinary ledger, statement and configuration triggers it (ADR-0003)"
gh label edit reach:edge --description "Needs an unusual ledger, statement, model backend, configuration or timing (ADR-0003)"
```

(The brief lists four label actions. The two `reach:*` edits follow from criterion 3 and from the carry-forward, since the workflow never edits an existing label.)

PR body: a Motivation section first, then Problem and Change. It must name the change to the `correlator` area's definition and list the label actions above. Commits need `-s` (DCO). Nothing is pushed and no PR is opened.
