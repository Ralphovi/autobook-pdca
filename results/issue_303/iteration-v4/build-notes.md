# Build notes: issue 303, drop `x` for bank lines (attempt 4)

Line numbers are those of the patched files. "Base" is the target before the patch,
`b76581f`. `0005`, `v1.md` (review file) and `recovery` are the three documents the brief
names; `src/…` paths are given in full.

## 1. In short

- The review file takes no `x` on a bank line any more. `decide` refuses it (exit 5, one
  fixed text), `review-file` writes none, and opening an older store turns the rows an
  earlier `x` left `rejected` into `skipped`, once. The documents say the same.
- This attempt corrects the two points that sent attempt 3 back (section 2). Both were in
  the documents. The code is that of attempt 3 but for one docstring. One test is stronger.
- On the final patch the full gate passes (4671 tests), the red-to-green check passes
  (1680 tests pass with the fix, 63 of them fail without it), and the threat-model check
  passes (section 5).
- **For you to decide** (section 6): the brief's four decisions, one new question, and
  whether to split.

## 2. What sent attempt 3 back, and what changed

### 2.1 "Never created again" did not cover a lost match

0005 §11.2 gave a reason for the rule: the user's entry still carries the row's
`autobook-id`. That is not true of every row `resolve --reject` can reject. A row that had
only matched an entry never wrote one (recovery case CS15). And the entry a row wrote can
have been deleted, or never have reached the file the user kept (recovery R6). The text did
not say what holds for these rows, nor how a line the user books by hand comes back.

Now one place has the whole rule, 0005 §11.2, *A rejected row* (`0005:2904-2926`):

- Autobook never creates the line again, whatever has become of its entry.
- Where `propose` finds exactly one candidate, be it the entry that was left or one the user
  has booked by hand, the row is `pending` again with that entry as its match, and the next
  review shows it to be confirmed. (This also answers the deferred finding that §11.2 does
  not say how such a row gets its match approved.)
- Where it finds none or several, the row stays `rejected` and is in no review.
- The rule against a create still holds once the row is back.

The other places point to it: 0005 §10.4 (`:2389-2398`), §18 (`:3453`), §18.1 (`:3851`);
recovery R6 (`:698`), R8.4 (`:1433-1443`), *Staging columns* (`:2053`); `v1.md`
*Conventions* (`:102`), R5 (`:1410`), C244 and the new C246 (`:2824`, `:2826`); chapter 5
(`:896-900`); the threat model (`:1085`).

**Still open on purpose:** how the store and the review file hold that rule once the row is
back. It needs a column that #38 brings, and it is an approval rule, so it is yours to
decide. It is question 61 of the review-file specification (`v1.md:3387`).

### 2.2 The label F5 stood for two reviews

F5 was the evidence-only review of the withdrawn case C149, and the new case C245 used the
same label for another review. C245 now uses F11, a label never used before (`v1.md:2825`),
and the specification says that C149 and F5 are withdrawn and not reused (`v1.md:2204`).
I compared all case numbers, question numbers and review labels with the base: 18 cases are
withdrawn, 7 are new (C240 to C246), and no withdrawn name has a new meaning.

### 2.3 Also changed in this attempt

- Recovery case CS11 points to 0005 §10.4, as D4 asks (`recovery:1607`).
- `test_a_rejected_row_is_in_no_review_whatever_its_candidates`
  (`tests/test_review_no_reject.py:403`) replaces a weaker test. Its ledger now holds both
  the row's own entry and an unrelated one of the same amount. It checks the review and its
  stored record, before and after a `propose`.
- The docstring of `_offer` (`src/autobook/pipeline/review_file.py:488`).

## 3. The patch, criterion by criterion

| Criterion | Where |
|---|---|
| D1 | the list in section 8: 471 hits on the base, each with what became of it |
| D2, decision 1 and the group rule | 0005 §10.4 `:2391-2398`; gone from §10.3 (base `:1778-1785`) |
| D2, decision 2 | 0005 §11.2 `:2872`, `:2904-2926` |
| D2, decision 3 | 0005 §18.1 `:3846-3858` |
| D2, decision 4 | 0005 §12 `:3137-3139` |
| D2, no contradiction left | §7 `:1287`, §11.2 `:2872`, §18.1 `:3851` |
| D3 | `v1.md`: offers `:113-159`; decide table, `rejected` unreachable `:854`, an edit on an `unverified` row `:858`; G1 withdrawn `:924`; `x` is no status `:1716`; withdrawn cases `:2204-2212`; new cases `:2820-2826`; questions 35, 36, 55 `:3114`, `:3116`, `:3214` |
| D4 | `recovery`: R4 item 2 `:505`, R8.4 `:1427-1443`, CS11 `:1607`; also CS2, CS13, CS15 and the table of what they cover, which marked `x` too |
| C1 | `src/autobook/pipeline/review_parser.py:82-95`, `:342-351`; the outcomes of a rejection are gone from `src/autobook/pipeline/decide.py` (base `:465`, `:721`, `:729`) |
| C1b | `review_parser.py:86`; `decide.py:437` |
| C2 | `src/autobook/pipeline/review_file.py:850-854`; `_offer` refuses a `rejected` row `:494` |
| C3 | `src/autobook/staging.py:122`, `:306-317`, `:803`; the exception is written down at `staging.py:28-35` and in chapter 5 `:2845-2862` |
| C4 | `review_parser.py:82-90`; `decide.py:503`. `rule_accept.py` and `rule_candidates.py` are not in the patch |
| C5 | the gate (section 5); 268 relative links, 0 broken |

The threat model follows the code: the store's version and its one row-changing step
(`.oss-scanner/threat_model.md:51`, `:66-74`), the refusal of `x` (`:784`), and what is
trusted (`:972`).

The fixed text: *`x` is no decision on a bank line: leave `?`, or mark `s` where the row
takes it*. It is true for every row, and the test follows its advice for each offer and
status.

The peers the brief names: the refusal sits beside the other status checks and is raised as
they are (`review_parser.py:342-351`). The upgrade is a step like those for versions 4 and
5. An upgraded row looks like the one `case "skip"` leaves (`decide.py:706`).

**Two files the brief names needed no change.** `tests/test_review_loop.py` marks no `x` on
the base. `docs/design/specs/apply-in/v1.md` says "the user rejected it" (`:2260`) of an
`unverified` row, which is `resolve --reject`; nothing in it says a review file does it.

## 4. What I ruled out, and what it would cost

**For the rule of section 2.1**

- *A rule per case: only a row that wrote an entry is barred from a create.* It books a line
  twice. In CS15 the user changed the narration of the matched entry. The entry is still in
  the ledger, but for Autobook the match is lost. A create would stand beside it. Autobook
  cannot tell an edited entry from a deleted one (0005 §8.2, *A matched entry that
  changes*).
- *The bar ends when the row comes back.* The same double booking, one step later: the user's
  new entry is matched and then deleted, while the edited first entry is still there.
- *Settle question 61 now, with a no-create offer confirmed by `m`.* I wrote this for 0005
  first and took it back. The documents say in 16 places which rows take `m`, and each would
  have to change: 0005 `:145`, `:1552`, `:1566`, `:1786`, `:2754`, `:3132`, `:3394`; chapter 5
  `:1853`, `:2726`, `:2942`; chapter 6 `:44`, `:421`; threat model `:1108`; `v1.md` `:331`,
  `:2989`, `:3020`. It changes an approval rule the brief does not mention.
- *Settle it now with a refusal in `decide`.* It needs a column that says the row was once
  rejected (schema version 8), a rule in R4, and changes to the two comments that say "a
  books the line again" (R4, R12). Nothing can set that column before #38, so it would be
  code no command reaches.

**From the earlier attempts, still valid**

- *Turn `rejected` into `skipped` in every `propose`, without a schema version.* That would
  also undo what `resolve --reject` records later, against decision 2.
- *Remove `evidence_only` from the parser as well.* A review recorded before the upgrade can
  still hold that offer, and `_STATUSES[offer]` (`review_parser.py:946`) would then end in a
  `KeyError`. It stays in three places (`:87`, `:716`, `:807`), takes only `?`, and has a
  test (`tests/test_decide.py:1162`).

## 5. Evidence

All of it from this attempt, on the final patch:

| Check | Result |
|---|---|
| `engine/nox.sh gate` | all 8 sessions pass; 4671 tests passed, 15 deselected (they need a live paperless) |
| `engine/scripts/run-verify.sh` (C4) | pass: 1680 tests pass with the fix; 63 of them fail with the production change taken out |
| `engine/scripts/check-threat-model-touch.sh` (T2) | pass |
| the patch on a clean copy of the base | applies, and gives exactly the tested files |
| the repository's commit hooks | no file they forbid; the `gitleaks` installed here (8.21.2, the hook pins 8.30.1) finds nothing in the 24 files |

**(a) Does the test fail without the fix? Yes.** The C4 check takes the production change
out and runs the same tests. 63 fail: 52 of the 74 in the new file and 11 in the files that
were updated. The 52 are C1 for each of 7 offers and 6 statuses (42), one `x` refusing the
whole file, the two messages that named `x`, the comment of a held match, the renderer's
refusal, and the five of the upgrade. The other 22 are guards and pass on the base too: what
each offer still takes (7), how a row gives up the entry an undo would remove (14), and a
`rejected` row being in no review (1).

**(b) Does it drive the production code? Yes.** The tests call `autobook propose`,
`review-file` and `decide` through `autobook.cli.main`, and `staging.open_store` and
`open_as_is` on real SQLite files. Nothing is mocked. Where no command can write a review
yet, the production renderer writes it from typed rows and the production store records it.

**(c) Does the fixture hold the failing element? Yes.** Files with `x` for every offer and
status; a version 6 store with `rejected` rows without a match, with a `search` match and
with a `chosen` one, next to rows of every other status; a ledger that holds a rejected
row's own entry and an unrelated one of the same amount, with a check that both really are
its candidates; a ledger with an identical copy that hides an `m`.

**Set by hand, because no command writes it yet:** the statuses `applied` and `unverified`,
the status `rejected` as `resolve --reject` will leave it, chosen matches, and the offer
`evidence_only` of an older review.

**What no test shows.** `resolve --reject` is not built (#38). That a rejected line is never
created again, how the row comes back, and which rows are rejected together are rules in
the documents only. The cases C246, C48 and CS11 are there for whoever builds it.

**To see the change by hand:** mark `x` on a pending row of a file `autobook review-file`
wrote and run `autobook decide` on it. Before: exit 0, and the row is `rejected`. Now: exit
5, the line number and the text above, and nothing is recorded.

No external tool or service was missing.

## 6. For your sign-off

1. **The brief's four decisions**, built as proposed:
   1. An `unverified` row's claim is given up only with `autobook resolve --reject`. No row
      can be `unverified` before #38, but #38 must then bring that command with it.
   2. Rows that are `rejected` today become `skipped`, once. After that, only
      `resolve --reject` gives the status; such a row is in no review and never created again.
   3. Nothing replaces the evidence-only review. An unrelated entry of the same amount can
      keep a closing balance deferred until you change the ledger.
   4. An account typed over is enough as a negative example.
2. **New, question 61:** once such a row is back in the review, what stops an `a` from
   creating the line? I recommend the no-create offer: it refuses every `a` already, so no
   mark can book the line twice. The documents then have to allow `m` on such a row, in the
   16 places listed in section 4. The answer can wait until #38 starts.
3. **A consequence of decision 2 to know about.** Two lines of the same amount that are
   rejected together (recovery CS9, CS11) are each other's second candidate. Both stay
   `rejected` until you change the ledger, for example by moving one entry's date out of the
   other line's five-day window. Once one row is back and claims its entry, the other
   finds only its own.
4. **One change or two?** The brief recommends the documents first, then the code. The patch
   holds both. If you split it, the threat model and chapter 5 go with the code, since they
   describe the code as built.
5. **Order of merging.** The patch is made against the harness's integration tree, not
   against `main`. That tree holds #279 and #322, which this change needs, and also #292,
   #293, #294 and #299, which edit the same files. They have to be on `main` first.
6. **The undo text** (0005 §10.5 `:2492-2510`, `AGENTS.md:498-502`, chapter 6 `:708-713`)
   goes beyond the brief, which leaves undo out. The old text said the user "rejects" a
   blocking row, which no longer works, and attempts 1 and 2 were sent back over it.
7. The patch changes a contract and the approval rules, so it needs your approval in any
   case (INTEGRATION §4). The other deferred findings are untouched.

## 7. Follow-ups

- **#38** has to bring, with `resolve --reject`: the search of `propose` for a `rejected` row,
  its return to the review, the column that remembers the rejection, and question 61. The
  docstring in `src/autobook/pipeline/correlator.py:160` already speaks of a `rejected` row
  and is right again then.
- **#39:** 0005 §10.5 tells the user to remove the identical copy and "not the entry
  Autobook wrote". That does not fit where Autobook wrote both entries. There the later batch
  is undone first.
- Proposal 0003 still shows `x` for bank lines (`:171`, `:218`, `:234`), and so does
  proposal 0001 (`:773`). Both are withdrawn when 0005 is accepted.

**A limit of these notes.** I could not read the build notes of attempt 3: the session's
permissions refused it, and I did not try another way. So this file is written new, and the
list below is made from the base, not copied.

## 8. D1: every hit of the search, and what became of it

The search on the base: `` `x` ``, "reject", "evidence-only" (also `evidence_only`), and a
bare `x`, with a capital or a small first letter, line by line in the six files of D1. A script
checked that each of the 471 hits has exactly one entry here, that every line called "kept"
still stands word for word, and that every line called "changed" does not. The numbers are
lines of the **base**.

#### 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`): 167 hits, 33 changed or gone, 134 kept

| Base line | What became of it |
|---|---|
| 145 | §1: a no-create row of a multi-currency source is shown "for `m` or `s`" |
| 1199 | §7: a trade line without a clearing account is "only matched, also to an entry the user writes by hand"; "or rejected" is gone |
| 1287 | §7: "(`x` rejects the line for good)" is gone (the contradiction the brief names) |
| 1339, 1346 | §7, multi-currency source: `x` dropped from both lists of marks |
| 1428 | §8.1: `(none)` is accepted "on a row left at `?` or `s`" |
| 1584 | §8.2: "No mark on the row line rejects the line: one the user will not book as proposed is marked `s` and booked by hand" |
| 1593 | §8.2, *A held match*: `x` dropped from the marks that decide the row |
| 1778, 1780-1782, 1784, 1785 | §10.3: `x` and the group rule are gone here; the rule is now §10.4's, for `resolve --reject ID` |
| 2393 | §10.4: rewritten. The group rule stands here, and "never creating a second entry" points to §11.2, *A rejected row* |
| 2489 | §10.5: "undoes or rejects them first" is a list of how each kind of row gives up the entry; only an `unverified` one is rejected, with `resolve --reject` |
| 2854 | §11.2: "the user rejected it" is gone; a line the user will not book is marked `s`; a `rejected` row has a paragraph of its own |
| 3028 | §12: a split left at `?` or `s` |
| 3086 | §12, *Status*: "`x` reject (recorded as a negative example)" is gone; "No mark rejects a bank line", and an account typed over is the example Autobook learns from |
| 3108 | §12: a `?` or `s` row may keep `(none)` |
| 3405, 3406 | §18, *When a phase lands*: a row `resolve --reject` rejected keeps its rejection and is never created; the evidence-only sentence is gone |
| 3476 | §18.1: a trade line without a clearing account is queued "to match, or to book by hand" |
| 3514, 3515 | §18.1, a changed memo: names `resolve --reject`; the evidence-only clause is gone |
| 3682 | §18.1: "or skip it"; "or reject it" is gone |
| 3797-3802, 3804 | §18.1, evidence that defers a balance: the evidence-only decision stays for an FX leg the gate holds back; nothing offers it for a `rejected` or a skipped row, and the text says what that costs (decision 3) |

Kept, word for word:

- `x` in the rule candidate file (the brief: stays): 258.
- the evidence-only decision for an `out_of_scope` line, which 0005 keeps (§1, §7, §18.1). It never rejected anything: 147, 1292.
- the row status `rejected`, or `resolve` rejecting a row; both stay, for `resolve --reject`: 1496, 1805, 2382, 2412, 2440, 2447, 2738, 2851.
- the content of a failed batch, kept as a pre-image (`kind = rejected`): 291, 1978, 2222, 2224, 2225, 2337, 2811, 4070.
- the answers of the language model that are not accepted: 1112.
- another meaning: a formula in `x`, Beancount's parser, alternatives that were rejected: 1022, 1699, 3998, 4014.
- a statement or file rejected at admission, or input that is refused (the brief: stays): 37, 141, 163, 166, 233, 292, 319, 322, 342, 350, 358, 369, 375, 377, 392, 417, 421, 436, 445, 447, 464, 481, 483, 486, 492, 497, 501-503, 505, 536-537, 545, 567, 578, 595, 608, 612, 627, 632, 646, 649, 651, 653-654, 656-657, 671, 674, 679-681, 694-695, 698, 700, 704, 708, 712, 714-715, 731, 762, 764, 773, 781, 783, 795, 797, 800, 806, 812, 814, 820, 847, 859, 870, 874, 878, 881, 887, 2667, 2671, 2674, 2695, 2824, 2827-2828, 2964, 3269, 3274, 3409, 3428, 3859-3860, 3875, 4008, 4054, 4056, 4059, 4088, 4177, 4195, 4198, 4264, 4266-4267, 4276, 4305, 4311.

#### v1.md (`docs/design/specs/review-file/v1.md`): 177 hits, 174 changed or gone, 3 kept

| Base line | What became of it |
|---|---|
| 44, 62, 97, 138, 354, 415, 467, 800, 1036, 1470-1472, 1475, 1476, 1523, 1602, 1624, 1626, 1629, 1630, 1634, 1637, 1790, 1974, 2043, 3008, 3020, 3021, 3539, 3543 | `x` dropped from a list of marks (R1, R3, R4 to R6, R10, R11, questions 7, 11 and 60) |
| 102, 103, 105 | *Conventions*: "Evidence-only row" is replaced by "Rejected row": in no review |
| 111, 150, 183, 197, 335, 581, 1461, 3075, 3077-3079, 3100, 3557 | the offer `evidence_only` or the evidence-only row leaves a list, a table or a rule (*Offer*, R1, R3, R5, questions 14 and 17, *Left open*). *Conventions* records that the offer is withdrawn and its name not reused |
| 208, 209, 2108, 2137 | the evidence-only comment is gone (R1, R12) |
| 423, 425, 1481-1483, 1486-1488, 1491 | R1 and R5: the rules of an evidence-only row are gone; R5 has a short paragraph *A rejected row* instead |
| 769, 925, 930, 951, 956, 981, 986, 987, 989, 1606 | G1 is withdrawn, its name not reused; 0005 §10.4 has the rule for `resolve --reject` |
| 786, 819 | R4: the decision `reject` is gone from the decode table and from *Same* |
| 844, 847, 849, 851, 852 | R4, decide table: `rejected` leaves these status cells |
| 855-857, 862 | R4, decide table: the rows of `reject`, and of a `rejected` row, are gone; one row says that the status is `unreachable` and why |
| 861 | R4, decide table: "exit 5: an `unverified` row takes no edit" |
| 872 | R4, decide table: `reject` leaves the cell; `skip` on an `applied` row still exits 5 |
| 874 | R4, decide table: "until `resolve` validates or rejects it" |
| 1048, 1142, 1143, 3153, 3479, 3480 | R4 (G3, its exception), questions 27 and 58: `x` and `rejected` dropped |
| 1172, 1175, 1176, 1179, 1193, 1194, 1203, 1222, 1376, 1378, 3402, 3404 | R4 (G4, *A lost match*), question 56: only `s` gives a lost match up; what was said of a `rejected` row in a later review is gone |
| 1324, 1325, 2134, 2687 | a held match: the comment and its rule no longer offer `x` as a way out (R4, R12, example F10) |
| 1495, 1496, 1598, 1599 | R5, *Effect* and *Observable*: now told of a no-create row |
| 1577 | R5: a judgement under an `unverified` row ends only through a review that lists the row once it is no longer `unverified` |
| 1613, 1614 | R6: the exception for a rejected no-create row is gone |
| 1647-1649 | R6, *Observable*: told with `s` |
| 1772 | R9: a row gets a new revision "when `autobook resolve --reject` rejects it" |
| 2417, 2418, 2424, 2427, 2428, 2434, 2443 | E3: the two rejected rows and their comments are gone; the FX-held row stays |
| 2774, 2779, 2780, 2782, 2786, 2795, 2797, 2807, 2872, 2877-2880, 2883, 2908 | C35, C40, C41, C43, C47, C56, C58, C69, C149, C170 to C173, C176, C220: withdrawn, IDs not reused (with them C37, C38 and C42, which the search does not hit) |
| 2752, 2756, 2757, 2771, 2799, 2818, 2856, 2858, 2863, 2868, 2875, 2891, 2893, 2901, 2902, 2904, 2911, 2916, 2917, 2948, 2963, 2968, 2969, 2971, 2980 | C8, C13, C14, C32, C60, C80, C119, C122, C128, C141, C152, C191, C193, C204, C205, C209, C223, C228, C229, C320, C335, C340, C341, C344, C353: the steps that marked `x` are gone or mark `s` |
| 3012 | question 7: the later evidence-only review is gone |
| 3224, 3232, 3234, 3252, 3259, 3263, 3266, 3268, 3269, 3372 | questions 35, 36 and 55: withdrawn, numbers not reused |

Kept, word for word:

- the name of the decision `u` records (R5). It rejects nothing, and stays for no-create rows and settlement evidence: 43, 1453.
- question 34: an alternative "was rejected for v1": 3216.

#### AGENTS.md (`AGENTS.md`): 15 hits, 1 changed or gone, 14 kept

| Base line | What became of it |
|---|---|
| 499 | *Undo refuses*: the row is undone (`applied`), marked `s` (`pending`, `approved`; without `s`, its `m` is cleared) or rejected with `resolve --reject` (`unverified`) |

Kept, word for word:

- the row status `rejected`: it releases its claim and keeps the statement open: 299, 327.
- the parser refusing an edit to the source account; the formula `-x + x = 0`: 365, 368.
- the answers of the language model: 549, 552.
- findings of a review "fixed or rejected": 775.
- statements and files rejected at admission: 128, 152, 166, 340, 706-708.

#### ch. 3 (`docs/design/architecture/03-context-and-scope.md`): 2 hits, 1 changed or gone, 1 kept

| Base line | What became of it |
|---|---|
| 51 | the user's decisions are "`a`, `?`, `s` per row" |

Kept, word for word:

- admission: 50.

#### ch. 5 (`docs/design/architecture/05-building-block-view.md`): 77 hits, 11 changed or gone, 66 kept

| Base line | What became of it |
|---|---|
| 896 | *Correlator*: a skipped row's claim; what becomes of a `rejected` row, and that this comes with #38 |
| 1497 | `x` dropped: a row on a multi-currency source stays in the review for `m` and `s` |
| 1847 | *Status*: "`x` reject (recorded as a negative example)" is gone |
| 1896 | the renderer covers no rejected row and refuses one |
| 2059, 2097, 2117, 2127 | `x` dropped from what `decide` does |
| 2178, 2179 | G1 is gone; "No mark in a review file rejects a row" |
| 2315 | "a reject that only replaces a match" is gone |

Kept, word for word:

- the row status `rejected`: 1518, 1789, 2724.
- *Disposition*: "`rejected` rows are left as they are" stays; the text after it now says who gives the status (`resolve --reject`) and that #38 brings the search: 1558.
- the evidence-only decision for a row the FX-leg gate holds back: 1500.
- the rule candidate file and its records (the brief: stays): 2299, 2300, 2306, 2310, 2348, 2353-2355, 2357, 2385, 2482, 2483, 2770, 2771, 2828, 3082.
- the contracts' readers refusing input: 94, 95, 100.
- OFX syntax: `<NAME x>`, `<CORRECTACTION x>`: 374, 403.
- an alternative that was rejected; the answers of the language model: 1146, 1460.
- the content of a failed batch (`kind = rejected`): 2760, 3094.
- statements and files rejected at admission: 443-445, 449, 452, 459, 481, 490, 492-493, 501, 503, 507, 510, 526, 545, 547, 552, 557, 572, 600, 616-617, 628, 661, 671, 1833, 2688, 2698, 2861, 3037, 3045, 3095, 3136, 3148-3149.

#### ch. 6 (`docs/design/architecture/06-runtime-view.md`): 33 hits, 2 changed or gone, 31 kept

| Base line | What became of it |
|---|---|
| 267 | `x` dropped: "for m or s" |
| 708 | §6.7: how each kind of row gives up the entry, as in 0005 §10.5 |

Kept, word for word:

- the evidence-only decision for an `out_of_scope` row: 268.
- the row status `rejected` releases its claim: 309.
- the content of a failed batch (`kind = rejected`): 499, 500, 553.
- the placeholder `<x>` of a command line: 602, 647.
- statements and files rejected at admission: 92, 136-137, 139, 142, 146, 150, 152, 165, 171, 173, 186, 193, 203, 210, 215, 219, 225-226, 228, 234, 238, 243, 246.
