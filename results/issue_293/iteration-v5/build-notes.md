# Build notes: issue 293, fifth attempt

Docs only: `docs/design/specs/review-file/v1.md` and one line of
`docs/design/architecture/05-building-block-view.md`. I started from
`iteration-v4/patch.diff` and changed the three points of the sign-off, plus one account in
C230 (below). No test ships, as the brief says; #299 builds and tests the cases.
`nox -s gate` passes.

Line numbers: `base` is `bf16af6` (the target), `new` is the file with the patch applied.

## The three points

1. **The warning in the file.** `review-file` must now write a comment above a `pending` or
   `approved` row whose recorded `search` match is shown only as a §7 offer. The spec calls it
   **the comment of an offered match**. It says that `a` books the line again and that `m` on
   the entry's line, named by its ID, confirms the entry (R4, new:1364-1383). Its place in
   R12's order is 7, after the held match and before the no-create comment (new:1944). G3's
   sentence now relies on it (new:1088-1092). Expected in C230, C231, C233, C237, C238, C239
   and C326; expected absent in C232, C235, the third copy of C233 and C230's `applied` row.
2. **C238's double booking is refused.** G3's exception has a third condition (new:1062-1084):
   every entry with the recorded identity that is unchanged since the review must still be one
   §7 only offers when `decide` runs. C238's older review exits 5, nothing is recorded, and the
   confirm stays. C234 is still accepted. C236 exits 5 by G3 alone, and 3 once the version gate
   (#46) exists. Nothing is read from the review file for any of the three conditions.
3. **R1's `u`.** `a` goes with a `u` only in the create over an automatic trade match that
   `held_match` names with `search`; on every other row it aborts (new:401-406). C239 now
   has that one rule (R5).

## For you to decide at sign-off

- **One double booking is left, and question 57 says that v1 accepts it** (new:3267-3273). Your
  check looks at the moment `decide` runs. If the user records the `a` while §7 still only
  offers the entry, and undoes the change *before `apply`*, the create stays approved and
  `apply` can book it beside the entry. `apply` checks a create against the candidates shown
  (0005:1883-1888) and runs the gate on the row's own postings, not on the entry's. I kept it
  because the comment told the user that `a` books the line again, and because `apply` later
  reports a hand-written entry that no line accounts for (0005:2139-2156). Refusing it would
  need the same check in `apply`, so a change to 0005 §10.3, which the brief rules out.
- **The comment has a second form that you did not ask for.** Where a copy of the entry shares
  its line or its identity, `m` is refused (R2, G2). The comment then says to remove the copy
  and take a new review, instead of naming an `m` that would exit 5 (new:1378-1381; C233).

## Choices the brief leaves open

- The comment stands only over a *recorded* `search` match. A row that `propose` itself queued
  for a §7 offer holds no match, so its `a` gives none up, and it has a queue reason already.
- The third condition asks for *every* unchanged entry with that identity, not just one. A
  fifth copy in C233 shows it: one entry is still offered, the other no longer is: exit 5.
- G3 refuses also where nothing was confirmed in between (C238). The create would be booked
  beside the entry just the same, and a new review offers `a` as the confirm.

- **One change beyond the three points:** in C230 the GBP posting now goes to
  `Ausgaben:Gebuehren`, no longer to `Aktiva:Bargeld`. The gate reads the `open` directive of
  that asset account and can hold the entry back too. C230 then did not show that "moves two
  currencies" is enough by itself, which the third condition needs a case for.

## Which wrong rule each case catches

| Wrong rule | Caught by |
|---|---|
| No third condition (the previous attempt) | C238; C236 without the version gate; C233, fifth copy |
| "Unchanged" ignored, or judged by identity alone | C234 |
| Refuse if the row was decided after the review (the check you ruled out) | C234 |
| Check only after a confirm in between | C238, no confirm in between |
| Check again only the `open` directives / only the configuration | C236 / C238 |
| Refuse every offer that comes from an `open` directive | C238 while the directive is as changed |
| Check the gate only, not "moves two currencies" | C230 (the gate passes G's postings) |
| Apply the condition to other entries of the row | C237 |
| Comment above every row with an offered line | C232, C235 with J, C233 third copy |
| Comment only under `fx_confirmation`, or only while `pending` | C239, C230 from `approved` |
| Comment names the wrong line, or says `m` despite a copy | C237, C233 |
| `decide` reads the comment | C230 with the comment lines deleted |

## Changed passages

| base | new | What | Follows |
|---|---|---|---|
| 387-401 | 387-406 | R1: §7's create is the `a` alone; which create takes a `u` | 0005:1309-1312; point 3 |
| 443 | 448 | R2: case list | |
| 601-605 | 607-623 | R3 *The match §7 offers*: the four things `fx_offered` decides | 0005:1298-1318 |
| 826-834 | 844-852 | Decide table: case lists; C236 now in the `create` cell | |
| 1029-1037 | 1047-1131 | G3: the exception, its three conditions, an older review | 0005:1309-1312, 1883-1888; point 2 |
| 1057-1060 | 1151-1154 | G4: a lost match shown as an offer | |
| 1238-1260 | 1332-1383 | R4: why the row is written `?`; *An offered match* | 0005:1309-1312; point 1 |
| 1821-1847 | 1944-1973 | R12: place 7, example wording | point 1 |
| 1984-1986 | 2110-2113 | *Conformance*: case ranges | |
| after 2627 | 2755-2764 | C230 to C239 | |
| 2654 | 2791 | C326: the comment's place in the order | point 1 |
| 2752-2756 | 2889-2895 | Question 12 | |
| 2991-2994 | 3130-3133 | Question 41: the renderer cannot write this comment yet | |
| after 3112 | 3252-3291 | Questions 57 and 58 | point 2 |
| 3140-3162 | removed | The *Left open* bullet this settles | |

In the architecture chapter, base:1830 adds question 58 to the list of code gaps.

## Hand-over to #299 (lines on `bf16af6`)

- **G3**, `src/autobook/pipeline/decide.py:303-305`, refuses every such `a`. It needs the
  exception with all three conditions. The first two come from the review record and the row.
- **The third condition needs the entries of the loaded ledger**, which `decide` does not read:
  `load_facts` (`decide.py:134-169`) gives it the accounts (`:167`) only. For each unchanged
  entry: does it move more than one currency (`correlator.py:188`), or does
  `fx_gate.held_legs` (`fx_gate.py:113`) hold one of its own postings?
- **Use one function for `fx_offered` and for the third condition.** If `review-file` and
  `decide` judged differently, an `a` would exit 5 although nothing had changed. `propose`
  judges it in a third place (`disposition.py:311-319`), with the row's currency for every
  account the entry moves.
- **The comment of an offered match** (R4; R12, place 7) belongs in `_comments`
  (`review_file.py:506`), after the held match and before the no-create comment, in its two
  forms.
- **The interim comment `_IN_LEDGER` must go from such a row** (`review_file.py:95-97`, written
  at `:528` above every row with a recorded match, marked `deferred: #299`). It says that an
  account typed over with `a` would book the entry twice. Above an offered match `a` alone does.
- `decide.py:711-718` refuses every file with a decision on a candidate line. Until that goes,
  no file reaches the exception.
- **C236** exits 5 until #46 builds the version gate, then 3. C238 keeps testing G3 after that,
  since its version tuple never changes.
- The parser needs no change for this: `a` is decoded as a create and `a` with `u` is refused
  (`review_parser.py:806-840`).

## Checks run on the final text

- `engine/nox.sh gate` with `$PDCA_WORKTREE` set: exit 0. 4179 tests passed; 15 were
  deselected (`live_paperless`, not part of the gate). fmt, lint, types, licences, typos and
  docs passed (232 relative links, 0 broken). `patch.diff` gives exactly the tree it ran on.
- C127, C129, C168 and C225 are byte-identical to the base. The only existing case that changed
  is C326. No case ID is used twice; the questions are numbered 1 to 58 without a gap.
- Every link reference is defined and used, and the anchors of all 30 relative links in the two
  files exist (the gate does not check anchors).
- `gitleaks` on both files: no leaks. `git diff --check`: clean.
- Throwaway, not shipped: the cases' entries through the real FX gate, with the three conditions
  sketched from the spec's text. All 18 `a`s come out as the cases say. Without the third
  condition four flip from refused to accepted: C236, C233's fifth copy and C238 twice.
- Throwaway, not shipped: the rows of C230, C231, C238 and C239 through the real renderer and
  parser. The row line is `?` and `held_match` `null`; `a` is a create, with or without the
  comment lines; `a` with `u` is refused. Once C238's directive is changed back, the row is
  written `a` and decoded as a confirm: its line differs from the offered one in nothing else.

## Refuting my own test

- **(a) Red without the fix?** No test ships, so nothing goes red. By reading: the base has no
  C230 and lists the question as open (base:3140). The sketch shows that the third condition
  matters, but it runs my reading of the rule, not product code.
- **(b) Production path?** No for G3: `decide` has no exception yet. The FX gate, the renderer
  and the parser ran as they are.
- **(c) Is the fault in the fixture?** No fixture ships. C236 and C238 contain it: a change
  outside the entry, undone after the review was written.

The sign-off says that a docs-only result without a test is no reason to rebuild and that
C4-verify is expected to exit 77. To validate by hand: read G3 (new:1040-1131) against C230 to
C239, then *An offered match* (new:1364-1383) against the comments those cases expect.

## Limits

- The patch applies to `bf16af6` only. It does not apply to `origin/main` (`57a9443`), because it
  builds on earlier changes of this wave to the same file, #292 among them.
- Two reads were denied by the permission check, and I did not try another way:
  `iteration-v4/SUMMARY.md` from section 5 on, and, at the end, the brief's main part and its
  first three carry-forward blocks. The last check against the success criteria therefore used
  my notes from the first read. The latest carry-forward block I read in full.
