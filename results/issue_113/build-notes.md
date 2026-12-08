# Build notes — issue 113 / github-setup-onto-ledger (iteration 3)

Target: Ralphovi/autobook @ main (`80f10c1`), worktree `autobook.pdca-wt-l0`. This slice only changes wording. No behaviour changes, and `_ACCOUNT_PATH`, the priority table, the overrides' floors and the job split are untouched.

## Iteration 3: the carry-forward and what I did

I re-applied the v2 patch (`iteration-v2/patch.diff`) unchanged and made one change, the one the carry-forward asked for. Comparing `patch.diff` with `iteration-v2/patch.diff` shows only these two `+` lines (and their blob hashes):

- **C5: a bypassed compare-before-exchange check was missing from both booking-integrity definitions.** v2 listed "the owned file replaced without the compare-before-exchange check" as `critical` (`prompt.md:16`, ADR `:35`). Its worked example (ADR `:116`) promised "critical / edge, plus the booking-integrity override → P1". The override definition did not name that case, though. The model sets `booking_integrity` from `prompt.md:52`, and `compute_priority` (`.github/triage/triage_priority.py:219`) applies the P1 floor only when the flag is set. So a model that read the definition literally could leave a deferred critical/edge case at P2, and the ADR example would be wrong. Both definitions now read:
  - `.github/triage/prompt.md:52`: "…lose a transaction, skip the read-back, **replace the owned file without the compare-before-exchange check**, or change a ledger file other than the owned file or an entry Autobook did not create."
  - `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`: the same wording, so the ADR and the bot agree (criterion 4).

  **Is this a change of meaning? No. It completes the restatement.** The pre-fix override ended "corrupt a book or set the reconciled flag" (`prompt.md:53` / ADR `:70` on `80f10c1`). In GnuCash, the integrity of the whole book was the thing protected. Under 0005 that protection is split three ways: only the owned file is written, no entry Autobook did not create is touched, and the owned file is only exchanged after the compare (ch.14 §14.3, `docs/design/architecture/14-threat-model.md:66-112`). v2 restated the first two and left out the third. That made the restatement narrower than the old "corrupt a book". With the third added, the override covers what "corrupt a book" covered. The P1 floor is unchanged, and `triage_priority.py` is not touched by this change.

Nothing else from v2 changes. The other carry-forward items (the `reach:edge` "model backend" wording and `triage_priority.py:127` book→ledger) were already done in v2 and are kept.

**Not done here (deferred to the human per `deferred-findings.json`):** naming the writer lock and "a batch left in the ledger after a failed read-back or assertion" in the `critical` and override wording. The reviewer marked these as a scope call on the brief, not build work. I did not widen the lists beyond the carry-forward.

## What changed overall (post-patch line numbers, worktree)

- `.github/ISSUE_TEMPLATE/enhancement.yml:11-31`: the scope now follows 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:94`). Securities and FX are in scope in phases (ADR-0006). The template links 0005 with 0002 and 0004, plus `docs/design/architecture/`. The field `gnucash` becomes `handoff`, "Does the ledger, Fava or the driver already do this?" (`:51-54`).
- `config.yml:7-9`: the GnuCash link is gone. The parsing link now says the OFX data is the converter's (the driver's), with ofxstatement as the converter framework. It names no institution and gives no driver URL.
- `bug.yml:16`, `:42-53`, `:61-62`: the text says "write to the ledger", and the stages follow ch.5 (`05-building-block-view.md:24-30`). Versions now asks for Beancount instead of GnuCash. The Book backend field is removed.
- `PULL_REQUEST_TEMPLATE.md:17`: the checkbox now covers the B1 conversion's export half or paperless. This is the only grep hit left, and it names B1 as such.
- `.github/triage/prompt.md`:
  - `:1` follows 0005 §3.
  - `:16` restates `critical` from ch.14 §14.3.
  - `:25-26` are the reach lines.
  - `:35` drops scheduled transactions from `correlator`. This is a deliberate change to the area definition, and **the PR body must name it**.
  - `:41-42` restate contracts and book, and launcher is removed.
  - `:52` is the override, as above.
- `labels.json:4`, `:10-11`, `:23-24`: the descriptions are restated, and `area:launcher` is removed.
- `triage_priority.py:10`, `:127-128`, `:577-581`, `:610-611` and `triage-priority.yml:17`: "ledger account path" and "ledger".
- ADR-0003 (still **Proposed**): `:20`, `:23`, `:35`, `:44-45`, `:50`, `:70`, `:94`, `:114-116` and `:127` are restated. The worked examples keep their severity, reach and priority.

## Verification (re-run this iteration)

- **Criterion 1 grep:** `git grep … HEAD -- <the nine paths>` returns 35 lines. In the patched worktree it returns 1 line, `.github/PULL_REQUEST_TEMPLATE.md:17`, which names the B1 GnuCash conversion. Red→green.
- **Criterion 5:** `python3 -I -m unittest discover -s .github/triage` (Python 3.14) ran 137 tests: OK.
- **`engine/nox.sh gate`** with `PDCA_WORKTREE` set to this worktree: all 8 sessions succeeded (gate, fmt, lint, types, test-3.14, licences-3.14, typos, docs). `docs_links` found 0 broken links in 153. `adr_index` checked 7 ADRs with 0 problems.
- **Target commit hooks:** `pre-commit run --files <changed files>` passed (forbid machine-local files: skipped; gitleaks ×2: passed). The new lines are prose in Markdown, so ruff is not affected.
- `git apply -R --check patch.diff` succeeds. `test_triage_priority.py` is unchanged from `HEAD`. A copy is in the bundle at `.github/triage/test_triage_priority.py`, as the brief names it.
- C4-verify will report UNVERIFIABLE by design (brief, *Falsifiability*).

## Refute-your-own-test

- **(a) Genuine red?** Yes, for the binding check. The criterion-1 grep returns 35 lines on unpatched `HEAD` (red) and 1 allowed B1 line with the patch (green). The triage suite is a regression guard, not a red→green test. It cannot see wording, so it is green before and after, which is what the brief accepts. This iteration's change (the override wording) is not pinned by any test. It is checked by reading: prompt `:52` and ADR `:70` now name the case behind ADR example `:116`.
- **(b) Production path?** Yes. The suite imports the real `triage_priority.py` and reads the real `labels.json` and `prompt.md`. Nothing is mocked. The grep reads the real files.
- **(c) Fixture includes the fault?** Yes. The grep covers all nine real paths on `HEAD`, including every GnuCash-era line. Nothing is curated out.

## Ruled out

- Renaming `area:book`: that would orphan labels already on issues.
- Naming a bank or plugin: forbidden by #152.
- A test that pins the wording: the brief names none, and it would pin prose.
- Adding the writer lock or failed read-back cases to the override: that is deferred to the human (see above) and outside this carry-forward.

## Human follow-ups (tracker actions; list them in the PR body)

```
gh label delete area:launcher
gh label edit sev:critical --description "Unapproved, wrong, duplicated or lost entry; unverified write; other file changed; float money; leak"
gh label edit area:book --description "Ledger package: reader, writer, read-back, assertions, undo (5.3)"
gh label edit area:contracts --description "JSON contracts between the pipeline and the ledger package (architecture 5.1)"
gh label edit reach:common --description "Normal use with an ordinary ledger, statement and configuration triggers it (ADR-0003)"
gh label edit reach:edge --description "Needs an unusual ledger, statement, model backend, configuration or timing (ADR-0003)"
```

The PR body should open with a Motivation section, then Problem and Change. It must name the change to the correlator area's definition and list the label actions above. Commits need `-s` (DCO). Nothing has been pushed and no PR has been opened.
