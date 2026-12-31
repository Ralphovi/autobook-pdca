# Security review (advisory): issue 294, review-spec-user-splits

**Attacker-reachable inputs this diff touches:** none in code (the patch changes only `docs/design/specs/review-file/v1.md`). The text it adds specifies how two untrusted inputs are handled: the review file as handed back (threat model, *Where untrusted input enters*, item 5), and the statement line's narration (item 1, written by the counterparty), which selects the previous split.

## Findings

- NEEDS-HUMAN [human] — **Low** (closest fit; the scale has no entry for a blocked review where nothing wrong is written). `docs/design/specs/review-file/v1.md:1970-1977`: one queued row can refuse the whole review file.
  - **Input and who controls it:** the narration and amount of a statement line, set by the counterparty. No attacker is needed.
  - **What goes wrong:** 0005 §12 selects the earlier entry by source account and narration, not by amount. A new line with the same narration and another amount therefore gets parts that do not balance. If the user leaves that row alone, no decision on any other row is recorded (exit 5). This is in tension with the threat model's "a per-row problem queues that row and the batch proceeds". It is not limited to loans: any queued line that repeats the narration of an entry with three or more postings can trigger it, such as a shop purchase the user once split. Several such rows each need a correction or a deletion before the file is accepted.
  - **Concrete input:** an earlier Autobook entry for `MUSTERMARKT` at −42,90 EUR, split 30,00 / 12,90. A new queued `MUSTERMARKT` line at −18,50 EUR, with no candidate line. Mark `a` on ten other rows and save: exit 5, nothing recorded.
  - **Why a human decides:** 0005 §12 prescribes the abort at `?`, and the patch follows it and says so (question 60). It fails closed, and deleting the row's lines is a documented way out. The abort at `s` and `x` is this specification's own choice. This is the brief's open questions 1 and 2, not a new defect. The builder cannot change the `?` case without a change to 0005.

No other finding.

## What I checked

These checks were by reading. I did not run the parser: `beancount` is not importable here. The frozen `C4-ci` gate passed, but it does not exercise the new C352 to C357, whose renderer path is not built.

- **Booking without approval.** The row line is always `?`, also where the parts balance (`v1.md:1919`, C352). Unbalanced parts abort at every status. That matches `_split_postings`, which checks the sum whatever the status (`src/autobook/pipeline/review_parser.py:622`).
- **What is shown is what is booked.** Amounts are copied, never scaled. `.0` must equal staging in amount, currency and account (`review_parser.py:536`, C348). A zero part and a one-cent miss are refused in integer cents (C349, C350), with no float and no tolerance.
- **Double booking.** A corrected amount that changes the search in one of the user's own accounts leaves the row queued for a new review (C354, C357). The parser compares the net amount per own account in the same way (`_Chart.searches`). Rows with a candidate line, a recorded match, `match_held` or an FX gate result do not get the previous split, so it cannot hide duplicate evidence.
- **Stale or barred accounts.** A closed account, a disallowed currency, the source account and Equity all stop the previous split from being shown (C356), and are refused in a split the user writes (C351, C335).
- **Forged rows and privacy.** The method comment is the fixed word `previous_split`, with no amount and no text of the earlier entry, so no memo text enters the file through it. C331 extends the fixed-reason rule for standard error to the new refusals. The new examples use synthetic data.
- **Hostile-path cases.** The new cases cover the refusals as well as the accepted path (C348 to C351, C353). `tests/test_decide.py:1522-1561` already covers a changed `.0` amount, a zero part and a one-cent miss.

<!-- pdca:leaf-complete -->
