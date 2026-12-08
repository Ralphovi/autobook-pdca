## Summary
**User impact:** Anyone opening an issue is still asked about the old GnuCash setup: the bug form wants a GnuCash version and a "book backend", a contact link sends them to the GnuCash bug tracker, and the enhancement form says securities and foreign currency are "permanently out of scope", which is no longer true. The bot that labels new issues also judges them against parts of Autobook that no longer exist, so issues can be filed, scoped and prioritised against the wrong design.

This PR rewrites the issue forms, the pull-request checklist, the triage bot's rules and messages, and ADR-0003 so they describe the Beancount ledger design in force today. It changes no behaviour of Autobook itself.

Reported in [#113](https://github.com/Ralphovi/autobook/issues/113).

## Motivation
The issue forms and the triage bot are where a reporter and a triager first meet the project's scope. While they describe GnuCash, every new issue starts from a scope Autobook no longer has: a reporter fills in fields that no longer apply or skips a feature request that is now in scope, and the bot files a ledger problem under an area that is gone. Fixing one template does not help, because the forms, the bot's prompt and labels, and the ADR they implement must agree.

## What to look at
- **The three issue forms** (bug, enhancement, contact links): read them as a new reporter would. The scope text now reads "OFX statements in, transactions out", securities and foreign currency are in scope in phases, and a wrong amount, date or FITID in the OFX file is sent to the converter (the driver, a separate project). No bank, plugin or institution is named.
- **The triage bot's rules** and **ADR-0003**: the same severity, reach and area rules, reworded for the ledger. They must say the same thing as each other.
- **Two area definitions change on purpose:**
  - the `correlator` area no longer lists scheduled transactions, because proposal 0005 drops them and recurring debits are ordinary rule candidates;
  - the `launcher` area is removed, because there is no launcher any more and sequencing belongs to the driver.
  No label is renamed, so labels already on issues stay valid.
- **To try it:** open the "New issue" chooser on this branch, or run the grep under *Verification* on `main` and on this branch.

### Follow-ups for a maintainer (label objects on GitHub)
The triage workflow creates missing labels but never edits or deletes existing ones (`.github/triage/labels.json:2`), so the GitHub label objects need updating by hand after merge:

```
gh label delete area:launcher
gh label edit sev:critical --description "Unapproved, wrong, duplicated or lost entry; unverified write; other file changed; float money; leak"
gh label edit area:book --description "Ledger package: reader, writer, read-back, assertions, undo (5.3)"
gh label edit area:contracts --description "JSON contracts between the pipeline and the ledger package (architecture 5.1)"
gh label edit reach:common --description "Normal use with an ordinary ledger, statement and configuration triggers it (ADR-0003)"
gh label edit reach:edge --description "Needs an unusual ledger, statement, model backend, configuration or timing (ADR-0003)"
```

Only closed #73 carries `area:launcher`.

## Root cause
The intake and triage artifacts were last changed before proposal 0005 moved Autobook from GnuCash to a Beancount ledger, and nothing ties their wording to the design documents. ADR-0003 (still Proposed) and the bot's prompt carried the same GnuCash terms: book process, launcher, live GnuCash session, reconciled flag, GnuCash account path.

## Fix
- `.github/ISSUE_TEMPLATE/enhancement.yml`: the scope follows proposal 0005 §1 and links 0005 (with 0002 and 0004), ADR-0006 and `docs/design/architecture/`. "Does GnuCash already do this?" becomes "Does the ledger, Fava or the driver already do this?" (field id `gnucash` → `handoff`).
- `.github/ISSUE_TEMPLATE/config.yml`: the GnuCash link is gone. The parsing link becomes "Wrong data in the OFX file", pointing to ofxstatement as the converter framework.
- `.github/ISSUE_TEMPLATE/bug.yml`: "write to the ledger"; the stages follow the building blocks in architecture ch.5; Versions asks for Beancount; the "Book backend" field is removed.
- `.github/PULL_REQUEST_TEMPLATE.md`: the `nox -s applier` / `nox -s live` checkbox applies to the export half of the one-off GnuCash conversion (B1) or to paperless.
- `.github/triage/prompt.md` and `labels.json`: the product description follows proposal 0005 §3. `critical` is restated in ledger terms from the threat model (ch.14 §14.3): an unapproved, wrong, duplicated or lost entry; a write reported applied without read-back; a ledger file other than the owned file, or an entry Autobook did not create, changed; the owned file replaced without the compare-before-exchange check. Reach says "ledger", and the edge example names ledger plugins rather than GnuCash storage backends. Areas are restated as above.
- The `booking_integrity` override is reworded the same way in the prompt and in ADR-0003. Its meaning and its P1 floor are unchanged. It now names the compare-before-exchange case explicitly, so ADR-0003's worked example for that case really reaches P1.
- `.github/triage/triage_priority.py` and `.github/workflows/triage-priority.yml`: comments, the severity field description sent to the model, and the held-back message say "ledger account path" / "ledger". The account-path regex `_ACCOUNT_PATH` is not touched; it already covers Beancount's default roots and the German names.
- `docs/design/adr/0003-issue-priority-and-automated-triage.md`: the same restatement. The worked examples become ledger cases and keep their severity, reach and priority. The decision (two dimensions, the P0–P3 table, the overrides' meaning and floors, the bot's job split) is unchanged.

## Verification
- **Claim:** no GnuCash-era scope is left in the intake and triage files, apart from naming the one-off GnuCash conversion as such.
  - **Checked:** `git grep -n -i -E 'gnucash|book process|applier|launcher|exporter|scheduled.transaction|reconciled.flag|book backend|SESSION' -- .github/ISSUE_TEMPLATE .github/PULL_REQUEST_TEMPLATE.md .github/triage .github/workflows/triage-priority.yml .github/workflows/triage-new-issue.yml docs/design/adr/0003-issue-priority-and-automated-triage.md`. On `main` (`80f10c1f4861d25805ffd1cb98cec835aa978e55`) it returns 35 lines. On this branch it returns 1 line, `.github/PULL_REQUEST_TEMPLATE.md:17`, which names the B1 conversion.
- **Claim:** the forms describe the ledger design.
  - **Checked:** `.github/ISSUE_TEMPLATE/enhancement.yml:11-31` against proposal 0005 §1 (`docs/design/proposals/draft/0005-beancount-ledger.md:94`) and ADR-0006. `enhancement.yml:51-54` is the handoff field. `config.yml:7-9` is the OFX link. `bug.yml:42-53` lists the stages against `docs/design/architecture/05-building-block-view.md:24-30`.
- **Claim:** the bot and ADR-0003 agree, and the priority rules are unchanged.
  - **Checked:** `.github/triage/prompt.md:16`, `:25-26`, `:35`, `:41-42` and `:52` against ADR-0003 `:35`, `:44-45`, `:50`, `:70`, and against the threat model rows (`docs/design/architecture/14-threat-model.md:66-112`). ADR-0003 worked examples `:114-116` keep their severity, reach and priority. `_ACCOUNT_PATH` and `compute_priority` in `triage_priority.py` are unchanged.
- **Test:** `.github/triage/test_triage_priority.py`, run as CI does (`python3 -I -m unittest discover -s .github/triage`): 137 tests, OK. This suite reads the real `prompt.md` and `labels.json` into the bot's schema, so it guards against the area change breaking the bot. It is a regression guard, not a red→green test: this change is wording, and the grep above is the before/after check. `nox -s gate` passes, including typos, docs links and the ADR index (ADR-0003 stays Proposed).

Fixes #113
