# Build notes: issue 293 / decline-displayed-fx-confirmation (iteration 2)

## Read first

- **The patch needs #292 in the base.** It is written against the worktree base `bf16af6`
  (`origin/main` `57a9443` plus this wave's integrations). `git apply --check` on
  `origin/main`'s `v1.md` **fails** at line 384, and the text cites G4 and C229, which come
  from #292. The brief says "no prerequisite"; that does not hold for the patch as built.
  Publish it after #292 is merged, or rebase it.
- **Docs only, no test.** Nothing runs the new rule. C230 to C236 are specification for #299.
- **New for sign-off:** accepting an older review books nothing twice only under a condition
  the brief does not state. See *Sign-off questions*.
- One file changed: `docs/design/specs/review-file/v1.md`.

## What this iteration changes

I started from `iteration-v1/patch.diff` (the rule itself was not refuted) and changed what
the carry-forward lists. Line numbers are in `v1.md` after the patch.

| Finding | Fix |
|---|---|
| C231 would exit 3 at the version gate | Its setup now has a trial of the changed configuration run and accepted before the review is written (2693). `trial accept` writes only the version tuple (`0005:256`), so no `propose` runs and the match stays. |
| No case for the condition "at least one line holds the identity" | New C235 (2697): G moved outside the match window with its `autobook-id` kept. The identity resolves, so G4 does not apply, and G3 alone refuses. A second part adds an unrelated entry J that §7 offers, so "some line is offered" fails too. |
| R1's prose was also true of no line | Rewritten to name both conditions (392-397). G3 says the same (1060-1062). |
| The reason for accepting an older review did not cover C231's ground | G3 limits the fingerprint argument to an edit of the entry, and names the version gate, exit 3, for a configuration change (1086-1092). New C236 (2698) covers it. |
| C230's lower-case row IDs are not of R9's form | C230 to C236 use `Q7M2XB` and `Q7M9KD`. The old `f1a2b3` was also C84's row. |
| C4: is specification evidence enough? | Not a build item. Still open for the human. |

C235 and C236 are inside the range reserved for this bundle (C230 to C239).

## All changed passages, and the 0005 sentence they follow

Main sentence: `0005:1309-1312`, "The user may instead decline it: `a` on the line is then a
create bound to exactly the candidates shown".

| `v1.md` | Passage | 0005 |
|---|---|---|
| 387-397 | R1, provisional `search` match | 1309-1312 |
| 446-448 | R2, identical entries: C233 in the case list | |
| 606-620 | R3, *The match §7 offers*: the three things `fx_offered` decides | 1298-1312 |
| 839-841, 847 | decide table: case lists of `keep`/`omitted`, `create`, `match` | |
| 1040-1092 | G3 and its exception | 1309-1312; 1887 (claim-blind set); 1645-1652 and 1772 (version tuple) |
| 1290-1325 | R4, `search` match not shown as the proposal: the reason per status | 1309-1312 |
| 2047-2050 | Conformance ranges | |
| 2692-2698 | C230 to C236 | 1212-1220 (C231), 1298-1322 |
| 2820-2829 | Open question 12 | |
| 3186-3194 | Open question 57 (new): the code lags; names #299 and #46 | |
| base 3140 on | *Left open* bullet, removed | |

C127, C129, C168 and C225 are byte-identical to the base (checked with `diff`).

## Choices the brief does not spell out

1. "Every line that does" means every line **of kind `m`**. A line of kind `e` always has
   `fx_offered` `false` (R3), so counting it would refuse a decline over a line that cannot
   be the match.
2. C232 cites (G3, G4): an edited hand-written entry's match is also lost. C235 is the case
   where only G3 refuses.
3. Question 57 sits in its own group after 56, because `57.` straight after `50.` in one
   Markdown list renders as 51.
4. C230's second row is dated 2026-10-26, outside G's window, so that §7's transfer screen
   does not show G under it. C235 moves G to 2026-11-20, outside both windows.

## Sign-off questions

1. The brief's question 1 (keep refusing until a `propose` has searched) is unchanged. I did
   not weigh its cost; the brief decides it.
2. The brief's question 2 says an older review "books nothing twice". For an undone **edit**
   the fingerprints ensure that. For an undone **configuration change** only the version gate
   (#46) does, and it is not built. If #299 and the writer land before #46, C231's older
   review can replace a later confirm and `apply` would book the line beside the entry.
   Question 57 in `v1.md` says so. Consider making #46 a prerequisite of that step.

## Handover to #299 (line numbers on `bf16af6`)

- `src/autobook/pipeline/decide.py:303-305`: G3 without the exception (brief: 266-268).
- `src/autobook/pipeline/decide.py:711-718`: refuses every file with a decision on a
  candidate line, so nobody meets the gap today (brief: 638-646).
- `src/autobook/pipeline/review_file.py:340-350` and `:406-409` already write `?` and
  `held_match` `null` for such a row, by reading.
- Sketch, untested: from the review record's lines of kind `m`,
  `holding = [line for line in m_lines if any(e["identity"] == row.matched_entry for e in line["entries"])]`,
  then `bool(holding) and all(line["fx_offered"] for line in holding)`. The `bool(holding)`
  is what C235 tests.

## Checks run

- `engine/nox.sh gate` on the final tree: exit 0, all 8 sessions, 4179 passed, 15
  `live_paperless` deselected. A first run failed in `types`, `test` and `licences` because
  the sandbox blocked `pypi.org`; the second run had access to it.
- `docs_links`: 232 relative links, 0 broken. Every link reference in `v1.md` is defined and
  every definition is used.
- Commit hooks: no formatter applies to `.md`. `gitleaks stdin` on the file finds no leaks
  and `git diff --check` is clean. I did not run `pre-commit` itself.
- Scratch files (edit scripts, a copy of the base text, the gate log) went to the sandbox's
  `$TMPDIR`, not to the worktree.

## Refuting my own test

There is no test (the brief: "Test file: none"), so none of the three can be answered "yes".

- **(a) Genuine red?** By reading only. On the base `grep -c C230` prints 0 and the *Left
  open* bullet is there (line 3140); after the patch 20 lines match and the bullet is gone.
  That shows the text changed, not that the rule is right.
- **(b) Production path?** No. No production code changes, and nothing exercises the
  exception.
- **(c) Fixture includes the fault?** No fixture is run. C232, C235, C236 and the third part
  of C233 are written as the cases that must still refuse.

C4-verify is expected to report UNVERIFIABLE (exit 77). Whether the rule is right is for the
reviewer and the human, against `0005:1298-1322`.
