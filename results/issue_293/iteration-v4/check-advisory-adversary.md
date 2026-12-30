# Adversarial review: issue 293, decline-displayed-fx-confirmation

**Result: attempted to refute the fix; could not.** I found no builder-fixable defect. Two points need a human decision. Two further notes are not blocking.

Paths are on `$PDCA_TARGET`; `v1.md` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human

- NEEDS-HUMAN [human] — **v1 knowingly accepts a possible double booking** (`v1.md:1104-1112`, C238 at `v1.md:2723`, question 57 at `v1.md:3214-3229`). Failing sequence: the `open` directive of an unimported account is widened to EUR and GBP, a review is written, the directive is changed back, the match on H is confirmed from a new review, and the older review is then saved with `a`. The create replaces the confirm. H's fingerprint and the version tuple are unchanged, so apply's shown-set check (`docs/design/specs/apply-in/v1.md`, W31) passes and the create is booked beside H. The text states this correctly, and the user does type the `a`. But "Double-booking" is a rubric class, and the brief's open question 2 argued only that an older review "books nothing twice". Decide whether to accept it, or to require one of the two checks question 57 describes.
- NEEDS-HUMAN [human] — **No executable proof exists for this rule.** `gate-logs/C4-verify.log` ends with exit 77 ("patch ships no test"), as the brief expects. The green `C4-ci` row shows that formatting, links, spelling and the existing tests pass. It does not show that the new rule is right. As built, `src/autobook/pipeline/decide.py:303-305` still refuses the `a`, and `decide.py:713` refuses any file with a candidate line before that. The behaviour rests on reading until #299 (and #46 for C236).

## What I attacked

- **Red to green, text only: reproduced.** On the base, `grep -c C230` gives 0 and the *Left open* bullet is present once. On the target it gives 25 and the bullet is gone. The rows of C127, C129, C168 and C225 are byte-identical to the base. I re-ran `docs_links.py` (0 broken) and `typos` on both changed files (clean). `v1.md` has no undefined link reference and no duplicate case ID. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **The rule's two conditions (`v1.md:1054-1070`).** I looked for a wrong implementation that would still pass the cases, and each one I tried is caught:
  - "all offered" read as true when no line holds the identity: C235;
  - any unoffered line blocks the exception: C237;
  - lines of kind `e` counted: C233, fourth copy;
  - exception limited to the offer `fx_confirmation`: C239;
  - `fx_offered` taken from the live ledger instead of the record: C234, C238.
- **The case setups against 0005 and the code.**
  - C231 and C238: the held results follow from `0005:1212-1231` and `src/autobook/pipeline/fx_gate.py:94-110`.
  - C239: the offer `full` follows from the trade-evidence rule (`0005:3598-3618`).
  - C230: G is in `shown.transfer` because only a validated claim hides an entry there (`0005:1380-1392`).
  - C236: exit 3 follows from `0005:1647-1650`.
- **The causes of an undone offer (`v1.md:1096-1112`).** I looked for a fourth cause beside the entry, the configuration and an unimported account's `open` directive. I found none that can be undone.
- **Question 58 (`v1.md:3233-3239`).** "`decide` refuses every file that holds a candidate line" is accurate: `review_parser.py:985` fills `candidate_lines` from every shown candidate, not only marked ones.

## Not blocking

- `v1.md:1079-1082` says "L1 still applies" under the exception, but no new case combines the two. Example: a trade line whose `search` match has gained a second currency, saved with `a` after its clearing account was closed. The table cell at `v1.md:844` does settle it (`pending`, no approval, match cleared), so this is thin coverage, not an ambiguity. It could go into #299's tests.
- `v1.md:3219-3222` says that a doubled entry Autobook created "is not reported that way", and stops there. Under `0005:2154-2156` a balance difference that unevidenced postings do not explain still fails the closing assertion, so such a duplicate is not silent. One more clause would keep question 57 from sounding worse than it is.

<!-- pdca:leaf-complete -->
