## Summary

**User impact:** You cannot yet write down how your statement lines should be booked. Rules such as "this creditor is my insurance" exist only inside the backtest, so Autobook has nowhere to keep them and no way to apply them.

This PR adds a private rules file you can edit by hand, and an engine that says for each line where it would be booked, why, and whether it is safe to pre-mark. No command calls the engine yet, so nothing changes in day-to-day use.

Reported in [#42](https://github.com/Ralphovi/autobook/issues/42). It also completes [#186](https://github.com/Ralphovi/autobook/issues/186) by using the new pattern language in the rules file and engine.

**Merge #200 first.** This builds on its commit d40baba57cb78068c7fd5e70d161da082b98b973.

## Motivation

Rules are meant to be the first step of classification: predictable, easy to audit, and mostly mined from your own history. Without a file and an engine, the review file cannot show that a rule proposed a booking, and accepted mined rules (#179) have nowhere to go.

## What to look at

- **The file format**, in the *Classifier* section of architecture chapter 5. It is the hardest part to change once people have written rules. It is TOML: Python reads it without a new dependency, and an amount in cents cannot silently become a decimal.
- **When a line may be pre-marked.** This is the safety property:
  - A creditor-ID rule is asked first, then memo-pattern rules, then the guess from booking history.
  - A merchant you list as ambiguous (say PayPal) may get a proposal, but is pre-marked only if a creditor-ID rule decides it.
  - A rule with `auto = false` proposes and never pre-marks.
- **When a line is left for you:** rules of equal priority disagree; a split does not add up exactly, or would leave 0 cents for its "remainder" part; or the target account is closed, does not take the currency, or is the account the line came from.
- **Trade lines** go to the source's clearing account or are left for you. When checking for a conflicting rule, only the highest-priority matches count, so a lower-priority rule (a fee rule, for example) does not hold the line back.
- **To try it:** run `pytest tests/test_rules.py`.

Open questions, not settled here:

- A line of 0 cents can still be pre-marked by a single-target rule or a history guess, while a split with a remainder leaves it for you.
- The fixed amounts in a split have no currency. A split rule that names no source account applies the same number to a line in any currency. This is worth deciding before #179 starts writing rules.
- The guard that stops ordinary rules and history guesses from booking to a clearing account only works when the caller passes the clearing accounts in. Whoever connects the engine to a command should make that argument required.
- #200 notes that memo length is not capped, which affects how much memory some accepted patterns can use. This PR does not add a cap.

## Root cause

Nothing implemented the designed cascade: `classifier.classify` was a stub that raised `NotImplementedError`, and there was no rules file or loader. The only code applying rules was the miner's scoring of its own candidates.

## Fix

- **New `autobook.pipeline.rules`:**
  - `load` reads the TOML file strictly. Every pattern and ambiguity flag goes through `rule_pattern`.
  - `classify` decides one row: trade recognition, then creditor-ID rules, the ambiguity flag, memo-pattern rules and the caller's kNN result. The document-keyed and LLM tiers are empty for now.
  - `conflict_report` counts, over past rows, where two rules, or a rule and kNN, would book differently. It holds only counts, rule ids and tier names.
- **`mining.py`** makes its creditor-ID reader public, so the miner and the engine share one extractor.
- **`classifier.py`** drops the `classify` stub. The cascade lives in `rules` to avoid an import cycle; two existing test files are updated to match.
- **Docs:** architecture chapter 5 gets the schema and engine behaviour, proposal 0005 now says the file is TOML, and the threat model covers the new file and engine.

Not included: wiring into `autobook propose`, document-keyed rules, the LLM tier, rule packs, and the `autobook rules` commands.

## Verification

Line numbers are as of this branch.

- **Claim:** an ambiguous merchant is never pre-marked below a creditor-ID rule.
  **Checked:** `src/autobook/pipeline/rules.py:609-657`; `tests/test_rules.py:183-221`, and `:1129` for trade lines.
- **Claim:** the tiers apply in order, and disagreeing rules of equal priority queue the row.
  **Checked:** `src/autobook/pipeline/rules.py:722-755`; `tests/test_rules.py:233-348`.
- **Claim:** a split balances in integer cents or queues the row, including when nothing is left for the remainder.
  **Checked:** `src/autobook/pipeline/rules.py:758-783`; `tests/test_rules.py:438-507`.
- **Claim:** `auto = false` never pre-marks, and an unusable target queues the row.
  **Checked:** `src/autobook/pipeline/rules.py:698-755`; `tests/test_rules.py:708-787`.
- **Claim:** trade lines reach only the clearing account, and kNN never changes them.
  **Checked:** `src/autobook/pipeline/rules.py:786-821`; `tests/test_rules.py:1022-1157`.
- **Claim:** the conflict report finds disagreements between rules and with kNN.
  **Checked:** `src/autobook/pipeline/rules.py:842-901`; `tests/test_rules.py:533-684`, including a real leave-one-out kNN query.
- **Claim:** any fault refuses the whole file, without quoting a pattern or creditor ID.
  **Checked:** `src/autobook/pipeline/rules.py:302-514`; `tests/test_rules.py:907-1001`.
- **Claim:** a file that is not private, not a regular file, or not yours is refused before it is parsed.
  **Checked:** `src/autobook/pipeline/rules.py:276-299`; `tests/test_rules.py:1280-1315`.
- **Claim:** the miner and the engine read creditor IDs the same way.
  **Checked:** `src/autobook/pipeline/mining.py:193-200`, `src/autobook/pipeline/rules.py:563`; `tests/test_rules.py:385`.
- **Test:** `tests/test_rules.py` (new, synthetic data only). Without the change, 175 of the 228 tests in the verification run fail (all the new ones and three updated ones); with it, all pass. `nox -s gate` passes on Python 3.14; 3.11–3.13 were not run locally.

Closes #186

Fixes #42
