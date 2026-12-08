# Adversarial review: issue 113 / github-setup-onto-ledger

I tried to refute the evidence, the fix and the verdict. I could not refute the patch on any criterion. I found one wording gap, and the brief's own enumerated list causes it.

## Evidence (re-run at `$PDCA_TARGET`)

- **Criterion-1 grep, red→green: holds.** I ran the grep on the pre-fix base `129bbf4` (= `80f10c1`) and got **35** lines, the number the brief states. Post-patch it returns **1** line: `.github/PULL_REQUEST_TEMPLATE.md:17`, which names "the one-off GnuCash conversion (B1, proposal 0005 §14)" as such. That is the allowed exception. `proposal 0005:2602` is "### 14. Converting the GnuCash book", and `noxfile.py:9-14` confirms that the `applier` session now exists only for the GnuCash-era tests kept until B1. The grep is a real red→green on the production files, not on a copy. It is not a tautology: the pattern is the brief's frozen pattern, and every `Defect` location changed. (To run the red side I took a `git stash` round-trip in the target. Afterwards I confirmed that `git diff` is byte-identical to `patch.diff` and that the stash list is empty.)
- **Criterion 5: holds.** `python3 -I -m unittest discover -s .github/triage` runs 137 tests, all OK, on Python 3.14.4. The `sev:critical` description is now exactly 100 characters, which is the limit. `test_triage_priority.py:615` pins `<= 100`, so it passes by 0 characters of margin, but it does pass. C4-ci is green, including typos, `docs_links.py` (0 broken) and `adr_index.py` (`gate-logs/C4-ci.log`). C4-verify is UNVERIFIABLE (77), as the brief's *Falsifiability* says it would be (`gate-logs/C4-verify.log:10`). That is the harness's path classifier and not a defect.
- **Templates are well-formed.** All three `.github/ISSUE_TEMPLATE/*.yml` files parse with `yaml.safe_load`. The new link targets `docs/design/adr/0006-securities-and-foreign-currency-in-scope.md` and `docs/design/proposals/draft/0004-rules-first-mined-from-history.md` exist. No workflow or script reads the removed `backend` field id or the renamed `gnucash` → `handoff` field id. A repo-wide grep finds no consumer.

## Attempts to break the fix

- **Removing `area:launcher` from `labels.json`: could not break it.** The schema's area set is rebuilt from `labels.json` (`.github/triage/triage_priority.py:111`). Suppose an issue already carries `area:launcher` (only closed #73 does). The bot keeps existing areas without re-adding them (`triage_priority.py:442-446`), so `validate_plan`'s "labels outside the scheme" check (`:654-656`) never sees `area:launcher`. With `"*"` as the only owner, the owner lookup (`:476-478`) falls back to `"*"`. No crash path.
- **Override meaning and floors (criterion 4): unchanged in effect.** The ADR's worked example now reads "The owned file is replaced without the compare-before-exchange check … plus the booking-integrity override" (`docs/design/adr/0003-issue-priority-and-automated-triage.md:116`). The restated override (`:70`) no longer has the catch-all "corrupt a book" that the old example relied on. The example still lands on P1, though: critical/edge is already P1 in the table (`:56`), so the override does not move it.
- **Scope sentence (criterion 2): matches 0005 §1** (`docs/design/proposals/draft/0005-beancount-ledger.md:94-110`). The new text in `enhancement.yml:11-19` names the same split: what the driver does, and what the user keeps (chart, commodities, balance assertions, prices, non-statement transactions). It names no institution or plugin. `config.yml` has no driver URL, as the brief requires.

## Findings

- NEEDS-HUMAN [human] — **The writer lock and a non-loading ledger lost their place in the `critical` wording.** The old `critical` row named "the book is corrupted, written under a live GnuCash session, or its lock broken" (pre-fix `prompt.md:16`, ADR `:35`). The ledger restatement (`.github/triage/prompt.md:16`, `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`) has no counterpart for two threats in ch.14 §14.3:
  - "Two Autobook runs write at once … the second replace discards the first batch", whose mitigation is the writer lock (`docs/design/architecture/14-threat-model.md:71`);
  - "A written batch that does not load as intended" (`:75`).

  The override (`prompt.md:52`, ADR `:70`) also dropped "corrupt a book" without naming a ledger equivalent.

  Concrete case: an issue titled "`autobook undo` runs without taking the writer lock". It matches word-for-word the `major` wording "a safety check is off or can be bypassed without a wrong booking yet" (`prompt.md:17`). That gives major/edge = P2 unless the model reasons through to "lose a transaction" and sets `booking_integrity`. The old text would have read it as critical ("its lock broken"). The repo's own rubric lists "an `apply` or `undo` that runs without the writer lock" as a recurring defect class.

  The patch follows the brief's enumerated critical list exactly, and that list omits both items. So this is a question about the brief, not a builder slip. A human should decide whether to add "an `apply` or `undo` runs without the writer lock" (and possibly "a written batch leaves the ledger not loading") to `critical`/`booking_integrity`, or to accept the narrower wording. Low stakes: the consequence ("lost") is still listed.

Apart from that bullet, I could not refute the fix after attacking the grep evidence, the triage suite, the label-length limit, the template YAML and links, the `area:launcher` removal path, the override floors and the scope sentence.

<!-- pdca:leaf-complete -->
