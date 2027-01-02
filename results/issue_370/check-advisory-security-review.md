Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, input 5), indirectly. The patch changes the recorded baseline (`offer`, `gate_results`) that `decide` judges that file against. It also depends on the chart of accounts and the configuration, which are trusted but can change between commands. No memo, document, paperless field or model output reaches a changed line.

**No finding.**

What was checked:

- **Approval of a leg Autobook cannot book (would be Critical).** The baseline now comes from `_held_now` (`src/autobook/pipeline/review_file.py:1361`), no longer from staging. It cannot open an approval. `_gate` recomputes the legs under `decide`'s own load. It leaves an untyped row unapproved where they differ from the baseline, and otherwise refuses every excluded leg (`src/autobook/pipeline/review_parser.py:944-957`). `_checked_create` still refuses an account that is not open.
- **Sweep of that path.** I marked an unchanged `a` in 399 combinations of account state at `propose` and at `review-file`: open, closed or gone; EUR, GBP, no currency or two currencies; single account and split; staged by this version and by an earlier one. 42 were approved, 305 refused with exit 5, and 52 left pending with exit 0. None was approved into a closed, missing, GBP-only or two-currency account. Where an account of unknown currency was approved, the review had recorded a gate leg.
- **Hidden legs of a kept edit.** The exception at `review_file.py:1406-1407`, and its limit on rows staged before #370, can leave a leg out of the review. In the sweep those rows were never approved. The threat model and ch.5 document the limit.
- **Revision no longer raised for `not_open` records** (`src/autobook/staging.py:1573`). An older review stays valid after such a change, but those records hold nothing and `decide` judges the accounts itself. A change of the held legs, or a stored value that cannot be read, still raises the revision.
- **Double-booking beside an existing entry (would be High).** `match_held` still refuses every create, before the gate runs, so an emptied gate result does not free `a` in case 8. The tests cover this with the source configured and not configured.
- **`m` offered more widely.** Where the gate now holds a row, the offer becomes `full`. `m` still needs the user's mark, and the entry checks (identity, fingerprint, one copy, claims) are unchanged.
- **Pre-marking.** `gates.fx_leg` follows the result in force and stays unset where staging holds NULL, so `may_premark` does not treat such a row as passed.
- **Forged rows, privacy and money.** The comment gains no new kind of text: account, currency and a fixed result, as before. Nothing new is logged or sent. Amounts stay integer cents; the placeholder amount `1` for a row without a proposal only makes the gate look at the account and is never stored or shown.
- **Hostile-path tests.** The patch's tests cover the refusals as well as the friendly path: excluded since, closed since, split parts, kept edits and rows from before an upgrade.

Evidence: `tests/test_review_candidates.py`, `test_staging.py`, `test_fx_gate.py` and `test_review_file.py` gave 691 passed in a fresh environment built for this review. The full suite was not re-run; `gate-logs/C4-ci.log` records it as passing. All data was synthetic.

<!-- pdca:leaf-complete -->
