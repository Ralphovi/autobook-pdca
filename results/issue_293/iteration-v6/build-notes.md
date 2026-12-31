# Build notes: issue 293, sixth attempt

Docs only: `docs/design/specs/review-file/v1.md` and one line of
`docs/design/architecture/05-building-block-view.md`. I started from
`iteration-v5/patch.diff`, fixed the three points of the sign-off and left the rest as it was.
No test ships, as the brief says; #299 builds and tests the cases. `nox -s gate` passes.

Line numbers: `base` is `bf16af6` (the target), `new` is the file with the patch applied.

## The three points

1. **The comment no longer recommends an `m` that G2 refuses.** It switches to "remove the copy
   first" where any other entry in the *whole loaded ledger* has the same identity, also one
   that no line shows (R4, new:1399-1407). G2 asks for exactly one entry (0005:1573-1577).
   G3's exception still goes by the row's lines, and now says so (new:1073-1075). C233 has the
   copy you asked for, the sixth (new:2785): one offered line, the "remove the copy" form, `m`
   exits 5, `a` accepted.
2. **The comment no longer says "books the line again" where `a` aborts.** On a possible FX leg
   it says that `a` needs another account first (R4, new:1385-1394). C231 has your setup, with
   `Aktiva:Bank:Tagesgeld` proposed (new:2783): offer `full`, `a` exits 5, and with another
   account typed over the row is only queued.
3. **The double booking that is left is stated, not closed.** G3's *An older review* now speaks
   of an `a` with the account unchanged, and names the typed-over route (new:1121-1137).
   Question 57 describes it as a known gap for a follow-up (new:3302-3312). C129 and R1's and
   R3's rules for a typed-over account are unchanged.

Question 58 (new:3321-3337) and R12's example wordings (new:2000) follow points 1 and 2.

## For you to decide at sign-off

- **The known gap is the usual route today, not a corner case.** `propose` stores no account for
  a row it matches (`src/autobook/pipeline/disposition.py:399-407`), so every such row shows
  `(none)`. Where the match is an offered one, the user must type an account before `a` works,
  and G3 does not reach an `a` with a typed account. Until `propose` keeps the proposed account,
  G3's exception and its third condition decide almost nothing, and the comment is the only
  warning before a double booking. Question 58 gives the facts (new:3332-3335). I suggest opening
  the follow-up soon, for example as "review file: G3 does not stop an `a` with a typed-over
  account from an older review".
- **I applied point 2 to its other cause as well, which you did not ask for.** On a row that
  shows `(none)`, `a` aborts too (R11). There the comment says that `a` needs an account first
  *and then books the line again* (new:1395-1397; C231). The second half matters: with an account
  typed in, that `a` is a create at once, while on a possible FX leg it is not.

## Choices, and what I ruled out

- **R2's condition stays beside the new one.** The identity alone is not enough: a copy without
  the `autobook-id` has another identity but shares the line, and `m` aborts there (R2). C233's
  seventh copy shows it.
- **The sixth copy is G as it was before the edit**, not as edited. §7 would not only offer that
  copy, so the case also fails a build that applies G3's conditions to the whole ledger.
- **The gap has no case.** A case would make the gap required behaviour, and the follow-up would
  have to change it. C129 already fixes what a typed-over account does.
- **C231's possible FX leg needs the gate's result of the moment the review is written.** If the
  review records the result `propose` stored, `decide` leaves the row out instead of refusing the
  file. The case therefore says that the review shows the current result.

## Which wrong rule each case catches

The first six rows are new. I ran each of those wrong rules in a sketch (throwaway, not shipped)
over C230, C231 and C233 without its fifth copy; each differs from the expected outcome only in
the cases named. The other rows are from the previous attempt.

| Wrong rule | Caught by |
|---|---|
| Look for a copy only on the row's lines (the previous attempt) | C233, sixth copy |
| Look for a copy by identity only, without R2 | C233, seventh copy |
| Apply G3's conditions to the whole ledger | C233, sixth copy |
| Comment always says "books the line again" | C231, Tagesgeld and no account |
| Comment on a `(none)` row says only that an account is missing | C231, no account |
| Take the gate's result as `propose` left it | C231, Tagesgeld |
| No third condition | C238; C236 without the version gate; C233, fifth copy |
| "Unchanged" ignored, or judged by identity alone | C234 |
| Refuse if the row was decided after the review | C234 |
| Check only after a confirm in between | C238, no confirm in between |
| Check again only the `open` directives / only the configuration | C236 / C238 |
| Check the gate only, not "moves two currencies" | C230 |
| Apply the condition to other entries of the row | C237 |
| Comment above every row with an offered line | C232, C235 with J, C233 third copy |
| Comment only under `fx_confirmation`, or only while `pending` | C239, C230 from `approved` |
| `decide` reads the comment | C230 with the comment lines deleted |

## Changed passages

**Bold** marks what this attempt changed; the rest is the previous attempt's text.

| base | new | What |
|---|---|---|
| 387-401 | 387-406 | R1: §7's create is the `a` alone; which create takes a `u` |
| 443 | 448-449 | R2: case list |
| 601-605 | 607-623 | R3 *The match §7 offers*: the four things `fx_offered` decides |
| 826-834 | 844-852 | Decide table: case lists; **C231 in the Edited `yes` cell, C233 in the `match` cell** |
| 1029-1037 | 1047-1140 | G3: the exception (**1073-1075, 1103**), an older review (**1124-1137**) |
| 1057-1060 | 1160-1163 | G4: a lost match shown as an offer |
| 1238-1260 | 1341-1410 | R4: why the row is written `?`; *An offered match* (**1385-1410**) |
| 1821-1847 | 1971-2000 | R12: place 7, example wording (**2000**) |
| 1984-1986 | 2137-2140 | *Conformance*: case ranges |
| after 2627 | 2782-2791 | C230 to C239 (**C231, C233**) |
| 2654 | 2818 | C326: the comment's place in the order |
| 2752-2756 | 2916-2922 | Question 12 |
| 2991-2994 | 3157-3160 | Question 41 |
| after 3112 | 3279-3338 | Question 57 (**3287, 3302-3312**), question 58 (**3327-3335**) |
| 3140-3162 | removed | The *Left open* bullet this settles |

In the architecture chapter, base:1830 adds question 58 to the list of code gaps.

## Hand-over to #299 (lines on `bf16af6`)

New or changed by this attempt:

- **The comment needs the whole loaded ledger**, not only the row's candidates: does any other
  entry have the recorded identity? It also needs the line's number of entries (R2).
- **The comment needs a fresh run of the FX-leg gate on the row's proposed postings.** Today
  `review-file` shows the result staging holds (`review_file.py:781-786`), and `review_pending`
  (`:850`, called at `cli.py:600`) reads staging only. The review must record the fresh result
  too: `decide` compares it (`review_parser.py:892-919`) and otherwise leaves the row out.
- **The comment has three forms for `a`** (books again; needs another account; needs an account,
  then books again) **and two for the entry** (`m` on the line; remove the copy).
- **`propose` stores no account on a matched row** (`disposition.py:399-407`; `staging.py:412`).
  To run C230 to C239 from `propose` on, it has to keep the account that its rule or classifier
  proposes; otherwise the tests must stage the row themselves. C231's last variant is what
  `propose` gives today.
- **G2's check in the ledger is not built** (`decide.py:36-38`, `:523`). In a throwaway run, `m`
  beside an unseen copy was still decoded as a chosen match. C233 needs it to exit 5.

Unchanged from the previous attempt:

- **G3**, `decide.py:303-305`, refuses every such `a`. It needs the exception with its three
  conditions; the first two come from the review record and the row.
- **The third condition needs the entries of the loaded ledger.** `load_facts`
  (`decide.py:134-169`) gives `decide` the accounts (`:167`) only. For each unchanged entry: does
  it move more than one currency (`correlator.py:188`), or does `fx_gate.held_legs`
  (`fx_gate.py:113`) hold one of its own postings?
- **Use one function for `fx_offered` and for the third condition**, or an `a` exits 5 although
  nothing changed. `propose` judges it in a third place (`disposition.py:311-319`).
- The comment belongs in `_comments` (`review_file.py:506`), after the held match and before the
  no-create comment. **The interim `_IN_LEDGER` (`:95-97`, written at `:528`) must go from such a
  row**: beside a proposed account it is wrong, since there `a` alone books the line again.
- `decide.py:711-718` refuses every file with a decision on a candidate line. Until that goes, no
  file reaches the exception.
- C236 exits 5 until #46 builds the version gate, then 3. C238 keeps testing G3 after that.

Noticed, not changed: R12 and question 41 say that the command writes only the comments of the
method and the queue reason. It also writes `FX gate:` by now (`review_file.py:784-787`, `:819`).

## Checks run

- `engine/nox.sh gate` with `$PDCA_WORKTREE` set: exit 0, all eight sessions. 4179 tests passed;
  15 were deselected (`live_paperless`, not part of the gate). A first run failed in `types`,
  `test-3.14` and `licences-3.14`, because the sandbox blocked the download of `hatchling`, the
  project's build backend. The second run had PyPI allowed.
- I changed two sentences (new:3311-3312 and 3332-3335) while the tests of that run were going,
  so I ran `typos` and `docs` again on the final text: passed (232 relative links, 0 broken).
  `patch.diff` gives exactly that tree.
- C127, C129, C168 and C225 are byte-identical to the base. C326 is the only existing case that
  changed. No case ID is used twice; the questions run from 1 to 58 without a gap.
- Every link reference is defined and used, and the anchors of all 30 relative links in the two
  files exist (the gate does not check anchors). `gitleaks` and `git diff --check`: clean.
- Throwaway, not shipped: C231's two new variants, C238's typed-over `a` and C233's `m` on a
  shared line, through the real gate, renderer, parser and decide table. All came out as written,
  the gap included: C238's older review with `Ausgaben:Haushalt` typed over is an approved create.
- Throwaway, not shipped: a sketch of R4's rule and of the refusals (R2, G2, G3, R11, §7), with
  the real gate, over 60,000 random small ledgers. In the 13,807 with the comment it never
  named a refused `m` and never said "books again" over an aborting `a`. The previous attempt's
  rule named a refused `m` 2,667 times.

## Refuting my own test

- **(a) Red without the fix?** No test ships, so nothing goes red. By reading: the base has no
  C230 and lists the question as open (base:3140). The previous attempt's rule fails C233's sixth
  copy and C231's two new variants in the sketch. The sketch runs my reading of the rules.
- **(b) Production path?** No for G3's exception, the comment and G2's ledger check: none is
  built. Yes for the gate, the renderer, the parser and the decide table, which ran as they are.
- **(c) Is the fault in the fixture?** No fixture ships. The cases contain it: C233's sixth copy
  is one no line shows, and in C231 the row's own account is the one the gate holds back.

The sign-off says that a docs-only result without a test is no reason to rebuild, and that
C4-verify is expected to exit 77. To validate by hand: read *An offered match* (new:1373-1410)
against C231 and C233, then G3's *An older review* (new:1110-1140) against question 57.

## Limits

- The patch applies to `bf16af6` only, not to `origin/main` (`57a9443`), because it builds on
  earlier changes of this wave to the same file, #292 among them.
- One read was denied by the permission check late in the work: the brief's last carry-forward
  block, which I wanted to read a second time. I did not try another way. The final check against
  the sign-off and the success criteria used my notes from the first full read.
