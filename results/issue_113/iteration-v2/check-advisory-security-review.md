# Advisory security review — issue 113 / github-setup-onto-ledger

**Attacker-reachable inputs this diff touches: none in Autobook's threat model.** The diff changes only wording in the issue templates, the PR template, the triage bot's prompt, labels and messages, a workflow comment, and ADR-0003. None of it runs on statement files, memos, model output, rule packs, the review file or paperless data (`.oss-scanner/threat_model.md`, *Where untrusted input enters* 1–8). One untrusted input sits next to the changed code: the text of public GitHub issues, which the triage bot reads (ADR-0003 §5). The diff changes no code on that path, only prose around it.

## What I checked

- **The pre-send check is unchanged.** Only the comment above `_ACCOUNT_PATH` changes (`.github/triage/triage_priority.py:577-581`). The regex itself (`:582+`) and `_SECRETS` are untouched, so an issue holding a checksum-valid IBAN, a credential or a German or English account path is still held back before any model call. I ran `python3 -I -m unittest discover -s .github/triage` (Python 3.14.4): 137 tests, OK. That includes the held-back cases (`not sent to the model (iban)`).
- **The held-back message still does not echo the match.** The new `account` text at `triage_priority.py:610-614` names only the kind of data ("a ledger account path") and never the matched string. It still asks the reporter to edit the original out of the issue history.
- **The schema change does not widen what is sent.** The `severity` reason description at `triage_priority.py:127-128` (book → ledger; this closes a carry-forward finding) changes only the description of a schema field. The model receives no extra issue data.
- **The privacy override keeps its scope.** The `security_or_privacy` flag (`.github/triage/prompt.md:53`) and its P1 floor (ADR-0003 `:71`) are unchanged. The `sev:critical` list still names "a raw memo, IBAN, account name, document content or credential leaves the machine" (`prompt.md:16`, ADR-0003 `:35`).
- **The templates leak nothing and stay neutral.** `bug.yml` keeps the security-policy redirect for "a wrong or unapproved write to the ledger" (`bug.yml:16`). `config.yml` keeps the private security link (`config.yml:4-6`). The new parsing link names no bank, plugin or institution, and gives no URL for the driver. The synthetic examples in the comment (`Expenses:Medical`, `Ausgaben:Arzt`) are not real data.
- **The PR-template checkbox wording is fine.** `PULL_REQUEST_TEMPLATE.md:17` still tells contributors to use "Docker test environment, synthetic data", and the hygiene checkbox at `:19` is kept.

## Findings

- Low (*Low*: wording in triage text; no Autobook data path) — `.github/triage/prompt.md:16`, `:52` and `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. **Input:** a public issue that reports a concurrency or failed-rollback bug, written by any GitHub user. **What goes wrong:** the restated `sev:critical` list and `booking_integrity` flag lose two cases the GnuCash text covered:
  1. a write without the writer lock. This replaced "written under a live GnuCash session, or its lock broken". See ch.14 `docs/design/architecture/14-threat-model.md:72`: two runs both pass the compare, and the second replace discards the first batch.
  2. a written batch that fails read-back or assertions but stays in the ledger. This replaced "the book is corrupted". See ch.14 `:77`, `:79`.

  The new text covers only "replaced without the write being compared" and "reported applied without a read-back". A synthetic issue shows the gap: "Running `autobook apply` twice in parallel: the second run's replace drops the first batch's entries, and both report success." The model can now place this outside `booking_integrity` (the old "lock broken" / "lose a transaction" reading is gone), so the P1 floor for `reach:edge` no longer applies and the issue can land at P2. "Lose a transaction" arguably still covers it, but the anchor is weaker. The brief listed which ledger-terms items to use and does not include these two, so this is a question of whether the brief's list was complete, not a builder slip. The brief's criterion 4 says the overrides' meaning is unchanged; adding "run without the writer lock" and "leave a batch in the ledger that failed its read-back or assertions" to both files would keep that promise.
- NEEDS-HUMAN [human] — `.github/triage/prompt.md:16` / `docs/design/adr/0003-issue-priority-and-automated-triage.md:35`, `:70`. Decide whether the restated `sev:critical` and booking-integrity wording should also name (a) an `apply`, `undo` or `decide` run without Autobook's writer lock (ch.14 `14-threat-model.md:72`; AGENTS.md idempotency) and (b) a batch left in the ledger after a failed read-back or assertion (ch.14 `:77`, `:79`). These are the ledger equivalents of the dropped "lock broken" and "book corrupted". Without them, the meaning of the P1-floor override narrows a little, which criterion 4 rules out. The brief prescribed the list, so the decision is a scope call on the brief, not a builder defect.

## Notes (not findings)

- The rubric itself, `.oss-scanner/threat_model.md`, still describes the GnuCash design: its severity scale is written in `SESSION_*`, `num`, reconciled-flag and Imbalance terms. That file is being updated under #145, outside this diff's scope, so I did not raise it. I applied its severity scale by meaning (as in "a booking … differs from what they approved"), not by its GnuCash mechanics.
- The criterion-1 grep and the C4-ci gate are the builder's and the gates' concern. C4-ci passed (`gate-logs/C4-ci.log`). The triage suite is outside `nox -s gate`, so I re-ran it above.

Nothing else found. This is wording only: no Autobook input path, money path, ledger write or model payload changes, and the triage bot's local pre-send checks are unchanged and their tests pass.

<!-- pdca:leaf-complete -->
