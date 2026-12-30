# Build notes: issue 294, review-spec-user-splits (iteration 3)

One file changed: `docs/design/specs/review-file/v1.md` (128 insertions, 9 deletions).
No code and no test file, as the brief says. `v1.md` line numbers are in the patched file;
`0005` line numbers are those of this worktree (they moved since `57a9443`).

I started from this bundle's own iteration 2 patch, because the carry-forward cites its lines.

## What changed since iteration 2

| Finding | Fix |
|---|---|
| C5: the text delayed the approval for any corrected loan amount | v1.md:1979-1986 now follows R3: the **set of searches** decides, and a search looks for the **sum** of the parts in an account. New case **C357**: moving an amount between two parts of one loan account approves at once; changing their sum does not |
| Conditions did not exclude a `pending` row that holds a match | New condition (v1.md:1940-1945): the row holds no match, of either source. New variant in **C356**: a `search` match whose entry the user deleted. Question 59 names it too |
| Same trap, found while checking the one above | The new condition also excludes a row marked `match_held`: `decide` refuses every `a` there (`review_parser.py:959`), a corrected split included |
| C4: is the evidence enough for a docs change? | No build work. The full gate ran here this time, with its installs (*Checks*) |

I then looked for further rows where the first way out ("type the right amounts") fails, by
going through every refusal of an `a` in `review_parser.py` (`_destinations`,
`_written_split`, `_decision`, `_gate`, `_checked_create`). Each is now excluded by a
condition, except a source account that is not open: that queues the row and refuses no file
(R11, C346).

The deferred findings are untouched, and I did not read them.

## For sign-off

1. **Correcting a loan instalment usually takes two reviews.** When interest and principal
   both change, the loan search changes, so R3 leaves the row queued and the next review's
   `a` approves it (C354). This is R3's existing rule. Changing it means changing R3 and
   0005 §18.1.
2. **The case numbers are C348 to C357, not C347 up.** C347 was taken after the brief's base.
3. **Open question 50 is already withdrawn** on this base (v1.md:3333). I left it alone.
   0005 now lets the user write a split on a row the FX gate only queued. The brief's
   "no FX gate result" is kept as a v1 choice, and question 59 says so.
4. **"Where it is shown" is narrower than the brief** (v1.md:1923-1957). Please check these
   additions:
   - at least two parts (iteration 1's finding);
   - no recorded match and no `match_held` (iteration 2's finding);
   - no kept user edit. Otherwise the previous split would replace the edit that 0005 §7
     says the next review proposes, and item 1 would never end;
   - each part is non-zero, in whole cents and in the row's currency;
   - the FX gate and candidate conditions also cover the previous split's own parts.
5. **C351 goes beyond the brief.** No case showed "open on the row's date, currency allowed"
   for a part of a written split.
6. The brief's three open questions are in questions 59 and 60 (v1.md:3522, :3531).

## Changes

| Where (patched) | What | Source |
|---|---|---|
| v1.md:1352-1354 | the one queued row that blocks the file, beside the §8.1 quote | 0005 §12 (:3078-3085), §8.1 |
| v1.md:1838-1841 | a written part's amount is compared with neither staging nor the record | 0005 §12 (:3061-3066); `_part`, `review_parser.py` |
| v1.md:1904-1986 | the previous split: what is shown, where, saved as written, corrected | 0005 §8.1 (:1433-1439), §12 (:3033, :3078-3085), §7, §10.3, §18.1 |
| v1.md:2090-2092 | R12 item 1: the comment is `previous_split`, nothing else | 0005 §8.1 |
| v1.md:2279-2283, :2293 | case range; not built yet; the command cannot show it | |
| v1.md:2953 | C331 lists the new refusals (C357 refuses nothing) | |
| v1.md:2969-2978 | C348 to C357 | |
| v1.md:3520-3538 | questions 59 and 60, chosen for v1 | |

The text says "previous split", not "offer": *Offer* is a defined term here with another
meaning.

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

Searched in iteration 1 on the same base text, not repeated. Case-insensitive, in v1.md:
- `never (be )?(edited|typed|changed)|read-only|amounts? (is|are|may|must|cannot)|no amount|not (be )?(edit|type|chang)|cannot (edit|type|change)|only .* edits|fixed`
- `as staged|staging holds|compare[sd]? .*(amount|number)|(amount|number).* compare|differs from|other spelling|typed over either|types over|typed over, it may`

Found: read-only **candidate** lines (R1), fixed **accounts** (R11, trade lines), float and
units rules (R3), and **one real hit**. R10 *What the parser accepts* had the parser compare
each number with staging or the record, which read literally forbids a typed part amount.
Fixed at v1.md:1838-1841. No other sentence says it.

## Checks

- `nox -s gate` through `engine/nox.sh`, on the final text: all 8 sessions passed (4179
  tests; 232 relative links, 0 broken; typos clean).
- The link references used in the added text are defined.
- The target's hooks are secret guards only. `gitleaks stdin` on the file: no leaks.
  I did not run `pre-commit` itself.

Run this round through the production `parse_review_file`, from a throwaway script with
hand-built files, synthetic rows and review records (not `decide`, no staging, no ledger):

| Case | Result |
|---|---|
| C353 | refused at the row line at `?`, `s` and `x` |
| C354 | interest corrected: approved. Loan corrected: `searches_changed=True`, no approval; the next review with `a`: approved. Deleted: `omitted` |
| C355 | `a`: approved, not typed over. As written: `keep` |
| C357 | redistributed: approved, `searches_changed=False`. Sum changed: `searches_changed=True`, no approval |
| `match_held`, if it were shown | a corrected split with `a`: refused, "has to be confirmed first" |

Run in iteration 2 and not repeated (the parser and these case texts are unchanged): C348
refused at `.0` three times; C349 at `.1`; C350 and C351 at the row line; C356's candidate
variant (two lines, both `-`), its withheld row, and the single part.

**Not run, because no code exists:**
- the decision to show or withhold a previous split (C356), and its comment (C352);
- the refusal over a **lost** match. The spec has it as G4 (C225), but `decide` does not
  look a match's entry up yet (architecture ch. 5, *What `decide` does not do yet*), so the
  new condition rests on G4's text there;
- C356's withdrawal, which is R4's existing rule for an `approved` row at `?`.

## Refuting the evidence

There is no shipped test (brief: docs only), so C4-verify reports UNVERIFIABLE.
- **(a) Genuine red?** Yes for the text: the base holds no `previous_split` and no `C348`
  (0 lines); the patched file has both. No executable test goes red, since no code changes.
- **(b) Production path?** Yes for the outcomes in the table: the production parser. **No**
  for what is listed under *Not run*.
- **(c) Fault included?** Yes: the unbalanced split, the changed loan sum, the `match_held`
  row. The lost match is not exercised (above).

## Follow-ups for the human to file

1. **Build the previous split.** The reader finds the earlier entry, `propose` stages it,
   `Method` gains `previous_split`, and the renderer shows a split that does not balance.
   One trap: the parser takes "is a split" from staging (`bool(row.splits)` in
   `_destinations`, `review_parser.py`). Where `review-file` withholds the previous split,
   `decide` must not read those staged parts, or it refuses the file as written.
2. **`method = user_split`.** 0005 (:3070-3071) has `decide` record it; no line of `src/`
   writes it.
3. Possibly: whether a corrected loan part should be approved in one review (item 1 of
   *For sign-off*).
