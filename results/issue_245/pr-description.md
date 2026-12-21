## Summary
**User impact:** You cannot see which booking rules Autobook would propose from your past transactions, or check how often each would be right, before trusting it.

This PR adds `autobook trial mine`, which writes the proposed rules to a private file, each with its score and the transactions it gets wrong.

Reported in [#245](https://github.com/Ralphovi/autobook/issues/245).

## Motivation
A rule that books transactions automatically should be judged on evidence first. The file gives you that evidence, one rule at a time. It is also the input a later `rules accept` command is designed to read; that command is not part of this PR.

## What to look at
Run it on a corpus export, with the same settings as `trial backtest` plus the two bars:

```
autobook trial mine --corpus CORPUS --coa COA --rules RULES --out FILE \
  --max-distance D --min-margin M --min-precision 0.9 --min-held-out 3
```

- **One rule per line**, marked `?` (undecided), with its wrong rows as comments underneath.
- **Each rule is scored alone**, on the most recent 12 months, which it was not mined from. A broad merchant-name rule is charged for every row it matches, even rows a more specific rule would have taken.
- **The bars never hide a rule.** They are only recorded in the file's header.
- **The file is private.** It contains merchant words, creditor IDs and account names. The command prints nothing, and writes only `--out`.

Known limits:
- `--out` is protected only when the rules file or staging store already exists. If either does not, naming its path as `--out` creates the candidate file there. The architecture chapter's wording ("under no other path or link either") applies to existing files.
- A single candidate too long for one line (over 8192 bytes) makes the whole run exit 2, leaving `--out` unchanged.
- `--min-precision` takes at most 12 decimal places and `--min-held-out` at most 9 digits; longer values are refused.
- An existing rule is recognised by its ID only, so a hand-written rule with the same match but another ID is still offered.

## Root cause
This is new functionality: mining existed in the pipeline, but no command exposed it. Mining also scores all candidates together, so its numbers do not describe one rule accepted by itself.

## Fix
- New `pipeline/rule_candidates.py`: candidate ID, standalone scoring, and the file's writer and strict parser. The command parses its own output before replacing `--out`.
- The `trial mine` subcommand in `pipeline/trial.py` and `cli.py`, including the `--out` guard and fixed refusal messages that never quote a rule's ID.
- `Rules.flag_words`, so the rules file's ambiguity flags are also excluded from mining.
- The mining algorithm and its thresholds are unchanged.
- Proposal 0005, architecture chapters 5 and 14, and the scanner threat model are updated.

## Verification
- **Claim:** every candidate is written to a `0600` file, whatever the bars; invalid bars are refused.
  **Checked:** `src/autobook/pipeline/rule_candidates.py:150,283`, `src/autobook/pipeline/trial.py:1069,1191`; tests at `tests/test_rule_candidates.py:321-405`.
- **Claim:** each line holds the rule's own held-out numbers and wrong rows.
  **Checked:** `src/autobook/pipeline/rule_candidates.py:186-231`; test at `tests/test_rule_candidates.py:417`.
- **Claim:** IDs stay the same when only results change, and rules already in the rules file are not offered.
  **Checked:** `src/autobook/pipeline/rule_candidates.py:164`, `src/autobook/pipeline/trial.py:1177`; tests at `tests/test_rule_candidates.py:453,480`.
- **Claim:** edited measured fields and broken framing are refused with a line number, and hostile memo text cannot add a line. The check value is not a signature; status and target are meant to be edited.
  **Checked:** `src/autobook/pipeline/rule_candidates.py:234,322`; tests at `tests/test_rule_candidates.py:525-682`.
- **Claim:** existing rules and staging files are not overwritten, staging is not opened, and refusals leak no private text.
  **Checked:** `src/autobook/pipeline/trial.py:1158`; tests at `tests/test_rule_candidates.py:729-854`.
- **Test:** `tests/test_rule_candidates.py` is new. With the production changes reverted, 74 of the 77 tests run alongside it (including `tests/test_skeleton.py`) fail; with them, all 77 pass.

Fixes #245
