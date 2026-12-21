docs: draft the review-file spec for candidate entries

## Summary
**User impact:** When Autobook asks you to review a bank line that may already be in your ledger, nothing yet defines how the possible matches are shown, what you can mark on them, or what your answer does. Without that, the part that writes the review file and the part that reads it back could disagree about what you approved.

This PR adds a draft specification that settles most of those rules. It changes documentation only.

Reported in [#198](https://github.com/Ralphovi/autobook/issues/198). Refs #126.

## Motivation
The review file is where the user approves what happens to their ledger. The renderer (#32) and the parser (#194) are built separately, so they need one written contract first. Proposal 0005 fixes the file's general format and explicitly leaves these details to "the review-file specification".

## What to look at
The new file is `docs/design/specs/review-file/v1.md`. It is long, so start with the examples under *Conformance* and then *Open questions*. In short:

- Each possible match appears on its own line under the bank line. `m` means "this is the match" and `u` means "this entry is unrelated".
- Identical entries share one line, which cannot be picked as the match.
- Some rows never offer to create a new entry.
- An edit the rules do not allow rejects the whole file, and nothing is recorded.

Choices worth a second opinion:

- **`m` next to a currency exchange.** If the only reason a row accepts `m` is that one candidate involves a currency exchange (or a transfer the exchange rules would hold back), `m` is allowed on that candidate only. The proposal can also be read as allowing it on every candidate of the row. Open question 23 records both readings.
- **A pre-filled `u`.** If the file arrives with `u` already set and you want to create the entry instead, you must clear the `u` first.
- **A known gap.** The stored review does not yet say which line was the proposed automatic trade match, so reading the same saved file twice can be ambiguous. It is listed under *Open questions* and left to #199.

Not covered yet: changing or withdrawing a decision, and `unverified` rows (both #199). The spec is a draft and may change in place until it is marked stable (#197).

## Root cause
Proposal 0005 (§12, §18.1) defers the representation of candidate entries, the approved candidate set and the "unrelated" decision to a specification that did not exist. `docs/design/README.md` said so: "Autobook has no specification yet".

## Fix
- `docs/design/specs/review-file/v1.md` (new, `status: draft`, `stability: unstable`): requirements R1–R3, R5 and the part of R6 on rows that offer no create and on multi-currency accounts; placeholders for R4 and `unverified` rows; synthetic examples, a case table and open questions.
- `docs/design/specs/README.md` (new): the specification index.
- `docs/design/README.md`: replaces the "no specification yet" paragraph with links to the index and the draft.

ADR-0004 still says Autobook has no specification yet. This PR leaves that record unedited.

## Verification
- **Claim:** all six topics are listed, and everything left out has a named owner.
  **Checked:** `docs/design/specs/review-file/v1.md:28-66`.
- **Claim:** candidate lines, identical and destination-only candidates, the approved set, "unrelated" and no-create rows have normative rules.
  **Checked:** `v1.md:153-390` (R1), `:391-470` (R2), `:471-636` (R3), `:641-744` (R5), `:745-789` (R6). R4 (`:637-639`) and `unverified` (`:747`) are placeholders only.
- **Claim:** the rules are illustrated by cases mapped to requirements, using made-up data.
  **Checked:** `v1.md:801-1149`.
- **Claim:** the new spec is reachable from the design docs.
  **Checked:** `docs/design/README.md:23-31` and `docs/design/specs/README.md:18-20`.
- **Claim:** links resolve.
  **Checked:** on `main` at `67232fc` with this patch applied and the new files tracked, `.github/docs-check/docs_links.py` reports 176 relative links in 44 files, 0 broken, and `docs/tools/lint_docs.py` passes. All 11 section anchors into proposal 0005 (`v1.md:1313-1323`) match its headings.
- **Test:** none. This is a documentation change with no behavior to run; no renderer-to-parser round trip exists yet.

Fixes #198
