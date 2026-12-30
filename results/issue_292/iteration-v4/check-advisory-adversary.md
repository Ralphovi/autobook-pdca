# Adversarial review: issue 292, G4 (a lost match)

One refutation stands. The other attempts, listed below, failed.

- NEEDS-HUMAN [impl] — **`s` on a `pending` row with a lost `chosen` match does not lead to the outcome C228 requires** (`docs/design/specs/review-file/v1.md:835`, against `:1092-1096`, `:2622` and `:3096-3102`).
  - **What the table does.** It clears a `chosen` match under `skip` only "on an `approved` row"; for a `pending` row it only releases the claim. The patch added the new revision to this cell but not the clearing. `src/autobook/pipeline/decide.py:477` has the same condition.
  - **What G4 says.** `skip` "gives the match up as on an `approved` row (C228)". The table contradicts that.
  - **Failing case.** C228's variant with `c9e2d5` `pending` and its chosen match on the edited Q. `s` leaves the row `skipped`, still recording Q with `match_source` `chosen`. If the row then returns as `pending` with that match, it is lost again under G4's own definition, so `m` on Q' exits 5. C228 requires "accepted, a chosen match on Q'".
  - **`propose` is not shown to clear it.** Question 56 itself says that `propose`, as built, passes over a row that holds a `chosen` match (`src/autobook/staging.py:900`). 0005 has a skipped row return as `?` with a new search (`docs/design/proposals/draft/0005-beancount-ledger.md:1285-1287`), but I found no text that says the old `chosen` match is cleared then. The return of skipped rows is not built yet, so I could not test this. An implementer who follows the table and keeps today's filter fails C228, and every later `m` or `a` exits 5.
  - **Fix.** In the `skip` cell and in G4, say that a lost `chosen` match is also cleared on a `pending` row. In C228, change "the claim released" to "the match cleared and its claim released" for that variant.

## Attempted and not refuted

- **The evidence.** The patch ships no test, so C4-verify's exit 77 is expected (`gate-logs/C4-verify.log`) and nothing executable was proved. I checked the brief's textual falsifier instead. On the base, C222's "accepted, a chosen match on Q', with the approval; the match on Q replaced" occurs once and C227 does not occur. With the patch, that sentence is gone and C227 is there. I re-ran `docs/tools/lint_docs.py` and `docs_links.py`: both pass, with 0 broken links. For the full `nox -s gate` I rely on `gate-logs/C4-ci.log`.
- **An older review approving the row after the match was given up.** I tried `?`, an omitted row, `x`, `s`, and `a` with an account typed over, on an `approved` row with a lost `chosen` match. Each gives a new revision, so the older review exits 3 where it lists the row (`v1.md:827`, `:830`, `:835`, `:838`, `:1068-1076`; C227, C228).
- **A create or confirm that G2 and G3 miss.** C7's create over a lost `search` match, a typed-over account that changes no search, and a confirm of P while the row's match on S is lost are all refused by G4 (`v1.md:1049-1059`; C225, C228, C229).
- **Overreach.** An identical copy that keeps the recorded identity, a held match, and `unverified`, `applied`, `skipped` and `rejected` rows stay outside G4 or keep their earlier outcome (`v1.md:1100-1110`; C200, C225). The contradiction from round 3 in R1 and *Left open* is gone: both now ask whether the recorded identity still resolves (`v1.md:393-396`, `:3149-3153`).
- **The exit 3 cost.** Question 56 and C227 now cover a repeated `apply --from`, after exit 4 and after a successful run (`v1.md:3076-3090`, `:2621`), which matches 0005 §10.3 step 5.
- **Not refiled.** Whether `decide` may do the reset, and whether `a` over a lost match is refused, are the brief's open questions 1 and 2, already before the human.

<!-- pdca:leaf-complete -->
