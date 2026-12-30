# Build notes: issue 294, review-spec-user-splits (iteration 4)

One file changed: `docs/design/specs/review-file/v1.md` (136 insertions, 9 deletions). No code
and no test file, as the brief says. `v1.md` line numbers are those of the patched file, `0005`
line numbers those of this base (`14a8909`), where they have moved since the brief.

I started from this bundle's iteration 3 patch. Its approach was not rejected; the carry-forward
names two inaccurate statements in it.

## What changed since iteration 3

| Finding | Fix |
|---|---|
| C235 was cited for a deleted entry whose match is lost | v1.md:1942-1948. C235 now stands for an entry dated outside the match window, C225 for a deleted one. Only the lost match rests on G4; both rest on "0005 bars the split on a match" |
| "a search for one of the parts" | v1.md:1938-1941: "a search in the account of one of the parts". A search looks for the sum there |
| C4: is the evidence enough for a docs change? | Yours to decide, not build work |

I then checked every other sentence of the passage and tightened these. None changes which rows
show the previous split:

- **"so a stale proposal is never booked" is gone.** It is not true where the old parts happen to
  balance (see *For sign-off*, 1).
- **The candidate reason** (v1.md:1939-1941) now says "where the offer allows `m`". Under
  `no_chosen_match` no `m` is allowed anyway, and question 59 says that this row is left out too.
- **The first way out** (v1.md:1979-1981) also covers adding or removing a posting line.
- `match_held` has a bullet of its own (v1.md:1949), and question 59 names it.
- C352 records `shown.transfer` beside `shown.exact`, as R3 asks and C235 shows. C353 also has
  `a`. C355 says "the split as proposed", since "correction" is not a term of this
  specification. Each case names one requirement, like every other row of the table.

## For sign-off

1. **Old amounts can be booked if they balance.** Where a loan instalment stays the same and only
   its interest falls, last month's parts still balance. Nothing aborts, and `a` books last
   month's interest (C355). Only the `?` and the word `previous_split` warn the user. That is what
   0005 §12 and the brief say. The last adversary review raised it, and I changed nothing here.
2. **A copied narration can block a file.** 0005 finds the earlier entry by source account and
   narration alone, so a payer who copies the narration can cause the abort. The last security
   review raised it. Deleting the row's lines clears it.
3. **Correcting a loan instalment usually takes two reviews.** When the loan part changes, its
   search changes, so R3 leaves the row queued, and the next review's `a` approves it (C354).
   Changing that means changing R3 and 0005 §18.1.
4. **"Where it is shown" is narrower than the brief** (v1.md:1923-1963). Added since the brief:
   at least two parts; no recorded match; no `match_held` mark; no kept edit of the user's; each
   part non-zero, in whole cents and in the row's currency; and the gate and candidate conditions
   also cover the previous split's own parts. Without them the user could correct the amounts
   and still be refused, or lose an earlier edit.
5. **The cases are C348 to C357, not C347 up.** C347 was taken after the brief's base.
6. **Open question 50 is already withdrawn** on this base (v1.md:3339). I left it alone. 0005 now
   lets the user write a split on a row the FX gate only queued; the brief's "no FX gate result"
   stays as a choice of v1, and question 59 says so.
7. **C351 goes beyond the brief.** No case showed "open on the row's date, currency allowed" for
   a part of a written split.
8. The brief's three open questions are in questions 59 and 60 (v1.md:3528, :3539).

I read the three review files of iteration 3, not `deferred-findings.json`.

## Changes

| Where | What | Source |
|---|---|---|
| v1.md:1352-1354 | the one queued row that blocks the file, beside the §8.1 quote | 0005:1429-1430, :3082-3085 |
| v1.md:1838-1841 | a written part's amount is compared with neither staging nor the record | 0005:3061-3066; `_part`, `review_parser.py:547` |
| v1.md:1904-1992 | the previous split: what is written, where it is shown, saved as written, corrected | 0005:1432-1439, :3033-3034, :3045-3056, :3078-3085; §7, §10.3 |
| v1.md:2096-2098 | R12 item 1: the comment is `previous_split` and nothing else | 0005:1437 |
| v1.md:2285-2289, :2299 | case range; not built yet; the command cannot show it | |
| v1.md:2959 | C331 lists the new refusals | |
| v1.md:2975-2984 | C348 to C357 | |
| v1.md:3526-3545 | questions 59 and 60, chosen for v1, to confirm | |

The text says "previous split", not "offer": *Offer* is a defined term there with another meaning.

## Criterion 1: every failure and the case that shows it

Graduation criteria, `0005:4091-4096` (brief: 4078-4083):

| Failure or claim | Case |
|---|---|
| a split the user writes is accepted and recorded (booking it is apply's) | C318 |
| a changed `.0` | **C348** (amount, currency, account) |
| a part of zero | **C349** |
| a part in another currency | C318 |
| a part in the source account | C335 |
| parts that miss the amount by one cent | **C350** |
| "abort the parse and record nothing" | each case above; C331 |
| `previous_split` is never pre-marked | **C352** |
| saved unchanged with parts that do not sum, it aborts the parse | **C353** |

Parse rules, `0005:3058-3069` (brief: 3045-3056):

| Sentence | Case |
|---|---|
| Source: "`.0` must be present and equal staging exactly: account, amount, currency." | present: C336; the three: **C348** |
| Source: "Date, amount and currency of the row stay as staged." | date: C332 (last file); amount, currency: C317 |
| Source: "Any difference aborts the parse (exit 5)." | C317, C332, C336, C348 |
| Sum: at least two parts | C339 |
| Sum: numbered from `.1` without gaps | C336 |
| Sum: non-zero | **C349** |
| Sum: whole cents, two decimals, in the row's currency | C318 |
| Sum: exact, in integer cents, no tolerance | **C350** |
| Sum: "Otherwise the parse aborts with the line number (exit 5) and nothing from the file is recorded." | each above; C331 |
| Accounts: open on the row's date, currency allowed | **C351** |
| Accounts: not the source account, not under Equity | C335 |
| Accounts: in the live chart | C324, C340 |

`0005:3070-3076` (what `decide` stores, apply, recovery, the corpus) is not the review file's.

## Criterion 5: "a destination amount is never typed"

Searched in the base text of `v1.md`, ignoring case:

- `never (be )?(edited|typed|changed)|read-only|amounts? (is|are|may|must|cannot)|no amount|not (be )?(edit|type|chang)|cannot (edit|type|change)|only .* edits|fixed`: 43 lines
- `as staged|staging holds|compare[sd]? .*(amount|number)|(amount|number).* compare|differs from|other spelling|typed over either|types over|typed over, it may`: 24 lines

Found: read-only **candidate** lines (R1), fixed **accounts** (R11, trade lines), units rules (R3),
and **one real hit**. R10, *What the parser accepts*, had the parser compare each number with
staging or the review record. Read literally, that forbids a part's amount the user types. Fixed
at v1.md:1838-1841. No other sentence says it.

## Checks run in this iteration

- **`engine/nox.sh gate` on the final text: all 8 sessions passed** (4179 tests; 232 relative
  links, 0 broken; typos clean).
- The link references of the added text are defined and their anchors exist. Every case,
  requirement and question it cites exists. The quotations from 0005 are word for word, but
  for the capital of "For a queued line".
- The target's commit hooks are secret guards only. I ran `gitleaks stdin` on the file with the
  hook's options: no leaks. I did not run `pre-commit` itself.
- `patch.diff` applies to the base.
- **33 checks through the production code**, on the accounts and amounts the cases name, run with
  the project's runner: most through `decide`, a few through its parser or the renderer alone.
  They are a scratch file, not part of the patch: `.nox/probe/test_probe_294.py` in the
  worktree, which git ignores.

| Case | Result |
|---|---|
| C318, for comparison | accepted |
| C348, C349, C350, C351 | exit 5 at the line the case names, staging unchanged, no account, amount or name in the message |
| C352, first file | given those empty screens, the renderer writes `?` and records `no_chosen_match`, no line, and both screens for both accounts |
| C353 | exit 5 at the row line at `?`, `a`, `s` and `x`; an `a` on another row of the file is not recorded either |
| C354 | interest corrected: approved. Loan corrected: `pending`, edit kept. Next review with `a`: approved. Lines deleted: undecided |
| C355 | with `a`: approved, no edit recorded. As written: undecided |
| C357 | same loan sum: approved. Other loan sum: `pending` |
| Ways out | a part added or removed so that the rest balances: approved. An account or `(none)` typed over `(split)` where the parts balance: exit 5 |
| Question 60 | amounts that balance, with `s`, `x` or `?`: skipped, rejected, undecided |
| Reasons for the conditions | `m` beside parts that do not balance: exit 5, and it parses where they balance. One part, a closed account, or a `match_held` row: the corrected split is refused |

How the unbalanced rows were made: the renderer refuses parts that do not balance
(`review_file.py:272`). So I rendered a balanced split, then changed the amounts in staging and in
the file and added the comment line by hand. In the *next review* of C354 the renderer was handed
the user's split.

**Not shown by a run, because no code exists:**

- the decision to show or withhold the previous split (C356) and its comment (C352);
- the refusal over a **lost** match, and the C235 row. `decide` does not look a matched entry up
  in the ledger yet (`decide.py:36-39`), so those reasons rest on G4 and §12;
- `approved` in the review record. `decide` does not write it yet (same lines). I checked the
  approval the parser returns instead.

## Refuting the evidence

No test ships (brief: docs only), so C4-verify reports UNVERIFIABLE, as the brief expects.

- **(a) Genuine red?** For the text, yes: the base has 0 lines with `previous_split`, 0 with
  `C348` as a case and 0 with a part of `0,00 EUR`; the patched file has 5, 1 and 1. For the 33
  checks, **no**: the parser is unchanged, so they pass with or without the patch. They show that
  the stated outcomes are what the parser does, not that the patch changes anything.
- **(b) Production path?** Yes for the table above: `decide`, the parser, staging and a loaded
  Beancount ledger. **No** for what is listed as not run.
- **(c) Fault included?** Yes: the unbalanced split, the changed loan sum, the closed account, the
  single part and the `match_held` row. The lost match is not exercised.

## Follow-ups for the human to file

1. **Build the previous split.** The reader finds the earlier entry, `propose` stages it, `Method`
   (`review_file.py:52`) gains `previous_split`, and the renderer shows a split that does not
   balance. One trap: the parser takes "is a split" from staging (`_destinations`,
   `review_parser.py:490`). Where `review-file` withholds the previous split, `decide` must not
   read those staged parts, or it refuses the file as written.
2. **`method = user_split`.** 0005 (:3070-3071) has `decide` record it; no line of `src/` writes it.
3. Perhaps: whether a corrected loan part should be approved in one review (*For sign-off*, 3).
