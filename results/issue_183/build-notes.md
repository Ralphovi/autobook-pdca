# Build notes: issue 183, `sepa-separated`

Base: the cycle worktree at `a3eaeec` (the pdca-integrate tip over `origin/main`
272265e). `patch.diff` applies to both (`git apply --cached --check`).

## What changed

| Where | Change |
|---|---|
| `src/autobook/pipeline/profiles/sepa-separated.toml:1-78` (new) | Extends `default` (`:15`). Three rules |
| same, `:24` (rule 1) | `IBAN+` / `DEBT+` found with no boundary, only before an IBAN-shaped value; removed up to the next tag (glued or not) or the end |
| same, `:47` (rule 2) | `sepa`'s dropped rule, with the boundary before the tag and in the lookahead |
| same, `:72` (rule 3) | `sepa`'s kept rule, with the boundary |
| `src/autobook/pipeline/profiles/sepa.toml:6-7` | Comment only, outside the pattern strings, so `sepa`'s rules (and their part of the version digest) are byte-identical |
| `tests/test_normaliser.py:367-542` | One `sepa` pin and the `sepa-separated` tests |
| `docs/design/architecture/05-building-block-view.md:659` | "Two profiles" to "Three profiles" |
| same, `:691-705` | The new profile and when to choose which |
| same, `:719-732` | The open-problem bullet replaced by what remains |

## Choices

- **Boundary `(?<![^\W_])`**: "no letter or digit right before", Unicode-aware (`MÜBIC+`
  stays whole). `\b` or `(?<!\w)` would also count `_` as a letter. `(?<!\S)`
  (white space only) fails criterion (3); see the mutant below.
- **Rule 1 runs first.** It leaves a space where the removed field stood, so a glued
  following tag then sits at a boundary and rules 2 and 3 give it its own role.
- **`\s*` in the shape**, not only space, CR and LF: a superset of what the brief asks, so
  a tab or a no-break space inside the start of an IBAN does not defeat it.
- **The tag list is now written three times in the new file and twice in `sepa.toml`**
  (plus `mining.py`). TOML has no include for a pattern fragment; sharing it needs a
  `normaliser.py` change, which the brief excludes.

## Things to weigh at sign-off

- Rule 1 also runs on a correctly mapped account. There it can differ from "boundary
  only" in two cases: a word ending in `IBAN`/`DEBT` + `+` + IBAN-shaped text (documented),
  and a word ending in tag letters inside an IBAN-shaped `IBAN+`/`DEBT+` value, where
  the removal stops at that word, as under `sepa`. The second is what the brief specifies
  ("glued or not"); real IBAN values hold no `+`.
- `default.toml:3-4` still says only "`sepa` extends it". Left, because the brief says
  `default.toml` does not change.
- No threat-model change: no new input or trust boundary, and no package account is mapped.
  `.oss-scanner/threat_model.md` does not mention profiles by name.
- Shipping the file changes `Normaliser.version` for every account, so one backtest re-run.

## Verification

- `engine/scripts/run-verify.sh` (C4-verify):
  `473 passed` with the fix; `117 failed, 356 passed` with the production hunks reverted;
  `PDCA-EVIDENCE: C4 PASS`. I pointed `PDCA_BUNDLE` at the Do output directory, and
  `PDCA_DEPS_STAMP` at a copy of the instance's stamp in `$TMPDIR` (the instance venv is
  read-only to me; the dependency list is unchanged, so nothing was installed).
- `engine/nox.sh gate`: all 8 sessions succeeded (fmt, lint, types, test-3.14 with 3144
  passed and 15 deselected, licences, typos, docs). Only Python 3.14 ran here; CI covers
  3.11-3.13.
- `C4-testenv-collect` was not run (it needs the Docker image). The test module adds no import.
- `gitleaks stdin` over `patch.diff`: no leaks. `ruff format` was applied.

## Mutation proof of the boundary and the IBAN rule

Each mutant replaced `sepa-separated.toml` in the worktree and was run through
`run-verify.sh` (its green leg goes red); the file was restored and compared afterwards.
Run before a last lint-only edit of three assertions (they now compare `(profile, token)`).

```
################ MUTANT sepa-patterns          (patterns replaced by sepa.toml's)
      4 test_sepa_separated_does_not_end_a_dropped_value_inside_a_word
     45 test_sepa_separated_keeps_a_value_word_that_ends_in_a_tag      <- criterion (1)
      2 test_the_limits_of_sepa_separated
51 failed, 422 passed
################ MUTANT no-iban-rule
     14 test_sepa_separated_leaks_no_iban_shaped_value_of_a_glued_tag  <- criterion (4)
      6 test_sepa_separated_removes_a_glued_iban_wherever_it_is_wrapped
      1 test_the_limits_of_sepa_separated
21 failed, 452 passed
[iban] [debt] [debt-iban] [iban-debt] [iban-bic] [iban-svwz] [iban-split-svwz]
[break-after-plus] [break-in-start] [space-after-plus] [spaced-out] [break-in-value]
[split-tag] [lower-case]
################ MUTANT iban-one-run           (\+[A-Z]{2}\d{2}[A-Z0-9]* and nothing more)
     10 test_sepa_separated_leaks_no_iban_shaped_value_of_a_glued_tag
      6 test_sepa_separated_removes_a_glued_iban_wherever_it_is_wrapped
      1 test_the_limits_of_sepa_separated
17 failed, 456 passed
[debt-iban] [iban-debt] [iban-bic] [iban-svwz] [iban-split-svwz]      <- adjacent
[break-after-plus] [break-in-start] [space-after-plus] [spaced-out] [break-in-value]
################ MUTANT whitespace-boundary    ((?<!\S) as the boundary)
     11 test_sepa_separated_finds_a_tag_right_after_punctuation        <- criterion (3)
11 failed, 462 passed
################ MUTANT no-lookahead-boundary
     15 test_sepa_separated_does_not_end_a_dropped_value_inside_a_word
      1 test_the_limits_of_sepa_separated
16 failed, 457 passed
################ MUTANT no-kept-boundary
     12 test_sepa_separated_keeps_a_value_word_that_ends_in_a_tag
12 failed, 461 passed
```

`test_sepa_separated_does_not_end_a_dropped_value_inside_a_word` goes beyond the brief's
listed cases. While planning the mutants I saw that none of those cases binds the boundary
in the lookahead, so I added it before running them.

## Refuting my own test

- **(a) Genuine red?** Yes. With the production hunks reverted: 117 of 473 failed (the
  profile is missing, so `load` refuses the mapping). Because that red only proves the
  file is missing, the mutants above bind each part of it.
- **(b) Production path?** Yes. Every test goes through `normaliser.load` and
  `Normaliser.normalise` with the shipped package profile. No copy, mock or test-only regex.
- **(c) Fixture includes the fault?** Yes. The memos hold the failing elements: value words
  ending in every tag (`ARAIBAN+`, `MÜBIC+`, `X1SVWZ+`), and an account mapped by mistake
  with glued, adjacent, wrapped and spaced `IBAN+`/`DEBT+` values (synthetic, `ZZZ`). The
  sweep puts a space or line break at every position of the field, alone and followed by
  every tag, whole and split.
