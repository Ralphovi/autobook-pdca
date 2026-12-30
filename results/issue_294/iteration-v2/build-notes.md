# Build notes: issue 294, review-spec-user-splits (iteration 2)

One file changed: `docs/design/specs/review-file/v1.md` (116 insertions, 9 deletions).
No code, and no test file, as the brief says. Line numbers are in the patched file.
`0005` line numbers are those of this worktree (they moved since `57a9443`).

## What changed since iteration 1

| Finding | Fix |
|---|---|
| C5: C354 dropped `shown` and so skipped R3's safeguard | C352 now says the review record's `shown.exact` holds the bank and the loan account, both `[]`. C354 always uses that record. Correcting the **interest** part leaves the loan search alone, so `a` approves at once. Correcting the **loan** part changes the search: no approval, and the next review's `a` gives a fresh one |
| T5: C356 candidate variant | marked *(renderer)*; the two entries are dated 2026-07-29 and 2026-07-31, so they have two fingerprints and two lines |
| No condition for at least two parts | added (v1.md:1942-1945), in question 59 too, and as a variant of C356: the adversary's edited entry, with two source postings and one loan part |
| C4: is the evidence enough for a docs change? | no build work. More parser evidence is below; C4-verify still says UNVERIFIABLE, as the brief expects |
| Adversary, minor: "MUST show … only" did not say it must appear | now "on a queued row for which all of this holds, and on no other" |

The 11 deferred findings are untouched.

## For sign-off

1. **Correcting a loan part takes two reviews.** Its new amount changes the search in
   the loan account, so R3 leaves the row queued with the edit. The next review's `a`
   approves it (v1.md:1968-1975, C354). This is existing R3 behaviour, and the loan
   instalment is the main use of this feature. In practice interest and principal
   both change, so expect it every time. Questions 59 and 60 do not list it, because it is
   not a choice this patch makes. Changing it means changing R3 and 0005 §18.1.
2. **The case numbers are C348 to C356, not C347 up.** C347 was taken after the brief's
   base (`d1cd83f`).
3. **Open question 50 is already withdrawn** on this base (v1.md:3321). I left it alone.
   0005 now lets the user write a split on a row the FX gate only queued. The brief's
   "no FX gate result" is kept as a v1 choice, and question 59 says so.
4. **"Where it is shown" is narrower than the brief** (v1.md:1923-1954). Please check:
   - at least two parts (this round's finding);
   - no kept user edit. Otherwise the previous split would replace the edit that 0005 §7
     says the next review proposes, and item 1 would never end;
   - each part is non-zero, in whole cents and in the row's currency;
   - the FX gate and candidate conditions also cover the previous split's own parts.
5. **C351 goes beyond the brief.** No case showed "open on the row's date, currency
   allowed" for a part of a written split.
6. The brief's three open questions are in questions 59 and 60 (v1.md:3510, :3519).

## Changes

| Where (patched) | What | Source |
|---|---|---|
| v1.md:1352-1354 | the one queued row that blocks the file, beside the §8.1 quote | 0005 §12 (:3078-3085), §8.1 |
| v1.md:1838-1841 | a written part's amount is compared with neither staging nor the record | 0005 §12 (:3061-3066); `_part`, review_parser.py:547 |
| v1.md:1904-1975 | the previous split: what is shown, where, and saved as written | 0005 §8.1 (:1433-1439), §12 (:3033, :3078-3085), §7, §10.3 |
| v1.md:2078-2081 | R12 item 1: the comment is `previous_split`, nothing else | 0005 §8.1 |
| v1.md:2268-2272, :2282 | case range; not built yet; the command cannot show it | |
| v1.md:2942 | C331 lists the new refusals | |
| v1.md:2958-2966 | C348 to C356 | |
| v1.md:3508-3527 | questions 59 and 60, chosen for v1 | |

The text says "previous split", not "offer": *Offer* is a defined term here with
another meaning.

## Criterion 1: every failure and the case that shows it

Graduation criteria, `0005:4091-4096` (brief: 4078-4083):

| Failure or claim | Case |
|---|---|
| a split the user writes is accepted and recorded (the booking is apply's) | C318 |
| changed `.0` | **C348** (amount, currency, account) |
| a part of zero | **C349** |
| a part in another currency | C318 |
| a part in the source account | C335 |
| parts miss the amount by one cent | **C350** |
| "abort the parse and record nothing" | each case above, C331 |
| `previous_split` never pre-marked | **C352** |
| saved unchanged with parts that do not sum: parse aborts | **C353** |

Parse rules (`0005:3058-3069`; brief: 3045-3056):

| Sentence | Case |
|---|---|
| Source: "`.0` must be present and equal staging exactly: account, amount, currency." | present: C336; the three: C348 |
| Source: "Date, amount and currency of the row stay as staged." | date: C332; amount, currency: C317 |
| Source: "Any difference aborts the parse (exit 5)." | C317, C332, C336, C348 |
| Sum: at least two parts | C339 |
| Sum: numbered from `.1` without gaps | C336 |
| Sum: non-zero | C349 |
| Sum: whole cents, two decimals, row's currency | C318 |
| Sum: exact, integer cents, no tolerance | C350 |
| Sum: "Otherwise the parse aborts with the line number … nothing … is recorded." | each above, C331 |
| Accounts: open on the row's date, currency allowed | **C351** |
| Accounts: not the source, not under Equity | C335 |
| Accounts: in the live chart | C324, C340 |

`0005:3070-3077` (what `decide` stores, apply, recovery, the corpus) is not the review file's.

## Criterion 5: "a destination amount is never typed"

Done in iteration 1 on the same base blob (`609d8b5`), not repeated. Searches of
v1.md, case-insensitive:
- `never (be )?(edited|typed|changed)|read-only|amounts? (is|are|may|must|cannot)|no amount|not (be )?(edit|type|chang)|cannot (edit|type|change)|only .* edits|fixed`
- `as staged|staging holds|compare[sd]? .*(amount|number)|(amount|number).* compare|differs from|other spelling|typed over either|types over|typed over, it may`

Found: read-only **candidate** lines (R1), fixed **accounts** (R11, trade lines), float
and units rules (R3), and **one real hit**. R10 *What the parser accepts* had the parser
compare each number with staging or the record, which read literally forbids a typed
part amount. Fixed at v1.md:1838-1841. No other sentence says it.

## Checks

- `nox -s gate`: all 8 sessions passed on the final text (4179 tests; 232 relative
  links, 0 broken; typos clean).
- Link references used in the added text (`i41`, `s103`, `s12`, `s7`, `s81`) are defined.
- Target hooks are secret guards only. `gitleaks stdin` on the file: no leaks. I did not
  run `pre-commit` itself.

I ran the cases through the production `write_review_file` and `parse_review_file`,
from a throwaway script on stdin with synthetic rows (not `decide`, no staging, no ledger):

| Case | Result |
|---|---|
| C318 (control) | approved create |
| C348 | refused at `.0`, three times |
| C349 | refused at `.1`, "not a non-zero amount in whole cents" |
| C350 | refused at the row line, "does not sum to zero" |
| C351 | refused at the row line: not open; currency not allowed |
| C353 | refused at the row line at `?`, `s`, `x` (and `a`) |
| C354 | `.1` corrected: approved, `searches_changed=False`. `.2` corrected: `searches_changed=True`, `approval=None`; next review with `a`: approved. Deleted: `omitted` |
| C355 | `a`: approved, not typed over; as written: `keep` |
| C356, candidates | two candidate lines, both `-`; as written: `keep` |
| C356, withheld row | `?` and `(none)`; as written: `keep` |
| one part, if it were shown | refused at `?`; refused again with the right amount, "needs two parts or more" |
| closed loan account, if it were shown | refused with the right amounts |

**Not run, because no code exists:** the decision to show or withhold a previous split
(C356), and the `previous_split` comment (C352). Also not run: C356's withdrawal, which
is R4's existing rule for an `approved` row at `?`.

## Refuting the evidence

There is no shipped test (brief: docs only).
- **(a) Genuine red?** Yes for the text: the base holds no `previous_split` and no `C348`
  (0 lines); the patched file has both.
- **(b) Production path?** Yes for the outcomes in the table: production renderer and
  parser. **No** for showing or withholding the previous split and for its comment.
- **(c) Fault included?** Yes: changed `.0`, zero part, one cent, closed and
  wrong-currency accounts, the 999,00 EUR split, the single part. The renderer refuses an
  unbalanced row (`ReviewRow.__post_init__`), so I built a balanced one and then set its
  parts to the unbalanced amounts before rendering.

## Follow-ups for the human to file

1. **Build the previous split.** The reader finds the earlier entry, `propose` stages it,
   `Method` gains `previous_split`, and the renderer shows a split that does not balance.
   One trap: the parser takes "is a split" from staging (`bool(row.splits)` in
   `_destinations`, review_parser.py). Where `review-file` withholds the previous split,
   `decide` must not read those staged parts, or it refuses the file as written.
2. **`method = user_split`.** 0005 (:3070-3071) has `decide` record it; no line of `src/`
   writes it.
3. Possibly: whether a corrected loan part should be approved in one review (item 1 of
   *For sign-off*).
