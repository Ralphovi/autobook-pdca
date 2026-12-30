# Adversarial review: issue 341, iteration 5

Paths are in `$PDCA_TARGET`. `v1` is `docs/design/specs/review-file/v1.md`; `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md`. The settled points A, B and C and the
order of the seven steps are not reopened. Two findings, both by reading. Neither was executed.

## Findings

- NEEDS-HUMAN [human] — `v1:2990` (C253) with `v1:3549-3554` (question 63): **the reason given for C253's offer also reaches `pending` rows, and there it leaves a row that takes neither `a` nor `m`.** C253 says that with "destination currency unknown" "the gate excludes no posting, so the row is no §7 FX confirmation on its own ground". That is argued from the general *Offer* definition (`v1:138-144`), not from `unverified`. Question 63 then lists the code's `full` as behind, "as on a `pending` row today", and says #38 builds what is missing.
  - *Failing case:* a `pending` row whose rule names an asset account with no currency in its `open`, and one hand-written entry of the right amount to an expense account. `propose` drops the match because the gate holds the row's own leg (`src/autobook/pipeline/disposition.py:374-382`, `:842-846`) and stages the row `match_held` (`:641`). `decide` refuses every `a` on it (`v1:1955-1957`; `src/autobook/pipeline/review_parser.py:969`). Today `m` works, because the offer is `full` (`src/autobook/pipeline/review_file.py:1359`). Under C253's reasoning the offer is `no_chosen_match`, so `m` aborts too, and only `s` or `?` is left. `0005:1314-1318` says such a match "becomes a chosen match that needs `m`".
  - *The text also disagrees with itself:* C238 (`v1:2975`) uses the definition's phrase, "the FX-leg gate would hold back", for exactly this result.
  - *Decision needed:* C253's outcome was ruled at sign-off and can stay. Whether the reason covers `pending` rows was not. If it does not, limit it to `unverified` creates in C253 and question 63.

- NEEDS-HUMAN [human] — `v1:796-801` (R4, stage 2) with `v1:3560-3562` (question 65): **R4 puts the FX-leg gate after the version gate, but 0005 §7 makes one of its refusals part of the parse, and v1 does not say that it departs from it.** `0005:1269-1270`: an account typed over that the gate would put out of scope "aborts the parse (exit 5), like an account whose currency is not allowed". `0005:1278-1280` repeats it for any row with a typed-over posting.
  - *Failing case:* a file with a stale version tuple and `a` on a row whose account the user typed over to a EUR and GBP source account. By R4 it exits 3. Read with 0005 §7 and v1's own "parse before version gate", it exits 5. The check 0005 likens it to, a currency the account does not allow, is in v1's step 5 and does exit 5 (`v1:781-786`). So two edits that 0005 treats alike get different codes.
  - *Consequence:* question 65 records the code as behind for refusing inside the parse, although that is what 0005 §7 describes. This is the kind of two-code conflict that sign-off item 3 was meant to remove, and no case covers it (C250 covers a closed account only).
  - *Decision needed:* either move the refusal of a typed-over account into step 5, or keep stage 2 and record it as v1's own choice against §7.

## The evidence

- There is no executable red→green. `gate-logs/C4-verify.log` exits 77 because the patch ships no test, which the brief expects. The pass in `gate-logs/C4-ci.log` shows that code, links and spelling are unharmed; it says nothing about whether the new rules are right.
- What I re-ran: the target's diff has the same changed lines as `patch.diff`. The three red markers are each found once in the base `v1` and not at all in the patched one. `lint_docs.py`, `docs_links.py` and `adr_index.py` pass. I did not re-run `nox -s gate` or the test suite (`beancount` is not installed for the system Python), so for those I rely on the frozen log.

## Attempted and not refuted

- **Sign-off item 1 (sources of the order):** 0005 §10.4, §10.6 and §12 say what `v1:764-771` cites them for.
- **Item 2 (`--check` with a journal):** `v1:777-779` and C249 agree with 0005 §10.4 ("a `decide` that would record a decision").
- **Item 3, as worded:** `a` to a closed ordinary account now has one exit code, 5, in R4, R13, L1 and C250.
- **Item 4 (comments):** `_other_side` and `_booked_beside` do ignore the row's status (`src/autobook/pipeline/review_file.py:752`, `:783`), and question 63 records it.
- **Item 6 (`match_held`):** the qualified sentence at `v1:1955-1962` holds, and chapter 5 agrees.
- **L4 against recovery R6:** C195, C196 and C251 follow from R6's table for a create, a match and an entry that no longer resolves. L4 refers to the table and does not copy it.
- **C248, C252 and C254:** account column, gate result, offer, `shown` and exit codes agree with E4 and with `src/autobook/pipeline/fx_gate.py`.
- **Document hint:** no example of the full form and no live question 44 to 49 is left, and the length hazard is on record in R12.
- **Questions 41, 43, 58, 62, 64 and 65:** what they say the code does today matches the code. The objection above to question 65 is about which side is behind, not about what the code does.

<!-- pdca:leaf-complete -->
