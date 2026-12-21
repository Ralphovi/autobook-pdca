# Build notes — issue 42 / rules-file-and-precedence

Base: folded base `eb0a431` (`main` plus #186). Line numbers are the patched tree.
Not committed or pushed, no PR. The PR should carry `Closes #42` and `Closes #186`.

## What changed

| Where | What |
|---|---|
| `src/autobook/pipeline/rules.py` (new) | Schema doc `:1-76`; `load` `:254`, private-file check `:272`, TOML parse `:298`, per-rule validation `:312-507`; `Row` `:513`, `row_from_memo` `:541`, `Classification` `:580`; `classify` `:605`, destination checks `:694`, rules decision `:718`, split `:754`, trade line `:776`; `conflict_report` `:830` |
| `src/autobook/pipeline/mining.py:193-205, :241` | Public `read_creditor_id` (wraps the existing `_read_creditor_id`, no second extractor) and `is_creditor_id`; `mining_rows` uses the former |
| `src/autobook/pipeline/classifier.py:15-16, :36` | `classify` stub removed, `__all__` and docstring updated |
| `tests/test_rules.py` (new) | 159 tests, grouped by criterion (1)–(9) |
| `tests/test_skeleton.py:32` | `autobook.pipeline.rules` added to `IMPLEMENTED` |
| `tests/test_knn.py:636-655` | `__all__` set updated; stub test inverted |
| `docs/design/architecture/05-building-block-view.md:945-` | *Classifier*: schema, engine, trade lines, report |
| `docs/design/proposals/draft/0005-beancount-ledger.md:849, :979, :984-994` | File is TOML; YAML split example rewritten; pattern errors reported at position/id/field |
| `.oss-scanner/threat_model.md:378-` | Rules file and engine now built; what guards them |

## Where the cascade lives

`rules.classify` replaces the stub; `classifier.classify` is gone. Putting the cascade in
`classifier.py` would make `classifier → rules → mining → classifier` (mining imports
`HALF_LIFE_DAYS`, `IndexRow`, `KnnIndex`, `index_rows`; the engine needs mining's
creditor-ID reader and `MiningRow`). Breaking that means moving the extractor block
(about 90 lines of `mining.py`, tags through `creditor_id_refusal`) into a new module,
repointing `trial.py`'s use, and putting `conflict_report` somewhere that may import
mining. It also keeps the kNN module free of any split type.

## Judgement calls — please check at sign-off

1. **Clearing account without a trade rule is queued** (`clearing-account`). Not in the
   brief's criteria; it is 0005 §18.1 "the clearing account is reached only through a trade
   rule", and the brief says 0005 wins. Only *active* clearing accounts are known to the
   engine; retired ones are S1 (#127). It only ever queues more.
2. **Priority in trade conflicts.** "Would decide the line otherwise" is read per tier with
   priority applied: the highest-priority creditor-ID matches and the highest-priority
   ordinary memo matches are checked. A trade rule's own priority never suppresses them.
   So a lower-priority ordinary rule that a higher one (naming the clearing account)
   shadows does not queue the line. The stricter reading (any match at all) is a one-line
   change at the `_trade_line` call (`creditor + memo` → all non-trade matches).
3. **Mined rules must carry `source` and `sign`** (the human decision "mined rules always
   carry both", enforced at load). `mined_cutoff` and `held_out` stay optional.
4. **`created-by` is optional, default `"user"`**: the brief's own example omits it.
5. **A split remainder of exactly 0** yields a `0` posting and the row is decided: it sums
   exactly, and only a *negative* remainder is named as a failure. If a zero posting should
   queue instead, change `remainder < 0` in `_split`.
6. **Several agreeing rules**: `rule_id` is the first in file order; one of them without
   `auto` (or in `not_auto`) stops pre-marking.
7. **Rule position in errors counts from 1** (as `config.py` does). `ambiguity_flags[i]`
   comes from #186's module and counts from 0.
8. **Conflict report** counts rule against rule (trade included), all priorities. kNN is
   not run (the brief's signature is rows plus rules), and the flag proposes no account.
   0002 §5.1 says "any two tiers"; a kNN column would belong to the rule builder.
9. Creditor IDs in the file are shape-checked: one that the extractor could never yield
   would be a silently dead rule.

## Docs left stale on purpose

The brief limits this bundle to ch.5's *Classifier* section (so the fold with #32 stays
clean). Two sentences outside it are now out of date and want a follow-up:

- `05-building-block-view.md:1286` — "the rules file and the rule engine (#42) … are not
  built".
- `05-building-block-view.md:1322` — flags "are caller-supplied until the rules file (#42)"
  (still true of the miner's API, but the file now exists).

Also `rule_pattern.py`'s `RulePatternError` docstring says "the caller adds the file and
line"; the caller adds position, id and field. Not touched (#186's module). Ch.6 §6.3 still
words trade lines differently from 0005, as the brief notes.

## Test self-refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: production hunks reverted →
  162 of 215 failed (all 159 in `test_rules.py` plus the 3 updated pins), 0 collection or
  setup errors; applied → 215 passed.
  I also broke single guards in place: flag not gating tier 4 (2 fail), flag not gating
  kNN (1), priority ignored (1), `not_auto` ignored (4), split sum unchecked (1), trade
  flag ignored (2), file mode unchecked (5).
- **(b) Production path?** Yes. Tests call `rules.load` on real files written to
  `tmp_path`, then `rules.classify` / `conflict_report`; the default-priority conflict case
  is compared against the real `mining.apply_candidates`; the creditor-ID case goes through
  the real normaliser and extractor. No mocks; the only injection is `owner_of` (the brief
  asks for it, as a test cannot chown).
- **(c) Fixture includes the fault?** Yes: flagged tokens with a matching rule *and* an
  accepting kNN result (with unflagged controls), actually disagreeing rules, splits a
  cent short and over, a real `0644` file, directory and FIFO (the content is invalid TOML,
  so a parse before the check would show), a creditor ID planted after `SVWZ+`, a TOML
  error whose tomllib message quotes the creditor ID.

## Gate

`./engine/nox.sh gate` on the worktree: fmt, lint, mypy strict, 2128 passed / 1 skipped
(GnuCash bindings absent, pre-existing) / 15 deselected, licences, typos, docs — all green
on Python 3.14. Not run: the 3.11–3.13 matrix and the testenv image collect.
All data in the tests is invented. No new dependency (`tomllib`).
