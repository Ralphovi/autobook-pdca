# Adversarial review: review-file-spec-open-rules (iteration 6)

Two findings, both in text that iteration 6 wrote or extended. Everything else I attacked held (last section). Paths are relative to `$PDCA_TARGET`; `v1` is `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:2292-2294`: **R13 step 5 now runs the FX-leg gate on an `a` that confirms a match, which books nothing.** The new text says "on a row marked `a` that is not already `applied`, the FX-leg gate on the saved postings". An `a` over a `search` match is a `confirm`, not a `create` (stage 1, `v1:804-820`).
  - Failing case: a `pending` row matched (`search`) to an ordinary hand-written entry, with `Aktiva:Bank:Sparbuch` (EUR alone) in its account column. After the review, that account's `open` is changed to USD alone, and the review is saved with `a`, nothing typed over.
  - By R13 the gate's result has changed, so L1 leaves the row out. By the decide table (`v1:885`) the confirm is recorded, and that row has no "L1 leaves it out" outcome for a `pending` or `approved` row. The file has two outcomes.
  - L1 ("a created row marked `a`", `v1:915-916`), R11 ("Where `a` records a create") and 0005 §12 (a row decided as a match is checked by its match predicate) all limit these checks to creates.
  - The code does too: `src/autobook/pipeline/review_parser.py:968` runs the gate only where `kind == "create"`. I ran this case through the parser: `kind` `confirm`, `gate_changed` `False`, approval recorded.
  - Fix: say "on a row whose `a` is decoded `create`" in R13, and "of a create" for the gate in R4 step 5 (`v1:780-784`). Chapter 5 (`docs/design/architecture/05-building-block-view.md:2092`) has the same loose "every row marked `a`", but this patch did not write that.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:927-929` and `:3570-3572` (question 65): **the code does something else with a row L1 leaves out, and no open question says so.** The difference is older than this patch. But the patch rewrites L1, adds C255 as the case for "leaves out", and criterion 5 asks for a note wherever the code does not follow the text of criterion 4.
  - v1 says the table's `create` rows govern: the row becomes `pending`, with no approval, and its match is cleared (`v1:881-882`, question 27 at `v1:3227-3232`).
  - The code leaves the row as it was (`src/autobook/pipeline/decide.py:439-441`). An `approved` row whose file saves the same postings stays `approved`, and a `skipped` one stays `skipped`. Tests pin both (`tests/test_fx_gate.py`, `test_an_approved_row_whose_result_changed_says_how_to_withdraw_it` and `test_a_skipped_row_whose_result_changed_is_not_sent_to_a_new_review`).
  - I ran it: C255's file saved once before the `open` change and again after it. v1 gives `pending`; the code reports "left as it was, still approved".
  - C255 cannot show this, because its row starts `pending`, where both readings agree.
  - Fix: one sentence in question 65 (or 27) that records the difference. If the maintainer prefers the code's behaviour, the table has to change before #344 freezes v1; that choice is not the builder's.

## Attempted to refute; could not

- **Red→green.** The three stale phrases of the brief's *Falsifiability* are in `v1` at the base and gone now. This is a text search only. `gate-logs/C4-verify.log` ends `unverifiable` (exit 77) because the patch ships no test, as the brief expects. `gate-logs/C4-ci.log` shows the full gate passing; I did not re-run it.
- **C255 against production code.** An equivalent world (EUR-only account changed to USD after the review, `a` on both rows) gave: file accepted, the changed row left `pending` and reported, the other row `approved`. As written.
- **C250, account typed over to a two-currency source.** `decide` refuses in the parse with exit 5, at the row's line. The stale-tuple half cannot be run, since no version gate exists (#46).
- **Gate before the currency check (sign-off item 1).** R4 step 5, *Stage 2 judges*, *Live checks*, L1 and R13 agree with each other and with `_decision` and `_gate`, apart from the confirm case above. Question 65 no longer calls the code behind on this.
- **C253's reason (sign-off item 2).** It is limited to `unverified` creates in R4, C253 and question 63. The `pending` row keeps `full`, as `src/autobook/pipeline/review_file.py` gives it (`fx_ground`).
- **Order of the checks and `--check`.** The citations of 0005 §10.4, §10.6 and §12 say what R4 claims, and the recovery specification also limits the journal refusal to a `decide` that would record a decision.
- **Withdrawn questions 44 to 49.** No reference to them is left, and the remaining references to question 58 still point at text that is there.

For the runs I used a throwaway test in my scratch directory, the target's own test helpers and source, and the Python environment of the harness's worktree, since the system Python has no `beancount`.

<!-- pdca:leaf-complete -->
