# Build notes: issue 293 / decline-displayed-fx-confirmation (iteration 4)

## Read first

- **v1 accepts one double booking; please decide on it.** An older review can replace a
  later confirm with a create that `apply` books beside the entry, where the offer came from
  an `open` directive the user has since changed back (C238). The brief says an older review
  "books nothing twice", which is not true for this cause. See *Sign-off questions*, 1.
- **The patch needs #292 in the base.** It is written against the worktree base `bf16af6`
  (`origin/main` `57a9443` plus this wave's integrations). It applies on #292's commit
  `450f0fb` and fails on plain `57a9443`. The text cites G4 and C229, which come from #292.
- **Docs only, no test.** The exception is not built, so no test can run it. C230 to C239 are
  specification for #299. C4-verify is expected to exit 77.
- Two files: `docs/design/specs/review-file/v1.md`, and one line in
  `docs/design/architecture/05-building-block-view.md`.
- C230 to C239 is the whole ID range reserved for this bundle, and it is now used up.

## What this iteration changes

I started from `iteration-v3/patch.diff`: nobody refuted the rule, only the coverage of the
cases. Line numbers are in `v1.md` after the patch.

| Finding | Fix |
|---|---|
| No case tests the exception under the offer `full` | New C239 (2724), with the adversary's own input: G also moves a clearing account, so the offer is `full`. `a` is accepted, from `pending` and `approved`; `a` with `u` exits 5. R1 (392-399), R3 (616-618) and G3 (1068-1069) now say that the offer does not matter. |
| Question 57 gave one way to refuse the older review as the only one | It now names both checks v1 does not make, and what each would do to C234 and C238 (3223-3229). |
| C4: is specification evidence enough? | Not a build item. Still open for the human. |

I then looked for other wrong implementations that would pass every case, since each round so
far had found one. That gave these changes, which no reviewer asked for:

- **C233, a fourth copy** (2718). A copy with another amount is a line of kind `e` that holds
  the recorded identity. It must not stop the exception.
- **C234, a second part** (2719). The user deletes the entry after the review was written. By
  the record the exception holds, but G4 still refuses. The brief's ordering note says so, and
  no case had it. G4's text now names it (1134-1138).
- **C235, corrected** (2720). J is now booked after the `propose`. If it had been there before,
  the search would have found two entries and never matched the row to G.
- G3 points to question 58 (1114-1115), as every other "as built" question has a pointer.
- `05-building-block-view.md:1830` says which open questions record where the code differs.
  Question 58 is a new one, so the list is now "(38 to 43, 58)".

## Do the cases pin the rule?

I rendered C230, C233, C235, C237 and C239 with the production renderer and parsed them with
the production parser. Then I judged the resulting review records by the specified rule and
by nine wrong ones. The specified rule gives the stated outcome in all 14 states.

| Wrong rule | Caught by |
|---|---|
| only under the offer `fx_confirmation` | **C239 alone** |
| lines of kind `e` count too | **C233, copy 4 alone** |
| every line of kind `m` must be offered, whatever its identity | C237, C235 with J |
| no "at least one line" (true of no line) | C235 |
| any offered line will do | C235 with J, C233 copy 3 |
| one offered line with the identity is enough | C233 copy 3 |
| exactly one line may hold the identity | C233 copy 2 |
| only lines that stand for one entry | C233 copy 1 |
| no exception (as built) | C230, C233, C237, C239 |

**Limits.** I set by hand which entries each screen found; the claim that §7's transfer screen
finds the copy with another amount is by reading (`0005:1383-1395`). A throwaway sketch
evaluated the rule, not product code. C232, C234 and C236 need G4, `apply` or the version gate,
so I checked their outcomes by reading only. The scripts were not kept.

## All changed passages, and the 0005 sentence they follow

Main sentence: `0005:1309-1312`, "The user may instead decline it: `a` on the line is then a
create bound to exactly the candidates shown".

| `v1.md` | Passage | 0005 |
|---|---|---|
| 387-399 | R1, provisional `search` match | 1309-1312 |
| 449-450 | R2, identical entries: C233 in the case list | |
| 608-621 | R3, *The match §7 offers*: the three things `fx_offered` decides | 1298-1312 |
| 842-844, 850 | decide table: case lists of `keep`/`omitted`, `create`, `match` | |
| 1045-1115 | G3 and its exception | 1309-1312; 1883-1888 (candidates checked at apply); 1645-1650, 1763-1772 (version tuple); 1221-1232 (`open`) |
| 1134-1138 | G4: the create over a §7 offer in its list | |
| 1313-1346 | R4, `search` match not shown as the proposal: the reason per status | 1309-1312 |
| 2070-2073 | *Conformance*: the ranges | |
| 2715-2724 | C230 to C239 | 1212-1232 (C231, C238), 1298-1322, 3597-3617 (C239: trade evidence) |
| 2849-2855 | Open question 12 | |
| 3212-3239 | Open questions 57 (older review) and 58 (the code lags; names #299 and #46) | |
| base 3140-3162 | *Left open* bullet, removed | |

C127, C129, C168 and C225 are byte-identical to the base (checked by script), and no other
existing case changed.

## Choices the brief does not spell out

1. "Every line that does" means every line **of kind `m`**. A line of kind `e` always has
   `fx_offered` `false` (R3), so counting it would refuse a decline over an entry that cannot
   be the match.
2. C232 cites (G3, G4): an edited hand-written entry's match is also lost. C235 is the case
   where only G3 refuses.
3. C238 keeps the outcome "accepted" instead of adding a refusal, because criterion 2 asks for
   that and criterion 1 lets only the review record and the row's state decide.
4. The new situations went into C233 and C234 because no ID is left for cases of their own.

## Sign-off questions

1. **Accept C238's double booking?** It takes four steps: a review while the `open` names
   several currencies or none; the `open` changed back; a confirm from a new review; then `a`
   saved on the old review, over a line that shows the entry. I kept "accepted" because
   criterion 1 lets only the review record and the row's state decide. The alternatives, both
   named in question 57:
   - **G3 also refuses where the entry is unchanged since the review and §7 no longer only
     offers it.** If you do not accept C238, I would take this one. I ran the check with the
     real FX-leg gate over C230, C231, C234, C236, C238 and C239: only C238 changes, to
     exit 5. It also refuses C236 without the version gate, so question 2 goes away. Cost: one
     condition in G3, C238's outcome and question 57; in #299, one gate run on the entry's
     postings under the lock. It relaxes criterion 1.
   - G3 refuses where the row was decided after that review was written. This closes every
     cause, but C234 would then exit 5, against criterion 2, and no rule of R4 compares
     reviews today (question 32).
2. **Order #299 after #46?** Until the version gate exists, C236 ends as C238 does. Question
   58 says so.
3. The brief's question 1 (keep refusing until a `propose` has searched) is unchanged. The
   brief decides it; I did not weigh its cost.
4. **For a follow-up, not decided here:** nothing in the file tells the user whether `a`
   confirms or creates on such a row. In C231 and C238 the entry's line looks like that of any
   ordinary match, and until now a mistaken `a` was refused. The base has the same gap for
   offers `propose` finds (C97, C106). A comment line would close it.

## Handover to #299 (line numbers on `bf16af6`)

- `src/autobook/pipeline/decide.py:303-305`: G3 without the exception (brief: 266-268). I ran
  `_plan` on C230, C231, C237, C238, C239 and C233's fourth copy: each `a` is refused there
  with "a create over a match the review did not show as proposed".
- `src/autobook/pipeline/decide.py:711-718`: refuses every file with a decision on a candidate
  line, so nobody meets the gap today (brief: 638-646).
- `src/autobook/pipeline/review_file.py:396-413` already writes `held_match` `null` and `?` for
  these rows, also under `full`, and `review_parser.py:812` already refuses `a` with `u`.
- Sketch: from the review record's lines of kind `m`,
  `holding = [l for l in m_lines if any(e["identity"] == row.matched_entry for e in l["entries"])]`,
  then `bool(holding) and all(l["fx_offered"] for l in holding)`.

## Checks run

- `engine/nox.sh gate` on the final tree: exit 0; 4179 passed, 15 `live_paperless` deselected.
  `patch.diff` is byte-identical to the tree that was gated.
- `docs_links`: 232 relative links, 0 broken. Every link reference in `v1.md` is defined and
  every definition is used; no case ID is used twice.
- Commit hooks: no formatter applies to `.md`. `gitleaks stdin` on both files finds no leaks
  and `git diff --check` is clean. I did not run `pre-commit` itself.
- Gate logs and temporary git indexes went to the sandbox's `$TMPDIR` (`issue293-*`) and are
  still there. The worktree holds only the two changed files and the gate's ignored caches.

## Refuting my own test

There is no test (the brief: "Test file: none"), so none of the three can be a plain "yes".

- **(a) Genuine red?** Only outside a shipped test. On the base, `C230` occurs 0 times and the
  *Left open* bullet is at line 3140; after the patch the cases are there and the bullet is
  gone. Production's G3 also still refuses the `a` these cases accept (*Handover*).
- **(b) Production path?** No. The patch changes no code, and the exception does not exist yet.
  My checks drove the real renderer, parser and FX-leg gate, but not the exception.
- **(c) Fixture includes the fault?** No fixture ships. The failing element is written into the
  cases: C232, C233's third copy, C234's deletion and C235 must still refuse.

Whether the rule is right is for the reviewer and the human, against `0005:1298-1322`.
