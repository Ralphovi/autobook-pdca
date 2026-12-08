## Summary
**User impact:** Autobook's security promises were written for the old GnuCash design,
so they no longer matched how Autobook works or the code that ships. The security review
of every proposed change uses this document. Because it described the old design,
reviews could miss real problems in new ledger-writing code and could flag correct code.
It also told readers that running without AI means Autobook makes no network
connections. In fact, the paperless-ngx reader already connects to your paperless
instance.

This PR rewrites the reviewer-facing threat model for the current Beancount ledger
design (proposal 0005). It also states the no-AI privacy promise in the form the code
keeps, both there and in `SECURITY.md`.

Reported in [#145](https://github.com/Ralphovi/autobook/issues/145).

## Motivation
Every later change that touches statement admission, staging, the ledger writer or the
model adapter is reviewed against this file. If the file is wrong, every one of those
reviews is graded against the wrong rules. The file needs to match the design and the
code before the admission and writer work is built on top of it.

## What to look at
- **The no-AI promise.** This is the one place where the document's stated behaviour
  changes. The new wording, in both files:
  > No-AI mode sends nothing to a model backend. In no-AI mode, the only network
  > connection Autobook opens is to the configured paperless-ngx instance (the read
  > client: `GET` only, bill metadata), and it opens none when no paperless instance is
  > configured.

  The file defines both terms ("no-AI mode", "configured paperless instance") so a
  reviewer can check the sentence against the code.
- **"What must hold" and "How we rate severity".** These are the rules future patches
  are graded against: write only to the owned file and only transactions, compare
  before replacing, one writer lock, read-back and assertions, narrow undo, a statement
  admitted whole or not at all.
- **The GnuCash mentions that remain.** Every remaining one is deliberate: the one-off
  conversion, the import rule with its export-half exception, the driver's converters,
  proposal 0001 marked superseded, and the leftover stubs in the tree, marked
  "historical, do not extend".
- **To try it:** run the stale-term search below on `main` and on this branch, then
  read each remaining hit.

## Root cause
The threat model was last rewritten for the design of proposals 0001 and 0002 in
2baf4d63b49b0d109de5ca7cc75f62ee57dea8bd. Since then, the project has moved to proposal
0005 and chapter 14 was updated to match it, but this file only received the three
component bullets added by #147, #148 and #149. Separately, the line "No-AI mode makes
no network connection" became false for the shipped code when the paperless read client
landed in #147.

## Fix
- `.oss-scanner/threat_model.md` is rewritten for proposal 0005 and keeps its
  structure. Chapter 14 is the source it follows. The paperless-client, bill-matcher and
  linkage-backtest bullets are kept as they stood, with two exceptions: "applier" becomes
  "the writer", and "the book" becomes "the ledger".
- Each component is marked **built** or **designed only**, judged by the code on
  `main`. Examples: the reader, `autobook export`, the normaliser, the kNN tier, the
  backtests, the paperless client and the bill matcher are built. Admission, staging,
  the correlator, the review file, the writer, undo, the model adapter and rule packs are
  designed only.
- The untrusted inputs follow chapter 14 §14.2. The *Downloaded statement originals*
  item is gone, because the driver now hands Autobook OFX files. Beancount plugins named
  by the user's main file are treated as the user's own configuration.
- The rules for statement admission, the writer, recovery and undo follow proposal 0005
  §5 and §10. They are written precisely enough that a design-conformant patch is not
  flagged and a non-conformant one is.
- `SECURITY.md:42-48`: the no-AI paragraph is changed to the same wording.

## Verification
- **Claim:** the design reference names proposal 0005 and agrees with chapter 14.
  **Checked:** `.oss-scanner/threat_model.md:3-18` against
  `docs/design/architecture/14-threat-model.md:13-15` and the *Relation to the other
  proposals* section of `docs/design/proposals/draft/0005-beancount-ledger.md:3423`.
- **Claim:** no GnuCash-era statement remains except the deliberate ones.
  **Checked:** `grep -n -i -E 'gnucash|ofxstatement|\$EDITOR|book process|applier|launcher|GncNumeric|SESSION_|scheduled.transaction|Imbalance|XDG_RUNTIME_DIR|proposal 0001|no network' .oss-scanner/threat_model.md`
  returns 41 lines on `main` and 14 on this branch. The remaining hits are `:11`
  (proposal 0001 superseded), `:596-598` and `:878-879` (the import rule with the
  conversion exception, matching `AGENTS.md:121-122`), `:678-679` (the driver's
  converters, out of scope), and `:687-700` and `:777` (leftovers, as `AGENTS.md:15-19`
  lists them).
- **Claim:** the no-AI promise is true for the code as built.
  **Checked:** `.oss-scanner/threat_model.md:628-645` and `SECURITY.md:42-48` contain the
  same two sentences. `PaperlessClient` (`src/autobook/pipeline/paperless.py:419`) is the
  only network client in `src/`. It connects only to the configured scheme, host and port
  (`paperless.py:13-14`). It is built only from the linkage backtest's `--paperless-url`
  (`src/autobook/pipeline/trial.py:701`).
- **Claim:** a rejected statement still records its holds.
  **Checked:** `.oss-scanner/threat_model.md:167-183` and the matching High item at
  `:851-855`, against `0005-beancount-ledger.md:693-698`.
- **Claim:** the leftover stubs are named as AGENTS.md names them.
  **Checked:** `.oss-scanner/threat_model.md:687-700` against `AGENTS.md:15-19`. The
  staging stub is described as a stub at `:48-51`.
- **Test:** none applies. This is a documentation-only change, and no test can assert
  that prose matches a design. The checks are the search above, which fails on `main`
  and passes here, and the docs gate: `nox -s gate` passes (typos, docs lint, 0 broken
  relative links, ADR index). The full test suite is unchanged: 746 passed, 1 skipped.

## Known follow-ups (not in this PR)
- **The rest of `SECURITY.md`** still describes the GnuCash design. This includes the
  opening ("a design with no implementation", "write under a live GnuCash session") and
  the *Scope* section (book process, launcher, statement checksum verification and
  temporary files, stamping). Rewriting those is a separate change. The threat model
  links `SECURITY.md` only for reporting a vulnerability. An issue should be opened for
  this.
- **Unidentified-source corrections.** Proposal 0005 says that a correction whose source
  cannot be fully identified holds every source it could belong to
  (`0005-beancount-ledger.md:788-789`). The rejection-scan bullet (`:167-183`) and its
  High item (`:851-855`) do not state this rule yet.

Refs #140: the kNN gates are described as `src/autobook/pipeline/classifier.py`
implements them.

Fixes #145
