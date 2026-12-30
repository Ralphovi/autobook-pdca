# Build notes: issue 294, review-spec-user-splits

One file changed: `docs/design/specs/review-file/v1.md` (112 insertions, 9 deletions).
No code and no test, as the brief says. Line numbers below are in the patched file.
`0005` line numbers are those of this worktree (they moved since `57a9443`).

## For sign-off: read these first

1. **Correcting a loan part and marking `a` does not approve on the first round.**
   R3 (*A destination typed over*) compares the searches the review ran. A part to
   `Passiva:…` is searched in that account, so a new amount changes the search.
   `a` then queues the row with the edit, and a second review's `a` approves it.
   This is what the production parser does today (`searches_changed=True`,
   `approval=None`). The loan is the main use of this feature. It is existing R3
   behaviour, so I described it (v1.md:1966-1971, C354) and did not change it. If
   one round is wanted, R3 needs an exception. That is its own issue.
2. **The case numbers are C348 to C356, not C347 up.** C347 was taken after the
   brief's base (`d1cd83f`). The brief's `grep -c "C347"` = 0 no longer holds;
   `C348` printed 0 on this base.
3. **Open question 50 is not open any more.** `79d162a` settled it in 0005 §12
   and withdrew it (v1.md:3317). I left it alone. 0005 now lets the user write a
   split on a row the FX gate only queued. The brief's condition "no FX gate
   result" is kept, so it is now a v1 choice, and question 59 says so.
4. **I narrowed "where it is shown" further than the brief** (v1.md:1923-1950).
   Please check each:
   - no kept user edit. Without this the previous split would replace the edit
     that 0005 §7 says the next review proposes, and item 1 would loop for ever;
   - each part is non-zero, whole cents and in the row's currency. An earlier
     entry on a multi-currency source can be in another currency;
   - the FX gate and candidate conditions also cover the previous split's own
     parts. A gate hold on a part would refuse the file after the user had
     corrected the amounts, the same trap as a closed account.
5. **One case beyond the brief, C351.** No existing case showed "open on the
   row's date, currency allowed" for a part of a written split.
6. **One sentence fixed that the brief did not point at** (v1.md:1836-1841, see
   criterion 5).
7. The brief's three open questions (whole-file abort at `?`; at `s`/`x`; no
   offer beside candidates) are in questions 59 and 60.

## Changes

| Where (patched) | What | Source |
|---|---|---|
| v1.md:1352-1354 | the one queued row that blocks the file, beside the §8.1 quote | 0005 §12 (:3078-3085), §8.1 |
| v1.md:1836-1841 | a written part's amount is compared with neither staging nor the record | 0005 §12 (:3061-3066); `_part`, review_parser.py:547 |
| v1.md:1904-1971 | the previous split: what is shown, where, and saved as written | 0005 §8.1 (:1436-1439), §12 (:3033, :3078-3085), §7 (:1244), §10.3 |
| v1.md:2072-2076 | R12 item 1: the comment is `previous_split`, nothing else | 0005 §8.1 |
| v1.md:2264-2269, :2278 | case range; not built yet; the command cannot show it | |
| v1.md:2938 | C331 lists the new refusals | |
| v1.md:2954-2962 | C348 to C356 | |
| v1.md:3504-3522 | questions 59 and 60, chosen for v1 | |

The text says "previous split", not "offer", because *Offer* is a defined term in
this spec (*Conventions*) with another meaning.

## Criterion 1: every failure and the case that shows it

Graduation criteria, `0005:4091-4096` (brief: 4078-4083):

| Failure or claim | Case |
|---|---|
| a user-written split is accepted and recorded ("booked exactly"; booking itself is apply's) | C318 |
| changed `.0` | **C348** (amount, currency, account) |
| a part of zero | **C349** |
| a part in another currency | C318 |
| a part in the source account | C335 |
| parts miss the amount by one cent | **C350** |
| "abort the parse and record nothing" | each case above ("exit 5"), C331 |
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

Searches of v1.md (case-insensitive):
- `never (be )?(edited|typed|changed)|read-only|amounts? (is|are|may|must|cannot)|no amount|not (be )?(edit|type|chang)|cannot (edit|type|change)|only .* edits|fixed`
- `as staged|staging holds|compare[sd]? .*(amount|number)|(amount|number).* compare|differs from|other spelling|typed over either|types over|typed over, it may`

Found:
- read-only **candidate** lines (R1, v1.md:297-318);
- fixed **accounts** (R11 table, trade lines);
- float and units rules (R3);
- **one real hit**, R10 *What the parser accepts*: the parser MUST compare each
  number with what staging or the record holds and abort on any other spelling.
  It never used the word "typed", but read literally it forbids a typed part
  amount. Fixed.

No other sentence says it.

## Checks

- `nox -s gate`: all 8 sessions passed (4179 tests). It needed `pypi.org` and
  `files.pythonhosted.org`. After the last wording edits I re-ran only
  `nox -s typos docs` (passed; 232 relative links, 0 broken).
- Link references used in the added text (`s7`, `s12`, `s81`, `i41`, and `s103`
  added last) are all defined in the file.
- pre-commit: the repo's hooks are secret guards only. I ran `gitleaks stdin` on
  the file: no leaks. I did not run `pre-commit` itself.
- `grep -c previous_split v1.md`: 0 before, 5 after.
- C4-verify is expected to report UNVERIFIABLE (docs only).

Outcomes of C348 to C355 were run through the production renderer and parser
(`write_review_file`, `parse_review_file`) from a throwaway script on stdin.
Reported lines and reasons:

| Case | Parser result |
|---|---|
| C348 | line of `.0`: "amount or currency differs from staging" (twice), "source account cannot be edited" |
| C349 | line of `.1`: "not a non-zero amount in whole cents" |
| C350 | row line: "the split does not sum to zero" |
| C351 | row line: "not open on the row's date"; "does not allow the row's currency" |
| C353 | row line, at `?`, `s`, `x` (and `a`): "does not sum to zero" |
| C354 | no `shown`: create, approved. With `shown`: create, `approval=None`. Deleted: `omitted` |
| C355 | create of the proposed split, not typed over; unchanged: `keep` |

**Not run:** C356 (no code decides whether to show a previous split; the
withdrawal in its third file is R4's table row `approved` + `keep`), and C352's
`previous_split` comment (the renderer has no such method).

## Refuting the evidence

There is no shipped test (brief: docs only).
- **(a) Genuine red?** Yes for the text: reverted, `previous_split` and `C348`
  both print 0, and no case has a zero part.
- **(b) Production path?** Yes for the outcomes above: production parser and
  renderer. No for C356 and the comment form, which have no production code.
- **(c) Fault included?** Yes: changed `.0`, zero part, one cent, closed and
  wrong-currency accounts, and the 999,00 EUR split. The renderer refuses an
  unbalanced row (`ReviewRow.__post_init__`, review_file.py:272), so I rendered a
  balanced one and then set the staged parts and file amounts to 999,00, as
  `test_a_split_that_does_not_sum_to_zero_aborts` does (tests/test_decide.py:1462).

## Follow-ups for the human to file

1. **Build the previous split.** The reader finds the earlier entry, `propose`
   stages it, `Method` gains `previous_split` (review_file.py:52), and the
   renderer shows a split that does not balance (review_file.py:272).
   One trap: the parser takes "is a split" from staging
   (`bool(row.splits)`, review_parser.py:502). Where `review-file` withholds the
   previous split (v1.md:1949-1950), `decide` must not read those staged parts,
   or it refuses the file as written.
2. **`method = user_split`.** 0005 (:3070-3071) has `decide` record it. No line
   of `src/` writes it (`grep -rn user_split src/` finds nothing).
3. Possibly: whether R3 should let a corrected amount on a loan part be approved
   in one round (item 1 above).
