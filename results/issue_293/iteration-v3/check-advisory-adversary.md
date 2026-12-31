# Adversarial review: issue 293, iteration 3

Line numbers without a file name are in `docs/design/specs/review-file/v1.md` at the patched target. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **No case tests G3's exception under the offer `full`** (`v1.md:1051-1056`, cases `v1.md:2707-2715`). `v1.md:613-615` says `fx_offered` decides whether G3 lets the `a` through "under every offer". But every new case that accepts the `a` has the offer `fx_confirmation`. An implementation that applies the exception only where the offer is `fx_confirmation` passes C230 to C238 and still refuses a valid decline.
  - Failing input: C230's edit of G, plus `5,00 EUR` to `Aktiva:Broker:Clearing` and `-5,00 EUR` to `Einnahmen:Erstattungen`. G now moves a clearing account, so the trade screens queue the row and its offer is `full` (`v1.md:115-119`, as in C223, `v1.md:2700`). G also moves two currencies, so its line has `fx_offered` `true` and `held_match` is `null` (`v1.md:581`). By the text, `a` is accepted. The faulty implementation exits 5 for the whole file, which is the defect this issue is about.
  - `full` is also where a plain `a` is easiest to misread: on an automatic trade match it confirms, and a create needs the extra `u` (`v1.md:368-372`). With `held_match` `null` it is a create without `u`.
  - Fix: add this as C239, the last ID reserved for this bundle.

- NEEDS-HUMAN [human] — **C238 accepts a path that books the line beside its entry, which the brief's criterion 2 did not foresee** (`v1.md:1095-1103`, `v1.md:2715`, `v1.md:3205-3214`). Criterion 2 accepts an older review because "It books nothing twice". The patch shows that this fails where the offer came from the `open` directive of an unimported account and that change was undone. It then accepts the outcome.
  - I tried to find a check that stops it and could not. H keeps its fingerprint, the version tuple does not include the directive (`0005:1643-1650`), and the gate baseline carried to `apply` covers only the row's proposed postings (`docs/design/specs/apply-in/v1.md:214`, W27 at `:633`), not H's.
  - The reason question 57 gives for not refusing is too strong. It says a refusal "would need G3 to know that the row was decided after that review was written". A live check would also do: `decide` already reads the loaded ledger for G4, so it could run the gate again on the recorded entry and refuse where §7 would no longer only offer it. 0005 asks for that same re-run for ordinary matches at `apply` (`0005:1323-1330`). The cost is that it departs from criterion 1 ("the review record and the row's state in staging decide this"), and applied generally it would also refuse C234, which the brief wants accepted.
  - To decide: accept the double booking as written, or allow a live check for this ground. If it is accepted, question 57 should name the live check as the alternative not chosen.

## Evidence

- **Red to green holds, but only as text.** On the base, `C230` occurs on 0 lines and the *Left open* bullet is present. On the target, `C230` occurs on 23 lines and the bullet is gone. I re-ran `lint_docs.py` and `docs_links.py`: both pass, with 0 broken links of 232.
- **No behaviour is proven.** `gate-logs/C4-verify.log` exits 77 because the patch ships no test. The brief expects that. The green suite in `gate-logs/C4-ci.log` says nothing about this rule: `src/autobook/pipeline/decide.py` still has G3 without the exception, and `decide.py:713` refuses any decision on a row with candidate lines first. Question 58 (`v1.md:3218-3225`) states this correctly.

## Attempted to refute; could not

- **Unchanged cases.** C127, C129, C168 and C225 are byte-identical to the base.
- **The exception's first condition.** C235 (`v1.md:2712`) now isolates G3 from G4: G's `autobook-id` still resolves, and no line holds it.
- **An unoffered line of another entry.** C237 (`v1.md:2714`) covers the gap from iteration 2.
- **`shown.transfer`.** It holds G and leaves out the hand-written H, J and K. That matches §7's screen, which looks only at entries Autobook created from another account's line (`0005:1385-1387`).
- **The undone edit (C234).** The review fingerprint covers all postings (`0005:3575-3578`), so an edit that adds a currency always changes it, and `apply` queues the older create.
- **The undone configuration change (C236).** The statement currencies are in the version tuple (`0005:1643-1650`), so exit 3 follows once #46 is built.
- **Question 57's report of a hand-written entry as unevidenced.** It matches `0005:2139-2152`.

<!-- pdca:leaf-complete -->
