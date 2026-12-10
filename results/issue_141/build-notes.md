# Build notes — issue 141 / sepa-split-tags-and-ampersand-names (iteration 3)

Base: `origin/main` 1092d7f. All edits are in `$PDCA_WORKTREE`. Nothing is committed or
pushed, and no PR is open.

## What iteration 2 missed, and what changed

Check's T5 finding: put the whole `KREF` back into both of its places in rule 1 (the
dropped-tag match and the boundary lookahead). All 179 tests still passed, yet a split
`KREF+` after a kept value then leaked its reference into the token. The cause is the
fixture order. In the (1a) matrix, `KREF+` follows `EREF+` (`SEPA_TAGS`,
`tests/test_normaliser.py:53-69`). `EREF+`'s dropped value runs on over a `KREF+` it does
not recognise and removes `KREF+`'s value along with it, so the token still comes out
right. The same holds for every dropped tag that follows another dropped value in the
matrix.

The production change is the same as iterations 1 and 2. The rejected part was the
tests, not the fix:

- New test `test_a_split_dropped_tag_after_a_kept_value_drops_its_own_value`
  (`tests/test_normaliser.py:267-287` after the patch). The cases are dropped tag (all 11)
  × line break {`\n` `\r\n` `\r` `\n\n`} × split position {1-4}, which is 176 cases. Each
  memo is `SVWZ+MITGLIEDSBEITRAG <split dropped tag><dropped value>` and must give exactly
  `MITGLIEDSBEITRAG`. The unsplit memo must too. A kept value stops at nothing, so only
  the split tag's own match in rule 1 can remove the dropped value. That binds each
  dropped tag's match form.
- It mirrors iteration 2's `test_a_split_kept_tag_ends_the_dropped_value_before_it`
  (`:246-264`), which covers the other context. The two tests together cover each split
  tag in the one context where its role decides the output.

The finding is reproduced and closed. The `KREF` mutant (both places whole) passes all
179 tests that existed before this iteration (`-k "not test_a_split_dropped_tag_after…"`:
179 passed). The new test fails 12 of its cases on it: `KREF` × 4 line breaks × k=1..3.
k=4 still passes, because the `[\r\n]*\+` covers a break before the `+`.

## What changed (path:line on `main` → after the patch)

| File | On `main` | After | Change |
|---|---|---|---|
| `src/autobook/pipeline/profiles/sepa.toml` | header `:7-10` | new `:11-16` | the header says line breaks may split a tag |
| same | `:21` (rule 1) | `:27-45` | `[\r\n]*` between any two characters of every tag, in the dropped-tag match and in the boundary lookahead (verbose mode) |
| same | `:27` (rule 2) | `:51-55` | the same for the four kept tags |
| `src/autobook/pipeline/profiles/default.toml` | `:41-42` | `:41-44` | comment for rule 8 |
| same | `:44` (rule 8) | `:46` | `\b\d+\b` → `(?<!\d&)\b\d+\b(?!&\d)` |
| `docs/design/architecture/05-building-block-view.md` | `:592` | `:592-596` | the `default` bullet |
| same | `:598` | `:602-608` | the `sepa` bullet |
| same | after `:610` | `:621-639` | "Current limits", items (a), (b) citing #183, and (c) |
| `tests/test_normaliser.py` | after `:123` | `:124-127` | `_split` helper |
| same | after `:172` | `:179-196` | `default` cases, criterion (2), with the guards |
| same | after `:200` | `:227-243` | the 4 × 4 matrix (1a) |
| same | after `:200` | `:246-264` | split kept tag after a dropped value (iteration 2) |
| same | after `:200` | `:267-287` | split dropped tag after a kept value (**new in iteration 3**) |
| same | after `:243` | `:333-343` | table rows (1b) and guards (1c) |

No change to `normaliser.py` or `NORMALISER_VERSION`, and no existing assertion is edited.

## Why this shape (unchanged since iteration 1)

- **The allowance has to be inside the patterns.** A rule can only replace its match with
  a space, so no profile rule can rejoin a split tag before the tag rules run.
- **Verbose mode (`(?x)`).** With `[\r\n]*` between every character, rule 1 is about 700
  characters on one line. Verbose mode gives one tag per cell. With the `[\r\n]*`, the
  layout and the comments removed, both new patterns equal the `main` patterns character
  for character.
- **Not `\s*`.** It would also accept spaces and tabs between tag letters. The brief
  limits the split to line breaks, and a space split is limit (a).
- **Not whitespace anchoring.** The brief excludes it, because it breaks glued exports.
- **Rule 8.** Both lookarounds need a *digit* on the far side of the `&`. The shorter
  `(?<!&)\b\d+\b(?!&)` would also keep `&4711`, `4711&` and the `1` in `A&1`.

## Things to weigh at sign-off

1. **The version changes for every account**, so a backtest re-run is forced (brief,
   Difficulty).
2. **Item 2b ships with no real-data trigger.** The brief asks for this to be confirmed.
3. **Rule 8 looks only one character past the `&`.** So `X1&4711` and `4711&0815X` also
   keep a run that `main` removed. The ch.5 wording covers this.
4. **`1&1` still disappears right after `NR.`, `REF ` or `KARTE `.** Rules 2 and 3 run
   first. `main` does the same, and those rules are out of scope.
5. **Leftover punctuation**, for example `1&1-4711` → `1&1-`. This is existing rule-9
   behaviour.
6. **Limit (a) is an IBAN-in-token path** (`SVWZ+MARKT IBA N+DE00ZZZ000`). The brief
   accepts it, and the doc states it plainly. I did not add a test that pins it. That
   test would assert an IBAN in a token as the expected output, and it would block the
   #183 fix.
7. **The matrix test calls `test_no_sepa_tag_and_no_dropped_value_survives` directly.**
   That applies exactly its assertions, as (1a) asks.

## Refuting the test

- **(a) Genuine red?** Yes. I ran `engine/scripts/run-verify.sh` (C4-verify) with
  `PDCA_BUNDLE`, `PDCA_WORKTREE` and `PDCA_BRIEF_BASE=origin/main`. It reverts the
  production hunks and keeps the tests. Without the fix, 264 of 355 tests failed: the 88
  from iteration 2 (16 matrix, 7 table rows, `1&1 TELECOM`, 64 kept-after-dropped) plus
  all 176 new cases. With the fix, all 355 passed:
  `PDCA-EVIDENCE: C4 PASS — red without the fix (264 of 355 failed), green with it`.
- **(b) Production path?** Yes. Every case calls `normaliser.load()` on the package
  profiles from the worktree's `src/`, then `normalise()`. There is no mock and no copied
  pattern.
- **(c) Fixture includes the fault?** Yes. The memos hold real `\n`, `\r\n`, `\r` and
  `\n\n` characters inside the tags. In the new test, the split dropped tag comes right
  after a kept value. That is the one place where its own match decides the output.
- **Mutation scan.** This iteration also tries combined mutants per tag, which iteration
  2's scan did not. `.pdca-scratch/mutate.py` edits `sepa.toml` in place and restores it
  in a `finally`. For each of the 15 tags it restores the whole-tag form in every
  non-empty subset of the places that tag appears (rule-1 match, lookahead, rule 2). It
  also removes each of the three `[\r\n]*\+`. Each mutant runs `tests/test_normaliser.py`.
  That gives 48 mutants, and 37 are killed. Every combined `(match, look)` mutant is
  killed, including the T5 `KREF` one, and so is every kept-tag mutant and every `+`
  mutant.
  The 11 survivors are the **lookahead-only** mutants of the 11 dropped tags. They are
  equivalent by behaviour. A dropped value that runs on over a split dropped tag it does
  not stop at removes the same text, up to the next recognised tag or the end, that the
  stop-then-match path removes. The only difference is one space instead of two, and
  whitespace is collapsed. No memo can tell them apart, so no test can bind them. They
  stay in the lookahead so that it still lists the full set, as ch.5 §5.2 says ("every
  tag of the set ends the value of the tag before it"). Iteration 2's notes reached the
  same result.

## Checks run

- C4-verify: PASS (above).
- `engine/nox.sh -s fmt lint types typos docs test-3.14` with
  `PDCA_WORKTREE` set: all six sessions succeeded, and test-3.14 gave 1796 passed and
  1 skipped.
- Pre-commit: `gitleaks stdin` found nothing in any of the four changed files, and
  `git diff --check` is clean. `forbid-machine-local-files` does not apply.
- Not run: test-3.11, 3.12 and 3.13, and the local Codex review that is wanted before
  any push.

## Housekeeping

- `.pdca-scratch/` in the worktree holds `mutate.py` and `kref_combo.py`. Its own
  `.gitignore` (`*`) hides it, and it is not in `patch.diff`. I left it for the harness
  to reclaim.
- `test_normaliser.py` in this bundle is a copy of the patched `tests/test_normaliser.py`.
- Beyond the brief I read `iteration-v2/patch.diff` and `iteration-v2/build-notes.md`
  (carry-forward), plus the runner scripts `run-verify.sh` and `nox.sh`.
