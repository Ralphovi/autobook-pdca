# Adversarial review: issue 299, candidate lines and chosen match

**Result:** the red→green proof stands. One case breaks the fix: a duplicate booking is approved with no warning. Four rules of the patch have no test. I ran everything on copies of `$PDCA_TARGET` with Python 3.14 and beancount 3.2.3.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:698`, `:1299` (`_booked_beside`, `in_ledger`), `src/autobook/pipeline/review_parser.py:855`: **on a matched row whose entry has gained a copy, the review gives no warning, and the refusal of `a` leads the user to book the line twice.** Reproduced through the commands:
  1. Book an entry by hand and run `propose`; the row is matched. Copy the entry in the ledger, then run `review-file`. The row shows `(none)` above one line of "2 identical entries", with no comment above the row.
  2. Mark it `a`, which `review-file --help` says confirms such a row (`src/autobook/cli.py:141-143`). `decide` exits 5: "a row marked `a` needs an account".
  3. Type `Expenses:Fun` as the message asks. `decide` exits 0 and says nothing. The row is `approved` as a create, its match is cleared, and the ledger already holds the entry twice.

  An unmatched row beside the same two entries does get "creating the row books it again". The base also warned here: its `_IN_LEDGER` comment stood on every matched row. The patch drops it whenever an `m` line holds the identity, although `held_match` is `null` and `a` is then no confirm. A changed copy with the same `autobook-id` in the window behaves the same way. The specification accepts the typed create (C129), so what is missing is the comment: `a` does not confirm here, an account books the line again, and removing the copy is the way out. No test covers it; `tests/test_review_candidates.py:1154` sets `proposed_account` by SQL, so it meets G3's refusal and never this message.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:698`, `src/autobook/pipeline/decide.py:346` (`_check_entry`): **a matched row looks confirmable where `decide` always refuses the `a`.** Match a row by `autobook-id`, then add an entry with the same ID dated outside the window. The review shows one ordinary line and no comment. `a` exits 5 ("edited, deleted or copied") and the whole file is refused; `a` with a typed account is accepted as a create. `review-file` already counts the copies (`copies=` in `_with_entries`), but only the comment of an offered match uses the count. Lower priority than the first finding, and the same fix can cover both.

- NEEDS-HUMAN [impl] — **four rules can be broken with the whole suite green** (4542 passed for each mutant, as for the unchanged patch). For each one, a short probe through the commands passes on the patch and fails on the mutant:
  - `src/autobook/pipeline/correlator.py:997`: pass `{}` for the origins. An entry created from another line of the same account then shows as an `e` line, with the "other side" comment.
  - `src/autobook/pipeline/review_file.py:1266`: ignore `held_currencies()`. A source with GBP statements, now configured with EUR only, loses the offer `full`, and so its `m`.
  - `src/autobook/pipeline/review_file.py:1246`: make `creatable` always true. With an `open` of the source that names no currency, the comment says `a` books the line again, where `decide` only queues the row. The specification forbids that (R4, *An offered match*; C346).
  - `src/autobook/pipeline/review_file.py:1136`: drop the one-currency condition. An entry of two postings in two currencies loses its `(split)` and its posting lines (R1).

- `src/autobook/pipeline/review_file.py:1220` (`_confirming`), for information: its results `stale`, `multi`, `own` and `change_parts` can each be fixed at a constant with the ten most relevant test modules green. They seem to matter only on a matched row that also has a proposed account, which `propose` does not write, so I do not count them as a defect.

- `check-gates.json`, C4-verify, for information: "656 of 1323 failed" overstates the evidence. Most of those failures are in existing modules that were changed for the new `--config` and the new `decide` signature. The new module alone gives 96 failed and 5 passed on the base. The failures are in the test bodies, and the five that pass are guards or behaviour the base already had. The claim "red without the fix" is warranted.

**Attempted to refute, and could not:**
- The green leg: `tests/test_review_candidates.py` gives 101 passed. The tests go through `cli.main` and read staging with SQL, not a copy of the production code.
- Entry texts in the file: 30 awkward narrations (control and bidirectional characters, line breaks, 2 MB of text), each with two and with three postings, entries with up to 3000 extra postings, and 300 candidates under 30 rows. All were accepted by `decide` as written.
- The row's own source account typed over, now that `_Chart.searches` leaves it out: the parser still refuses it.
- G2, G3 and G4: mutants that drop the fingerprint check, the held count, G3's condition on the entries shown, the whole-ledger search, the approval of an omitted held row, or the end of an approval on withdrawal are all killed.

<!-- pdca:leaf-complete -->
