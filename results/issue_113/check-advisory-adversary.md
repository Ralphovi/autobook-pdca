# Adversarial review — issue 113 / github-setup-onto-ledger

I tried to refute the evidence, the fix and the verdict. All three held. **No NEEDS-HUMAN findings.**

## What I tried to break

- **Is the red→green real?** I re-ran criterion 1's grep myself. On `HEAD` (the pre-fix base `80f10c1`) it returns **35** lines. On the patched tree it returns **1**: `.github/PULL_REQUEST_TEMPLATE.md:17`, which names "the one-off GnuCash conversion (B1, proposal 0005 §14)". Criterion 1 allows exactly that. C4-verify reporting `unverifiable` (exit 77, `gate-logs/C4-verify.log`) is by design (brief *Falsifiability*), and the grep is the actual red→green check.
  - Could the grep pass for the wrong reason? I searched the same scope for a bare `book` outside the word "booking". What is left:
    - the label *name* `area:book`, kept on purpose so existing labels stay valid. Its description now says "Ledger package" (`.github/triage/labels.json:24`, `.github/triage/prompt.md:42`, ADR-0003 `:50`);
    - test fixtures in `test_triage_priority.py`, which the brief leaves out of scope.
  - The `triage_priority.py:127` "book" wording carried forward from round 1 is fixed: the schema text at `.github/triage/triage_priority.py:126-127` now says "ledger".
- **Regression guard.** `python3 -I -m unittest discover -s .github/triage` on Python 3.14.4 ran **137 tests, OK**. C4-ci (`nox -s gate`, typos and docs included) passes in `gate-logs/C4-ci.log`, with `adr_index: 7 ADRs, 0 problems`. ADR-0003 still says `status: Proposed` (`docs/design/adr/0003-issue-priority-and-automated-triage.md:4`).
- **Schema / area drift.** Removing `launcher` could leave the prompt, labels.json and the ADR disagreeing about which areas exist. That matters because labels.json feeds the bot's JSON schema through `area_names` (`.github/triage/triage_priority.py:110`). No test checks the prompt's area list against labels.json, so I compared the three sets by hand. They are **identical**. Nothing in the script or the `owners` table refers to `launcher`. `validate_plan` (`.github/triage/triage_priority.py:655-667`) checks only the labels the plan *adds*, so the `area:launcher` label left on closed #73 cannot break `apply`.
- **Label length limit.** The new `sev:critical` description is exactly 100 characters (`.github/triage/labels.json:4`), which is at GitHub's limit but not over it. All other descriptions are 86 characters or fewer.
- **Redaction comment vs. regex.** The new comment says Beancount's default roots are covered (`.github/triage/triage_priority.py:576-580`). I tested `Assets:`, `Liabilities:`, `Equity:`, `Income:`, `Expenses:` and `Ausgaben:Arzt` against `_ACCOUNT_PATH` (`:581-584`). All match, and the regex is unchanged, as criterion 3 requires.
- **Did the severity restatement drop a ledger-critical case?** I compared `prompt.md:16` and ADR-0003 `:35` with ch.14 §14.3 (`docs/design/architecture/14-threat-model.md:70-112`).
  - The best candidate was a bypassed **writer lock**, the ledger counterpart of the old "its lock broken". ch.14 `:72` says its effect is that "the second replace discards the first batch". That is a lost entry, which the critical text and the `booking_integrity` flag still cover ("or lost", "lose a transaction").
  - The round-2 gap is closed. "Replace the owned file without the compare-before-exchange check" is now in both override definitions (`.github/triage/prompt.md:52`, ADR-0003 `:70`). So the ADR's P1 example at `:116` really gets its floor.
- **Do the templates match the design?**
  - The `enhancement.yml` scope (`.github/ISSUE_TEMPLATE/enhancement.yml:11-19`) matches 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:96-110`). That covers the driver's role, the user's part (accounts, commodities, balance assertions, prices) and the links to proposals 0005, 0002 and 0004.
  - The `bug.yml` stage list (`.github/ISSUE_TEMPLATE/bug.yml:42-53`) follows ch.5's blocks (`docs/design/architecture/05-building-block-view.md:24-30`), including the ledger package and `cli.py`.
  - The config.yml link names no institution and gives no driver URL, as the brief requires.

## Not raised (settled by the brief or the rubric)

- The "Wrong data in the OFX file" contact link points to `kedder/ofxstatement` while its text says the fix belongs to the driver (`.github/ISSUE_TEMPLATE/config.yml:7-9`). A reporter may click through to the upstream tracker. The brief records this as a human decision made at Plan, so I am not reopening it.
- Deleting the `area:launcher` label and editing the label descriptions on GitHub are tracker actions for the human, as the brief lists them. They are not a defect in this diff.

**Verdict:** I tried to refute the grep evidence, the triage schema and area consistency, the label limits, the redaction regex claim, the coverage of the severity and override wording, and how well the templates match the design. I could not refute any of them.

<!-- pdca:leaf-complete -->
