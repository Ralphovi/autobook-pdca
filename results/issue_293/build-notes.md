# Build notes: issue 293, eighth attempt

All three points of the sign-off are done, and `nox -s gate` passes on the text in `patch.diff`.
Docs only: `docs/design/specs/review-file/v1.md` and one line of
`docs/design/architecture/05-building-block-view.md`. I started from `iteration-v7/patch.diff`.
G3's exception, its three conditions and the outcomes that C230 to C239 already had are
unchanged. There is no new case ID, and no test ships, as the brief says.

Line numbers: `base` is `bf16af6` (the target), `new` is the file with the patch applied. They
refer to `v1.md` unless another file is named.

## The three points

1. **G3's refusal is limited to the rows it reaches, and the third gap is named.**
   - "G3 refuses the `a`", also "where the user has confirmed nothing in between", now holds only
     for a row that is still `pending` or `approved` and still has its `search` match
     (new:1124-1128, 3327-3332).
   - The third gap, an `a` after `s` or `x`, stands in both places (new:1142-1144, 3373-3377).
     Both say that the list is not complete (new:1136-1137, 3355). The gap has no case.
   - "Replaces what the user confirmed" is now "whatever the user decided in between"
     (new:1135-1136, 3349).
2. **What the comment says about an edit follows R3** (new:1419-1440).
   - An edit that changes no search books the line again. One that changes a search at most
     queues the row.
   - At `(none)`, or where no account to change is the user's own, the comment says both. Where
     one of them is the user's own, it says only that `a` at most queues the row.
   - On a proposed split it names the posting line of each part to change, never `(split)`.
   - The general rule covers this too: the comment must not say that `a` books the line again
     where `decide` would at most queue the row (new:1395-1399).
3. **R12's example wordings, C231 and the hand-over follow** (new:2040, 2823, and below). C231 has
   two additions: `Aktiva:Bank:Sparbuch` typed over `(none)`, and a proposed split.

## For you to decide at sign-off

1. **A fourth route past G3, which the spec does not name.** After `?` has withdrawn a create or
   an `m`, the row is `pending` without a match. G3 then has nothing to protect, and the older
   review's `a` is an approved create again. I ran both variants through the real parser and
   decide table. The general sentence in question 57 covers the route (new:3345-3350), but I did
   not add it to the list, because your sign-off named three gaps. It belongs in the follow-up.
2. **The separate fault from my last notes is still open.** `decide` approves a recognised trade
   line that has no clearing account, although it "cannot be created at all (only matched or
   rejected)" (0005:1198-1199). The spec only documents it, in question 58 (new:3414-3418). It
   needs its own issue or a place in #127.
3. **Text I changed beyond the three points:**
   - *"At most queues", not "only queues"* (new:1429-1433). My first wording was wrong, and a
     probe showed it: `decide` refuses some of the user's own accounts instead of queueing the row.
     In C231 that is H's own account. On a line of a multi-currency source account it is every
     own account but a clearing account (0005:1201-1202, 1212-1214, 1269-1270).
   - *A source account that cannot book the line* (new:1416-1418). There `a` at most queues the
     row too (C346), so the comment says that the row cannot be created as shown.
   - *Question 58*: the comment has to know which accounts are the user's own (new:3401-3403), and
     "before or with #299" is now "before #299" (new:3411-3412), as you decided.

## Hand-over

### For the follow-up, before #299

Every route starts from C238's first review, where H's line is only offered. The `open` directive
is changed back, H stays as it is, and that review is saved with `a`. Each `a` is an approved
create, and `apply` can book the line beside H.

| | What happened before | Why G3 does not refuse |
|---|---|---|
| Gap 1 | anything; the `a` types over the account, and no search changes | G3 never reaches a typed-over account (C129) |
| Gap 2 | `m` on H's line | the match is `chosen`; G3 reaches only `search` (`decide.py:304`) |
| Gap 3 | `s` or `x` on the row | the row is `skipped` or `rejected`; G3 reaches only `pending` and `approved` (`decide.py:304`; C128) |
| Fourth route | `?` after a create or an `m` | the row holds no match |

- **Gap 1 is the usual route today.** `propose` stores no account on a row it matches
  (`disposition.py:399-407`), so the user has to type one before any `a` can create.
- **Nothing can be booked twice yet.** `decide` refuses every file with a decision on a candidate
  line (`decide.py:711-718`), and there is no `apply` command.
- **An idea, not tested:** judge the `a` by the review it comes from, not by the row's match.
  Where that review shows an entry as offered, the entry has not changed, and §7 no longer only
  offers it, refuse every create from that review, with a typed account too. No later state of the
  row gets around that. C234 stays accepted, because its entry has changed. The rule would also
  reach rows that never held the match, so it needs its own cases.

### For #299: the comment

| Row | What the comment says about `a` |
|---|---|
| `a` can create with the account shown | it books the line again |
| `(none)`, or no account to change is the user's own | it needs an account first (or another one, on the line the comment names); with an asset or liability account it then at most queues the row, with any other it books the line again |
| an account to change is the user's own | it needs another account first, on the line the comment names, and then at most queues the row |
| a trade line that `a` cannot create, or a source account that cannot book the line | the row cannot be created as shown |

For the entry there are two forms (`m` on its line; remove the copy first), and the sentence about
a `u` comes before both parts.

- **Test the comment by its rule, not by its wording:** make each edit it names, run `decide`, and
  check that `decide` does what the comment says.
- **To choose the form, the comment needs:**
  - which accounts are the user's own: the chart's asset and liability accounts
    (`review_parser.py:428`). `review-file` reads no chart today;
  - for every part of a split, whether `a` can book to its account, and its posting number;
  - whether the source account can book the line (`review_parser.py:843-868`);
  - whether the row is a trade line, for which staging has no field;
  - the row's `u` marks, which `_row_lines` sets only later (`review_file.py:604`);
  - the whole loaded ledger, for a copy of the entry, and the line's number of entries (R2);
  - a fresh run of the FX-leg gate on the proposed postings. The review must record that result
    too: `decide` compares it (`review_parser.py:892-922`) and otherwise leaves the row out. Today
    `review-file` shows what staging holds (`review_file.py:781-787`).
- **Compare searches, not account names,** as `review_parser.py:949-956` does. Exchanging the
  accounts of two equal parts changes no search, so such an `a` can book the line again. The
  comment speaks only of the lines it names.
- The comment belongs in `_comments` (`review_file.py:506`), after the held match and before the
  no-create comment. **The interim `_IN_LEDGER` (`:95-97`, written at `:528`) must go from such a
  row**: beside a proposed account it is wrong, since there `a` alone books the line again.

### For #299: `decide`

- **G3** (`decide.py:303-305`) refuses every such `a`. It needs the exception with its three
  conditions; the first two come from the review record and the row.
- **The third condition needs the entries of the loaded ledger.** `load_facts` gives `decide` only
  the accounts (`decide.py:167`). For each unchanged entry: does it move more than one currency
  (`correlator.py:188`), or does `fx_gate.held_legs` (`fx_gate.py:113`) hold one of its postings?
- **Use one function for `fx_offered` and for the third condition**, or an `a` exits 5 although
  nothing changed. `propose` judges the same thing in a third place (`disposition.py:311-319`).
- **C230 to C239 cannot run from `propose` on**, because it stores no account on a matched row.
  Either `propose` keeps the proposed account, or the tests stage the rows themselves.
- G2's check in the ledger is not built (`decide.py:36-39`, `:523`), so an `m` beside a copy that
  no line shows is still taken as a chosen match. C233 needs exit 5.
- R10 and R11 are not enforced on a trade line at `(none)` (second decision above).
- C236 exits 5 until #46 builds the version gate, then 3. C238 keeps testing G3 after that.

## Choices, and what I ruled out

- **One phrase for every own account.** The alternative was a form of its own for lines of a
  multi-currency source account. It costs one more MUST in R4, one more wording in R12 and one
  more variant of C231, which is already the longest case (4,600 characters; the longest in the
  base is C228 with 3,936). "At most queues" is true there too, and one sentence says why.
- **The split in C231 comes from a rule that only proposes.** Only rules propose splits, and a rule
  that decides the row would put it out of scope, where `a` is not offered.
- **`Aktiva:Bank:Sparbuch` is the own account typed over `(none)`** because the gate passes it. H's
  own account, `Aktiva:Bank:Tagesgeld`, would exit 5 there.

## Which wrong rule the new variants catch

The table in `iteration-v7/build-notes.md` still holds. New:

| Wrong rule | Caught by |
|---|---|
| At `(none)`, the comment says only "then books the line again" | C231, `Aktiva:Bank:Sparbuch` typed over |
| An own account typed over `(none)` is recorded as a create | C231, `Aktiva:Bank:Sparbuch` typed over |
| On a split, the comment asks for an account over `(split)` | C231, split |
| On a split, the comment says that `a` then books the line again | C231, split |

## Changed passages

**Bold** marks what this attempt changed; the rest is the previous attempt's text.

| base | new | What |
|---|---|---|
| 387-401 | 387-406 | R1: §7's create is the `a` alone; which create takes a `u` |
| 443 | 448-449 | R2: case list |
| 601-605 | 607-623 | R3 *The match §7 offers*: the four things `fx_offered` decides |
| 826-853 | 844-871 | Decide table: case lists |
| 1029-1037 | 1047-1147 | G3: the exception, an older review (**1111-1113, 1124-1144**) |
| 1057-1060 | 1167-1170 | G4: a lost match shown as an offer |
| 1238-1260 | 1348-1450 | R4: why the row is written `?`; *An offered match* (**1396-1440**) |
| 1756 | 1946 | R11: a trade line's account is fixed at `(none)` too |
| 1821-1847 | 2011-2040 | R12: place 7, example wordings (**2040**) |
| 1984-1986 | 2177-2180 | *Conformance*: case ranges |
| after 2627 | 2822-2831 | C230 to C239 (**C231, 2823**) |
| 2654 | 2858 | C326: the comment's place in the order |
| 2752-2756 | 2956-2962 | Question 12 |
| 2991-2994 | 3197-3201 | Question 41 |
| after 3112 | 3320-3419 | Question 57 (**3327-3335, 3345-3355, 3373-3378**), question 58 (**3401-3405, 3411-3412**) |
| 3140-3162 | removed | The *Left open* bullet this settles |
| after 3190 | 3475 | The link to #127 |

In the architecture chapter, base:1830 adds question 58 to the list of code gaps.

## Checks run

- **Gate:** `engine/nox.sh gate` with `$PDCA_WORKTREE` set: exit 0, all eight sessions. 4,179
  tests passed; 15 were deselected (`live_paperless`, not part of the gate). The two files were
  not changed after the run started, and `patch.diff` was taken from that tree.
- **Patch:** it applies to `bf16af6`, and the result is byte-identical to the tree the gate ran
  on. `git diff --check` is clean. The target's commit hook is a secret scan: `gitleaks` finds
  nothing in the two files. I did not run the hook itself, since nothing is committed.
- **Cases:** C107, C127 to C129, C150, C168, C225, C325, C344 and C346 are byte-identical to the
  base. Of the 220 existing cases only C326 changed. No ID is used twice; the questions run from 1
  to 58.
- **Links:** every link reference is defined and used, and all 29 relative targets and anchors in
  the two files exist (the gate does not check anchors).

A throwaway probe, not shipped, run with `engine/nox.sh test-3.14`:

- **The comment rule on 1,720 rows.** The rows show no account, one of 14 accounts, or a split of
  two parts over eight of them. They cover three sets of source currencies, an open and a closed
  source account, `pending` and `approved`; four are trade lines. On each I typed every one of
  those accounts over the one shown, on a split every pair, and compared what `decide` did with
  what the rule has the comment say. No row differed.
- **The previous attempt's rule on 306 such rows** was wrong in three ways. It did not say where to
  type on a split, and `decide` refuses an edit of the row line (158 rows). It said "books the line
  again" where the source account cannot book the line and `a` only queues it (50). And it left out
  that one of the user's own accounts at most queues the row (18).
- **C231's new variants, the three gaps, and G3's refusal on a `pending` and on an `approved` row**
  came out as the spec says, and the fourth route as described above.

## Refuting my own test

- **(a) Red without the fix?** No test ships, so nothing in the gate can go red. The nearest
  evidence is the probe: the previous rule says things there that `decide` does not do, and the
  new one does not.
- **(b) Production path?** Only in part. The renderer, the parser, the FX-leg gate and the decide
  table are the real ones. The comment and G3's exception are not built, so the probe uses my
  reading of the rule, and it goes on where G3 refuses an `a` that the exception allows.
- **(c) Is the fault in the fixture?** Yes in the probe: own accounts, splits, accounts the gate
  holds, closed accounts, a changed directive. Copies of an entry that no line shows are not in
  it, because G2's check in the ledger is not built.

No honest test can ship here: the code that the cases describe is #299's. To validate by hand, read
*An offered match* (new:1380-1450) against C231 and C239, and *An older review* (new:1110-1144)
against question 57 (new:3322-3386).

## Limits

- The patch applies to `bf16af6` only, not to `origin/main` (`57a9443`), because it builds on
  earlier changes of this wave to the same file, #292 among them.
- My scratch files are in `build/probe293/` in the worktree, which git ignores. The probe opened no
  store: it works in memory only.
- Near the end, a command to read `brief.md` again was refused by the permission check. I did not
  try it another way, and worked from the sign-off text as I had read it at the start.
