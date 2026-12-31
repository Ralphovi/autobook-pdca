# Adversarial review: issue 293, iteration 2

**Result: one claim refuted.** G3's reason why an older review books nothing twice misses a third cause of a §7 offer, a changed `open` directive. The exception rule itself and C230 to C236 held up.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1080-1092`: "nothing is booked twice" is argued for two causes of an offer: an edit of the entry (the fingerprint changes) and the source configuration (version gate, exit 3). A third cause has neither protection: the `open` directive of an account that is **not** an imported source.
  - **Failing case.**
    1. `Q7M2XB` is matched (`search`) to a hand-written H, `-200,00 EUR` Girokonto and `200,00 EUR` `Aktiva:Bank:Sparbuch`. Sparbuch is not a source, and its `open` names EUR only.
    2. The user changes that `open` to `EUR, GBP`, or to no currency. The ledger still loads. Review A shows H with `fx_offered` `true`.
    3. The user undoes the `open` change, confirms H from a new review B, then saves A with `a`.
    4. G3's exception accepts it, and the confirm becomes a create.
    5. H kept its fingerprint, so the candidate set at `apply` equals the one shown (0005 §10.3 step 3). `open` directives are in the ledger and are not listed in the version tuple (`docs/design/proposals/draft/0005-beancount-ledger.md:1645-1649`), so the version gate passes too. The line is booked beside H.
  - **Evidence that the gate holds such an entry.** `src/autobook/pipeline/fx_gate.py:110` returns "destination currency unknown" for it. `src/autobook/pipeline/disposition.py:311-319` counts any held leg as holding the candidate back. `tests/test_fx_gate.py:1791`, parameter `unknown`, pins that the row then gets no automatic match. I ran `held_legs` on these postings: no leg with `open` EUR, one held leg with `EUR, GBP` and with no currency.
  - **Fix.** Name this cause in the paragraph, say that neither the fingerprint nor the version gate covers it, and limit "nothing is booked twice" to the causes that are covered. Add a case for it (C237 to C239 are reserved). Open question 57 (`v1.md:3188-3194`) has the same gap: it ties the double booking only to the missing version gate, so building #46 would not close it.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1080-1092`, C234 (`v1.md:2696`): the brief's open question 2, whether an older review may replace a later confirm, was put to sign-off on a premise the code contradicts. The brief says an `open` that adds a currency "only queues", so it does not hold the postings back. As built, it does withhold the match (finding above). Please decide between two options: accept the remaining double booking, which needs the user to type `a` on an old review after confirming in a newer one, or make G3 refuse the `a` where the row was decided after that review. If "destination currency unknown" is not meant to count as "hold back" for a candidate, then the code and its test are wrong and 0005 §7 should say so.

- NEEDS-HUMAN [human] — `gate-logs/C4-verify.log`: there is no executable red→green proof. The gate exited 77 because the patch ships no test, as the brief expected. C4-ci passing shows only that existing tests, spelling and links are intact. It does not show that C230 to C236 are right, because `decide` refuses every file with a candidate line today (`src/autobook/pipeline/decide.py:710-719`). The cases stay unproven until #299, and C236 until #46.

## Attempted, could not refute

- **Red on the base, by reading:** the base has no `C230` and still has the *Left open* bullet. Both are changed in the patched file.
- **Missing first condition of the exception** (last round's finding): C235 now isolates it. G's `autobook-id` still resolves, so G4 does not apply, and the variant with J fails an implementation that only checks "some line is offered" or "all lines holding the identity are offered".
- **C231 against the version gate** (last round's finding): the accepted trial is now in the setup, so the review carries the validated tuple. C236 covers the undone configuration change.
- **C230's `shown.transfer`:** 0005 §7's screen finds entries Autobook created from another account's line, with the same sign and in the window. G qualifies. H and J are hand-written, so listing them only in `shown.exact` is right.
- **C233's three variants:** each agrees with R2, with the two conditions of the exception and with `_held_match` in `src/autobook/pipeline/review_file.py`.
- **Code-lag note, open question 57:** as built, G3 has no exception and candidate-line files are refused before it is reached. Both statements are accurate.
- **References:** no undefined link references and no duplicate case IDs in `v1.md`. C127, C129, C168 and C225 are not touched by the diff.

Not run here: `tests/test_fx_gate.py`, because `beancount` is not installed in this sandbox. The frozen C4-ci log shows the full suite passing. This is not counted against the patch.

<!-- pdca:leaf-complete -->
