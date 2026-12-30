# Adversarial review: issue 293, iteration 5 patch

Paths are in the target. `v1.md` is `docs/design/specs/review-file/v1.md` and `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`.

**Result:** the core rule (G3's exception with its three conditions) was not refuted. I found
two narrow false statements in the new text, one question about its practical effect, and one
nit.

## Findings

- NEEDS-HUMAN [human] — **With `propose` as built, the exception and its third condition almost
  never apply, and the known gap is the normal path.** `v1.md:3332-3335` says that `propose`
  stores no account for a row it matches, so the row shows `(none)`. The source agrees:
  `src/autobook/pipeline/disposition.py:399-407` sets `matched_entry` and `match_source`, and no
  account.
  - On such a row, `a` as written aborts (R11). `a` with an account typed in is "typed over",
    so G3 does not reach it, with or without this patch (C129, C231).
  - So the double booking that round 4 decided to refuse in C238 is accepted. The older review
    shows `(none)`, the user has to type `Ausgaben:Sonstiges`, G3 is skipped, and `apply` can
    book the line beside H.
  - Question 57 (`v1.md:3302-3312`) presents this only as a user changing one expense account to
    another. Question 58 states the `(none)` fact but does not connect it to that gap. It also
    says #299 "builds both", meaning the comment and the exception, not the stored account.
  - To decide: should #299, or a prerequisite of it, make `propose` store the classified account
    on a matched row? If not, is the typed-over gap still acceptable as a follow-up?
- NEEDS-HUMAN [impl] — **"G3 refuses an `a` with the account unchanged, and the confirm stays"
  is false where the user confirmed with `m`** (`v1.md:1121-1126`; also `v1.md:3284-3287`). Low
  severity: only the text is wrong, and `chosen` matches are out of the brief's scope. G3 judges
  only a row whose match is `search` (`v1.md:1040-1046`). Failing case, from C238's setup:
  1. While the directive names EUR and GBP, save the first review with `m` on H. The row is then
     `approved` with a `chosen` match.
  2. Change the directive back to EUR alone. A new review pre-marks that `m`; save it as written.
  3. Save the first review with `a`, the account unchanged.

  G3 does not reach the row, so the table records a create that replaces the match, as in C126.
  H still has the fingerprint shown, so `apply` can book the line beside it. Question 57 names
  only the typed-over account as a gap. Fix: limit the sentence to a match that is still
  `search`, and name this second route in question 57. No rule needs to change.
- NEEDS-HUMAN [impl] — **On a trade line without an account, the required comment recommends an
  edit the parser always refuses** (`v1.md:1395-1397`; example wording in R12's table, "`a needs
  an account first and then books the line again`"). Low severity: it needs a rare combination.
  - A trade line whose active clearing account is not open on the line's date shows `(none)`,
    and `a` on it aborts (`0005:3527-3530`). If its `search` match is an offered one, for example
    because the entry gained GBP, it is an "other such row" here. The comment MUST then say that
    `a` works once an account is given.
  - A trade line's account is fixed, and typing one over it exits 5 at every status
    (`v1.md:1906`, C344 at `v1.md:2835`). No `a` can succeed on that row.
  - This is the same class of error as point 2 of the last sign-off. Fix: except a recognised
    trade line, where the comment should say only that the row cannot be created, and how `m`
    confirms the entry.
- Nit, not worth a rebuild alone: the decide table's *Cases* column is incomplete for the new
  cases. The `confirm` cell (`v1.md:850`) omits C234, C236 and C238, each of which records a
  confirm. The `applied` cell for another decision omits C230, whose `applied` variant exits 5.
  The brief's criterion 6 named only the `create`, `keep`/`omitted` and `match` cells.

## Evidence re-checked

- **Red→green by text holds.** On the base, `grep -c C230` prints 0 and the *Left open* bullet is
  present. With the patch, C230 is present and the bullet is gone. The target's diff is identical
  to `patch.diff`.
- **Docs checks re-run here:** `lint_docs` OK, `docs_links` 0 broken of 232, `typos` clean on both
  changed files, and every link reference in `v1.md` is defined. I did not re-run the full
  `nox -s gate`; `gate-logs/C4-ci.log` shows it passing (4179 tests).
- **What the green gate proves:** only that the docs are well formed and nothing else broke. No
  test exercises C230 to C239. C4-verify's exit 77 is expected for a docs-only patch, so it is not
  a finding.

## Attempted to refute, could not

- **C234, an undone edit of the entry.** The fingerprint covers date, flag, payee, narration,
  tags, links and postings (`0005:3575` on), so `apply` sees a changed candidate set and queues
  the row.
- **C233's seven copies,** against R2, G2 and the three conditions, including the copy of kind `e`
  and the one outside the match window. The outcomes are consistent.
- **C231 with a possible FX leg.** Typing over the account removes a destination search, so
  Edited is `yes` and nothing is created. That agrees with R3 and `0005:1294-1297`.
- **C239 and R1's `u` wording.** `v1.md:401-406` agrees with stage 1 and with R5's "`a` with `u`
  MUST abort, except in R1's case".
- **R12's claim that the offered-match comment never stands with items 6 or 8.** A held match is
  always `chosen`, and the no-create and evidence-only offers take no `a`.
- **C127, C129, C168 and C225.** The patch does not change their text.

<!-- pdca:leaf-complete -->
