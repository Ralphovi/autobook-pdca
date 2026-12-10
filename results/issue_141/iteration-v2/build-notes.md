# Build notes — issue 141 / sepa-split-tags-and-ampersand-names (iteration 2)

Base: `origin/main` 1092d7f. All edits are in `$PDCA_WORKTREE`. Nothing is committed or
pushed, and no PR is open.

## What iteration 1 missed, and what changed

Check's T5 finding: in the (1a) matrix, `ABWA+` and `ABWE+` follow another *kept* tag
(`SEPA_TAGS` order, `tests/test_normaliser.py:53-69`: `SVWZ+ ABWA+ ABWE+`). Nothing has
to end a kept value, so the boundary lookahead of rule 1 never ran for them. A mutant
whose lookahead knew only a whole `ABWE+` passed all 115 tests, yet it erased the
beneficiary in `EREF+… AB\nWE+BEISPIEL VERBAND`.

The production change is the same as iteration 1. The rejected part was the test's
binding, not the fix, so the profiles are unchanged. The new work is in the tests:

- New test `test_a_split_kept_tag_ends_the_dropped_value_before_it`
  (`tests/test_normaliser.py:245-264` after the patch). It covers kept tag
  {`CRED+` `SVWZ+` `ABWA+` `ABWE+`} × line break {`\n` `\r\n` `\r` `\n\n`} × split position
  {1-4}, which is 64 cases. Each memo is `EREF+ZZZENDTOEND0815 <split kept tag><value>`
  and must give exactly the kept value. The unsplit memo must give it too. Right after a
  dropped value, only the split kept tag's lookahead branch can stop the drop, so this
  binds the boundary role of each of the four kept tags.
- New helper `_split` (`tests/test_normaliser.py:124-127`), shared with the (1a) matrix
  test. That test used to do the same split inline. Its behaviour is unchanged.

The mutation scan below shows the finding is closed. I went with a dedicated test, not a
reordered `SEPA_TAGS` or more matrix memos. `SEPA_TAGS` is existing fixture data ("in the
order of ch.5"), and reordering it would change existing parameters. The brief rules
that out (criterion (3)).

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
| `tests/test_normaliser.py` | after `:123` | `:124-129` | `_split` helper |
| same | after `:172` | `:179-198` | `default` cases, criterion (2), with the guards |
| same | after `:200` | `:227-264` | the 4 × 4 matrix (1a), and the new kept-tag-after-dropped test |
| same | after `:243` | `:310-320` | table rows (1b) and guards (1c) |

No change to `normaliser.py` or `NORMALISER_VERSION`, and no existing assertion is edited.

## Why this shape (unchanged from iteration 1)

- **The allowance has to be inside the patterns.** A rule can only replace its match with
  a space, so no profile rule can rejoin a split tag before the tag rules run.
- **Verbose mode (`(?x)`).** With `[\r\n]*` between every character, rule 1 is about 700
  characters on one line. Verbose mode gives one tag per cell. With the `[\r\n]*`, the
  layout and the comments removed, both new patterns equal the `main` patterns character
  for character. Iteration 1 checked this mechanically.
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
   accepts it, and the doc states it plainly.
7. **The matrix test calls `test_no_sepa_tag_and_no_dropped_value_survives` directly.**
   That applies exactly its assertions, as (1a) asks.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` (C4-verify) reverted the
  production hunks and kept the tests: 88 of 179 failed. That is the 16 matrix cases, the
  7 table rows, `1&1 TELECOM`, and all 64 new cases. On `main`, a split `SVWZ+`, `CRED+`,
  `ABWA+` or `ABWE+` after `EREF+` is swallowed into the dropped value. With the fix, all
  179 passed (`C4 PASS`).
- **(b) Production path?** Yes. Every case calls `normaliser.load()` on the package
  profiles from the worktree's `src/`, then `normalise()`. There is no mock and no copied
  pattern.
- **(c) Fixture includes the fault?** Yes. The memos hold real `\n`, `\r\n`, `\r` and
  `\n\n` characters inside the tags. In the new test, the split kept tag comes right
  after a dropped value, which is the one place its boundary role decides the output.
- **Mutation scan (the reviewer's method, done for every branch).**
  `.pdca-scratch/mutate.py` builds 33 mutants. Each one restores the whole-tag form of
  one of the 30 split-tolerant tag forms in `sepa.toml`, or drops one of the 3
  `[\r\n]*\+`. It loads each mutant as a user `sepa.toml` override and runs
  `tests/test_normaliser.py`. All 33 are killed, measured as failures beyond the identity
  override's baseline:
  - `ABWA+` and `ABWE+` in the lookahead (the T5 mutant) are killed by 13 tests each.
    Iteration 1's tests killed neither.
  - All 11 dropped-tag forms in rule 1, all 4 kept-tag forms in rule 1, all 4 in rule 2,
    and all 3 `+` forms are killed, by 9 to 26 tests each.
  - The 11 *dropped*-tag branches of the **lookahead** are killed by exactly one test,
    the version test (`test_a_missing_user_directory_means_package_profiles_only`). That
    is an artifact of loading the mutant as an override. By behaviour these 11 mutants
    are **equivalent**: when a dropped value runs past a split dropped tag that it does
    not stop at, the same text is removed up to the next recognised tag or the end. The
    only difference is one space instead of two, and whitespace is collapsed. No memo can
    tell them apart, so no test can bind them. They stay in the lookahead so that it
    still lists the full set, as ch.5 §5.2 says ("every tag of the set ends the value
    of the tag before it").

## Checks run

- C4-verify (`engine/scripts/run-verify.sh`): PASS, red 88 of 179 and green 179 of 179.
- `engine/nox.sh gate` on the worktree passed every session: fmt, lint, types,
  test-3.14, licences-3.14, typos and docs.
- Pre-commit: I ran `gitleaks stdin` on every changed file and found no leaks.
  `git diff --check` is clean. The hook `forbid-machine-local-files` does not apply,
  because no machine-local file is touched.
- Not run: test-3.11, 3.12 and 3.13 in this iteration (iteration 1 ran 3.12 and 3.13 on
  this file and both were green). I also did not run a local Codex review, which is
  wanted before any push.

## Housekeeping

- `.pdca-scratch/` in the worktree holds the mutation scan (`mutate.py`, `mutplugin.py`,
  `mutant.toml`). It ignores itself through its own `.gitignore` and is not in
  `patch.diff`. I left it for the harness to reclaim.
- `test_normaliser.py` in this bundle is a copy of the patched `tests/test_normaliser.py`.
- Beyond the brief I read the carry-forward material in `iteration-v1/` (the patch, the
  build notes, and the review/adversary sections on `ABWE+`) and the runner scripts.
