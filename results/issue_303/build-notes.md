# Build notes: issue 303, drop `x` for bank lines (attempt 5)

Line numbers are those of the patched files. "Base" is the target before the patch,
`b76581f`. `0005`, `v1.md` (review file) and `recovery` are the three documents the brief
names; `src/…` paths are given in full.

## 1. In short

- The change is the one of attempt 4. The review file takes no `x` on a bank line any more:
  `decide` refuses it (exit 5, one fixed text), `review-file` writes none, and opening an
  older store turns the rows an earlier `x` left `rejected` into `skipped`, once. The
  documents say the same.
- This attempt changes only the three points of your sign-off (section 2): one comment in
  the review file, with a test, and what the documents say of a rejected row that comes back.
- On the final patch the full gate passes (4676 tests), the red-to-green check passes (1685
  tests pass with the fix, 68 of them fail without it), and the threat-model check passes
  (section 5).
- **For you to decide** (section 6): the brief's four decisions, open question 61, and
  whether to split.

## 2. What sent attempt 4 back, and what changed

### 2.1 The comment gave false advice on an `unverified` row

Where the ledger holds an identical copy of a row's matched entry, the review cannot mark the
match, and a comment tells the user how to give it up. On an `unverified` row that way does
nothing: with the copy removed, a new review and its `m` cleared, `decide` accepts the file
and the claim stays.

- **Code** (`src/autobook/pipeline/review_file.py:850-857`): on an `unverified` row the
  comment now says "no mark in a review gives the match up, only `autobook resolve --reject`
  does". On every other row the text is as it was.
- **`v1.md`**: the rule is in R4, *Shared* (`:1231-1240`). It asks for this comment and
  forbids the false advice. The rest follows: R4 `:1283`, R12 `:2043` and `:2072`, a new
  example review U8 (`:2502-2514`), C190 (`:2808`) and C212 (`:2825`).
- **Test** (`tests/test_review_no_reject.py:361-395`, once for each of the five offers): it
  checks the exact text, then tries every mark (`a`, `s`, `m`, `u`), then follows the old
  advice. The row keeps its match each time.

### 2.2 §11.2 gave a match to rows that must not get one

- **0005 §11.2** (`:2876-2884`) now says: where §7 or §18.1 leaves the match to the user, the
  entry is only **offered**, and the row holds no match until the user marks it `m`. It names
  the main cases: a row that is `out_of_scope` or held back by the FX-leg gate, and a line of
  a multi-currency source. *A rejected row* refers to that sentence (`:2919-2926`).
- §18.1 is named beside §7 because it has a case of its own: a candidate that is part of a
  trade (`:3671-3674`).
- **0005 §10.5** (`:2510`): the next `propose` searches for the `rejected` rows too.
- **`v1.md`**: *Conventions*, *Rejected row* (`:107-111`), and a new case C247 (`:2852`) for a
  row that comes back without a match, beside C246 for one that comes back with it.
- **Chapter 5** (`:898`) says that `propose` searches for the row's "entry", no longer its
  "match". The recovery specification, chapter 6 and the threat model never said that the row
  comes back with a match.

### 2.3 Undo is barred as well, also once the row is back

0005 §10.5 protected an entry left to the user by asking whether its row is `rejected`. Once
the row is `pending` again, that no longer protects it, and undoing the old batch could remove
the entry.

- **0005 §10.5** (`:2441-2447`) now asks whether `resolve --reject` left the entry to the
  user, whatever the row's status is since.
- **0005 §11.2** (`:2928-2933`): "Two bars outlast the return": no create of the line, and no
  undo of the entry.
- Both bars need the same record in the store, which #38 adds. Every text that leaves this
  record to #38 now names both: `v1.md` question 61 (`:3425-3432`), `recovery` R8.4
  (`:1437-1440`) and *Staging columns* (`:2053-2057`), and chapter 5 (`:897-901`).
- **Threat model**: the same condition in its three places (`.oss-scanner/threat_model.md`
  `:881-886`, `:1089-1096`, `:1393-1395`).

Compared with attempt 4, seven files differ: `review_file.py`, the new test, 0005, `v1.md`,
`recovery`, chapter 5 and the threat model. The other 17 files of the patch are unchanged.

## 3. The patch, criterion by criterion

| Criterion | Where |
|---|---|
| D1 | the list in section 8: 471 hits on the base, each with what became of it |
| D2, decision 1 and the group rule | 0005 §10.4 `:2391-2398`; gone from §10.3 (base `:1778-1785`) |
| D2, decision 2 | 0005 §11.2 `:2873`, `:2909-2935` |
| D2, decision 3 | 0005 §18.1 `:3855-3867` |
| D2, decision 4 | 0005 §12 `:3146-3148` |
| D2, no contradiction left | §7 `:1287`, `:1302`, `:1332-1334`; §10.5 `:2441-2447`, `:2499`; §11.2 `:2880-2884`; §18.1 `:3860` |
| D3 | `v1.md`: offers `:115-161`; decide table, `rejected` unreachable `:856`, an edit on an `unverified` row `:860`; G1 withdrawn `:926`; `x` is no status `:1725`; withdrawn cases `:2215-2223`; new cases `:2845-2852`; questions 35, 36, 55 `:3140`, `:3142`, `:3240` |
| D4 | `recovery`: R4 item 2 `:505`, R8.4 `:1427-1443`, CS11 `:1607`; also CS2, CS13, CS15 and the table of what they cover, which marked `x` too |
| C1 | `src/autobook/pipeline/review_parser.py:82-95`, `:342-351`; the outcomes of a rejection are gone from `src/autobook/pipeline/decide.py` (base `:465`, `:721`, `:729`) |
| C1b | `review_parser.py:86`; `decide.py:437` |
| C2 | `src/autobook/pipeline/review_file.py:850-857`; `_offer` refuses a `rejected` row `:494` |
| C3 | `src/autobook/staging.py:122`, `:306-317`, `:803`; the exception is written down at `staging.py:30-34` and in chapter 5 `:2846-2863` |
| C4 | `review_parser.py:82-90`; `decide.py:503`. `rule_accept.py` and `rule_candidates.py` are not in the patch |
| C5 | the gate (section 5); 269 relative links, 0 broken |

The threat model follows the code: the store's version and its one row-changing step
(`.oss-scanner/threat_model.md:51`, `:66-74`), the refusal of `x` (`:784`), and what is
trusted (`:973`).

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

**In this attempt**

- *Bring the whole review of an `unverified` row in line with the specification.* R4 wants no
  `m` and no held match there. The code still treats such a row like an `approved` one
  (`review_file.py:520`), and `decide` then refuses the match it kept (`decide.py:771-785`).
  So the review of such a row exits 5 when it is saved as written, where C187 and C190 want
  it accepted. I saw this with a temporary test under all five offers; the base has the same
  two conditions. I left it: you limited this attempt to the comment, and no command can make
  a row `unverified` before #38. Cost: about 15 lines in three functions (`_held_match`,
  `_row_lines`, `_comments`), two parameter rows (`tests/test_review_file.py:713-714`), and
  tests for C187 to C192. It is a follow-up for #38.
- *Test the words of the comment alone.* That test would also pass if the sentence were
  false. So it tries every mark.
- *List in §11.2 every row that gets no match.* I first wrote the list from §7 and it was
  incomplete, because §18.1 has a case too. A full list would be one more copy to keep in
  step with §7, §8.2 (`0005:1552-1556`) and §18.1. The text names both sections and gives the
  main cases as examples.
- *Add the undo bar to §11.2 and leave §10.5 as it was.* The two sections would then disagree
  on a row that is back. It costs one clause in §10.5.
- *Repeat the exception wherever undo's condition is given in short.* Seven places: 0005
  `:3429`, `AGENTS.md:487-490`, chapter 5 `:2946`, chapter 6 `:685-688`, chapter 8 `:91-93`,
  chapter 10 `:37`, chapter 14 `:95`. They left the exception out on the base too. One clause
  each, if you want it there.

**From the earlier attempts, still valid**

- *A rule per case: only a row that wrote an entry is barred from a create.* It books a line
  twice. In CS15 the user changed the narration of the matched entry. The entry is still in
  the ledger, but for Autobook the match is lost, and a create would stand beside it.
  Autobook cannot tell an edited entry from a deleted one (0005 §8.2, *A matched entry that
  changes*).
- *The bar on a create ends when the row comes back.* The same double booking, one step
  later: the user's new entry is matched and then deleted, while the edited first entry is
  still there.
- *Settle question 61 now, with a no-create offer confirmed by `m`.* The documents say in 16
  places which rows take `m`, and each would have to change: 0005 `:145`, `:1552`, `:1566`,
  `:1786`, `:2755`, `:3141`, `:3403`; chapter 5 `:1854`, `:2727`, `:2943`; chapter 6 `:44`,
  `:421`; threat model `:1110`; `v1.md` `:333`, `:3015`, `:3046`. It changes an approval rule
  the brief does not mention.
- *Settle it now with a refusal in `decide`.* It needs a column that says the row was once
  rejected (schema version 8), a rule in R4, and changes to the two comments that say "a
  books the line again" (R4, R12). Nothing can set that column before #38, so it would be
  code no command reaches.
- *Turn `rejected` into `skipped` in every `propose`, without a schema version.* That would
  also undo what `resolve --reject` records later, against decision 2.
- *Remove `evidence_only` from the parser as well.* A review recorded before the upgrade can
  still hold that offer, and `_STATUSES[offer]` (`review_parser.py:945`) would then end in a
  `KeyError`. It stays in three places (`:87`, `:716`, `:807`), takes only `?`, and has a
  test (`tests/test_decide.py:1162`).

## 5. Evidence

All of it from this attempt, on the final patch:

| Check | Result |
|---|---|
| `engine/nox.sh gate` | all 8 sessions pass; 4676 tests passed, 15 deselected (they need a live paperless) |
| `engine/scripts/run-verify.sh` (C4) | pass: 1685 tests pass with the fix; 68 of them fail with the production change taken out |
| `engine/scripts/check-threat-model-touch.sh` (T2) | pass |
| the patch against the base | applies, and gives exactly the 24 tested files |
| the repository's commit hooks | no file they forbid; the `gitleaks` installed here (8.21.2, the hook pins 8.30.1) finds nothing in the 24 files |
| the container check (`C4-testenv-collect`) | not run here, it needs Docker. It passed for attempt 4, and no test module has a new import since |

**(a) Does the test fail without the fix? Yes.** The C4 check takes the production change
out and runs the same tests. 68 fail: 57 of the 79 in the new file and 11 in the files that
were updated. The 57 are C1 for each of 7 offers and 6 statuses (42), one `x` refusing the
whole file, the two messages that named `x`, the two comments (6), the renderer's refusal,
and the five of the upgrade. The other 22 are guards and pass on the base too: what each
offer still takes (7), how a row gives up the entry an undo would remove (14), and a
`rejected` row being in no review (1).

I also took out only this attempt's code change, which gives attempt 4's comment back: the
five cases of the new test fail, on the text of the comment, and the other 74 pass.

**(b) Does it drive the production code? Yes.** The tests call `autobook propose`,
`review-file` and `decide` through `autobook.cli.main`, and `staging.open_store` and
`open_as_is` on real SQLite files. Nothing is mocked. Where no command can write a review
yet, the production renderer writes it from typed rows and the production store records it.

**(c) Does the fixture hold the failing element? Yes.** Files with `x` for every offer and
status; a version 6 store with `rejected` rows without a match, with a `search` match and
with a `chosen` one, next to rows of every other status; a ledger that holds a rejected
row's own entry and an unrelated one of the same amount, with a check that both really are
its candidates; a ledger with an identical copy that hides an `m`, now also under an
`unverified` row.

**Set by hand, because no command writes it yet:** the statuses `applied` and `unverified`,
the status `rejected` as `resolve --reject` will leave it, chosen matches, and the offer
`evidence_only` of an older review.

**What no test shows.** `resolve --reject` and `undo` are not built (#38, #39). That a
rejected line is never created again, how the row comes back, with or without a match, that
undo leaves its entry alone, and which rows are rejected together are rules in the documents
only. The cases C246, C247, C48 and CS11 are there for whoever builds it.

**To see the change by hand:** mark `x` on a pending row of a file `autobook review-file`
wrote and run `autobook decide` on it. Before: exit 0, and the row is `rejected`. Now: exit
5, the line number and the text above, and nothing is recorded.

No external tool or service was missing for the build.

## 6. For your sign-off

1. **The brief's four decisions**, built as proposed:
   1. An `unverified` row's claim is given up only with `autobook resolve --reject`. No row
      can be `unverified` before #38, but #38 must then bring that command with it.
   2. Rows that are `rejected` today become `skipped`, once. After that, only
      `resolve --reject` gives the status; such a row is in no review and never created again.
   3. Nothing replaces the evidence-only review. An unrelated entry of the same amount can
      keep a closing balance deferred until you change the ledger.
   4. An account typed over is enough as a negative example.
2. **Question 61, still open:** once a rejected row is back in the review, what stops an `a`
   from creating the line? It matters most where the entry is only offered and the row takes
   `a` (C247): there an `a` creates, without any match having been lost first. I recommend
   the no-create offer: it refuses every `a` already, so no mark can book the line twice. The
   documents then have to allow `m` on such a row, in the 16 places listed in section 4. The
   answer can wait until #38 starts.
3. **A consequence of decision 2 to know about.** Two lines of the same amount that are
   rejected together (recovery CS9, CS11) are each other's second candidate. Both stay
   `rejected` until you change the ledger, for example by moving one entry's date out of the
   other line's five-day window. Once one row is back and claims its entry, the other finds
   only its own.
4. **One change or two?** The brief recommends the documents first, then the code. The patch
   holds both. If you split it, the threat model and chapter 5 go with the code, since they
   describe the code as built.
5. **Order of merging.** The base is `main` (`57a9443`) and 14 changes that are not on it
   yet: #128, #230, #231, #279, #292, #293, #294, #299 and #317 to #322. This change needs
   #279 and #322, and #292, #293, #294 and #299 edit the same files. They have to be on
   `main` first.
6. **The undo text** goes beyond the brief, which leaves undo out: how a user frees a blocked
   undo (0005 §10.5 `:2493-2511`, `AGENTS.md:498-502`, chapter 6 `:708-713`), over which
   attempts 1 and 2 were sent back, and now undo's condition (0005 §10.5 `:2441-2447`), for
   your point 3.
7. The patch changes a contract and the approval rules, so it needs your approval in any
   case (INTEGRATION §4). The other deferred findings are untouched.

## 7. Follow-ups

- **#38** has to bring, with `resolve --reject`: the search of `propose` for a `rejected` row,
  its return to the review, the record of the rejection that both bars need, and question 61.
  The docstring in `src/autobook/pipeline/correlator.py:160` already speaks of a `rejected`
  row and is right again then.
- **#38:** the review of an `unverified` row, which exits 5 when it is saved as written
  (section 4, first point).
- **#38 and #39:** a recovery case for the undo bar on a row that is back: `c1`, created in
  batch B and rejected, is `pending` again; `undo B` must leave its entry. The cases that
  exist, T12a-kept (`recovery:1698`) and RS18 (`:1794`), leave `c1` `rejected`.
- **#39:** 0005 §10.5 tells the user to remove the identical copy and "not the entry
  Autobook wrote". That does not fit where Autobook wrote both entries. There the later batch
  is undone first.
- Proposal 0003 still shows `x` for bank lines (`:171`, `:218`, `:234`), and so does
  proposal 0001 (`:773`). Both are withdrawn when 0005 is accepted.

## 8. D1: every hit of the search, and what became of it

The search on the base: `` `x` ``, "reject", "evidence-only" (also `evidence_only`), and a
bare `x`, with a capital or a small first letter, line by line in the six files of D1. The list
is attempt 4's, checked again by script against the present files: each of the 471 hits has
exactly one entry, every line called "kept" still stands word for word, and every line called
"changed" does not. One line went from "kept" to "changed" in this attempt, 0005 `:2440`. The
numbers are lines of the **base**.

#### 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`): 167 hits, 34 changed or gone, 133 kept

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
| 2440 | §10.5: undo's condition no longer asks whether the row is `rejected`, but whether `resolve --reject` left the entry to the user, also once the row is `pending` again |
| 2489 | §10.5: "undoes or rejects them first" is a list of how each kind of row gives up the entry; only an `unverified` one is rejected, with `resolve --reject` |
| 2854 | §11.2: "the user rejected it" is gone; a line the user will not book is marked `s`; a `rejected` row has a paragraph of its own. The one candidate found for an `out_of_scope` or a `rejected` line is only offered where §7 or §18.1 leaves the match to the user |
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
- the row status `rejected`, or `resolve` rejecting a row; both stay, for `resolve --reject`: 1496, 1805, 2382, 2412, 2447, 2738, 2851.
- the content of a failed batch, kept as a pre-image (`kind = rejected`): 291, 1978, 2222, 2224, 2225, 2337, 2811, 4070.
- the answers of the language model that are not accepted: 1112.
- another meaning: a formula in `x`, Beancount's parser, alternatives that were rejected: 1022, 1699, 3998, 4014.
- a statement or file rejected at admission, or input that is refused (the brief: stays): 37, 141, 163, 166, 233, 292, 319, 322, 342, 350, 358, 369, 375, 377, 392, 417, 421, 436, 445, 447, 464, 481, 483, 486, 492, 497, 501-503, 505, 536-537, 545, 567, 578, 595, 608, 612, 627, 632, 646, 649, 651, 653-654, 656-657, 671, 674, 679-681, 694-695, 698, 700, 704, 708, 712, 714-715, 731, 762, 764, 773, 781, 783, 795, 797, 800, 806, 812, 814, 820, 847, 859, 870, 874, 878, 881, 887, 2667, 2671, 2674, 2695, 2824, 2827-2828, 2964, 3269, 3274, 3409, 3428, 3859-3860, 3875, 4008, 4054, 4056, 4059, 4088, 4177, 4195, 4198, 4264, 4266-4267, 4276, 4305, 4311.

#### v1.md (`docs/design/specs/review-file/v1.md`): 177 hits, 174 changed or gone, 3 kept

| Base line | What became of it |
|---|---|
| 44, 62, 97, 138, 354, 415, 467, 800, 1036, 1470-1472, 1475, 1476, 1523, 1602, 1624, 1626, 1629, 1630, 1634, 1637, 1790, 1974, 2043, 3008, 3020, 3021, 3539, 3543 | `x` dropped from a list of marks (R1, R3, R4 to R6, R10, R11, questions 7, 11 and 60) |
| 102, 103, 105 | *Conventions*: "Evidence-only row" is replaced by "Rejected row": in no review, and how it comes back |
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
| 896 | *Correlator*: a skipped row's claim; a `rejected` row is searched for again and barred from a create and from an undo of its entry, and what of that comes with #38 |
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
