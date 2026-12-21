# Build notes — issue 42 / rules-file-and-precedence (iteration 2)

Base: folded base `eb0a431` (`main` plus #186). Line numbers refer to the patched tree in
`$PDCA_WORKTREE`. Nothing is committed or pushed, and there is no PR. The PR should carry
`Closes #42` and `Closes #186`.

## Iteration 2: what the carry-forward asked for, and what changed

The approach of iteration 1 was not rejected. The round-1 rebuild asked for two
implementation-level fixes. I applied `iteration-v1/patch.diff` unchanged (it applied
cleanly to `eb0a431`) and then made these two changes:

1. **The conflict report now counts disagreements with kNN** (T5, AGENTS.md:497, "The rule
   builder reports conflicts between any two tiers on historical rows").
   - `src/autobook/pipeline/rules.py:836` `conflict_report(..., knn=None)` takes a new
     keyword: `knn: Callable[[MiningRow], KnnResult | None]`. The caller supplies each
     row's kNN result, usually from a leave-one-out `KnnIndex.query(..., exclude=row)`.
     This follows the brief's rule that the cascade "takes the query's result and does not
     run the query itself" (brief :42). The report never builds or queries an index.
   - Each **accepted** prediction is compared with every matching rule through `_books_to`
     (`rules.py:870-878`). A trade rule is compared through its clearing account. A
     rejected prediction, or none, proposes nothing and is not counted.
   - `ConflictReport` (`rules.py:818`) gains `knn_rules: Mapping[str, int]` (per rule id).
     `tier_pairs` is now keyed by `ReportTier` (`rules.py:135`), which is `Tier` plus
     `"knn"`, ordered by `_REPORT_TIERS` (`rules.py:153`, helper `_tier_pair` at `:886`).
     The old `_TIERS` constant had no other user and was removed. The existing pairs keep
     their order (creditor-id < memo-pattern < trade).
   - `knn` is called only for rows that at least one rule matches. A row with no rule has
     nothing to disagree with, so this saves the query and changes no count.
   - Ch.5 *Classifier* was updated at `05-building-block-view.md:948` (the signature) and
     `:1049-1055` (the report). It no longer says "kNN is not run, so … not counted".
   - Tests: `tests/test_rules.py:578` covers synthetic accepted, agreeing, rejected and
     absent predictions, rows with a creditor rule and rows with no rule, the no-`knn`
     default, and that the repr leaks nothing. `:619` uses a **real** `KnnIndex` with
     leave-one-out queries: 5 rows, all accepted as SHOPPING, against a memo rule that
     targets LEBENSMITTEL, so 5 conflicts. `:659` covers kNN against a trade rule's
     clearing account (agrees → 0, differs → `("knn", "trade")`).
   - I chose a callable over a sequence aligned with `rows`. Alignment would make the
     caller materialise `rows` and keep two iterables in step. With a callable, the
     report still accepts any iterable.
2. **Split-vs-split and split-vs-target disagreement are pinned** (criterion (2)).
   `tests/test_rules.py:305` has three cases. Two split rules with different fixed cents
   queue `rules-disagree (one, two)`. A split rule against a single-target rule queues the
   same way. Two identical split templates agree and decide (`one`, pre-markable, postings
   checked). The last case guards against a fix that treats every split as a
   disagreement. The production line under test is unchanged:
   `rules.py:732` (`(rule.target, rule.splits)`).

## Mutants (the reviewer's and mine), re-run on this tree

- `len({rule.target for rule in deciding}) > 1` at `rules.py:732`:
  `test_a_split_rule_disagrees…[another split]` fails. It survived all 159 tests in
  iteration 1. The `[a single target]` case still passes under it, as expected, because the
  targets `None` and HAFTPFLICHT already differ. The `[another split]` case is the binding one.
- kNN comparison disabled (`if False:` in place of the accepted-prediction check at
  `rules.py:875`): all three new report tests fail.
- With the file restored, `tests/test_rules.py` passed 165 of 165.

## Earlier changes (iteration 1, carried unchanged)

| Where | What |
|---|---|
| `src/autobook/pipeline/rules.py` (new) | Schema doc `:1-77`; `load` `:258`, private-file check `:276`, TOML parse `:302`, validation `:316-511`; `Row` `:517`, `row_from_memo` `:545`, `Classification` `:584`; `classify` `:609`, destination checks `:698`, rules decision `:722`, split `:758`, trade line `:780`; `conflict_report` `:836` |
| `src/autobook/pipeline/mining.py:193-205, :241` | Public `read_creditor_id` (wraps the existing `_read_creditor_id`; no second extractor) and `is_creditor_id`; `mining_rows` uses the former |
| `src/autobook/pipeline/classifier.py:15-16, :36` | `classify` stub removed; `__all__` and docstring updated |
| `tests/test_rules.py` (new) | 165 tests, grouped by criterion (1)–(9) |
| `tests/test_skeleton.py:32` | `autobook.pipeline.rules` added to `IMPLEMENTED` |
| `tests/test_knn.py:636-655` | `__all__` set updated; stub test inverted |
| `docs/design/architecture/05-building-block-view.md:945-` | *Classifier*: schema, engine, trade lines, report |
| `docs/design/proposals/draft/0005-beancount-ledger.md:849, :979, :984-994` | States the file is TOML; YAML split example rewritten as TOML; pattern errors reported by position, id and field |
| `.oss-scanner/threat_model.md:378-` | Rules file and engine now built; what guards them |

**Where the cascade lives.** `rules.classify` replaces the stub, and `classifier.classify`
is gone. Putting the cascade in `classifier.py` would create the import cycle
`classifier → rules → mining → classifier`. Mining imports `HALF_LIFE_DAYS`, `IndexRow`,
`KnnIndex` and `index_rows`. The engine needs mining's creditor-ID reader and `MiningRow`.

## Judgement calls (unchanged from iteration 1; please check at sign-off)

1. A clearing account reached without a trade rule is queued (`clearing-account`), per
   0005 §18.1.
2. Priority in trade conflicts: only the highest-priority creditor-ID matches and
   memo-pattern matches are checked against the clearing account. A deferred finding (C5)
   asks the human to decide between this and the stricter "any match" reading, which is a
   one-line change at the `_trade_line` call in `classify` (`rules.py:641`).
3. Mined rules must carry `source` and `sign`.
4. `created-by` is optional and defaults to `"user"`.
5. A split remainder of exactly 0 yields a `0` posting and the row is decided. This is a
   deferred finding for the human. The change would be in `_split` (`rules.py:758`).
6. Several agreeing rules: `rule_id` is the first in file order. If any of them is not
   `auto` (or is in `not_auto`), the row is not pre-marked.
7. Rule position in errors counts from 1.
8. Conflict report: rule against rule counts at all priorities, and now **kNN is counted
   too** (above). The flag proposes no account, so it is not counted.
9. Creditor IDs in the file are shape-checked.

The 11 deferred findings in `deferred-findings.json` are left for the human, as the
carry-forward says. They are not build work.

## Docs left stale on purpose

Unchanged from iteration 1. `05-building-block-view.md:1286` and `:1322` lie outside the
*Classifier* section that this bundle may touch. `rule_pattern.py`'s `RulePatternError`
docstring belongs to #186's module.

## Test self-refutation

- **(a) Genuine red?** Yes. The harness's `engine/scripts/run-verify.sh`, with
  `PDCA_BUNDLE` set to this bundle and `PDCA_WORKTREE` set to the worktree, printed:
  "C4 PASS — red without the fix (168 of 221 failed), green with it". There were 0 setup
  and 0 collection errors. The 168 are all 165 tests in `test_rules.py` plus the 3 updated
  pins. The two targeted mutants above also each go red.
- **(b) Production path?** Yes. The tests call `rules.load` on real TOML files in
  `tmp_path`, then the real `rules.classify` and `rules.conflict_report`. The new kNN
  report test at `:619` drives the real `classifier.KnnIndex.build` and `query(exclude=…)`.
  The default-priority conflict case is compared with the real `mining.apply_candidates`.
  The only injection is `owner_of`, as the brief asks.
- **(c) Fixture includes the fault?** Yes. The kNN report fixtures contain accepted
  predictions that actually disagree with a matching rule, alongside agreeing, rejected
  and absent controls. The split fixture contains two split templates that actually
  differ, and both have `target = None`, which is exactly the case the mutant hid.

## Gate and hooks

`./engine/nox.sh gate` on the worktree passed every session: fmt, lint, types,
test-3.14, licences-3.14, typos and docs. Before that I ran `ruff format`, `ruff check`
and `mypy` from the nox venvs over `src` and `tests`, with no changes left and no
findings. Not run: the 3.11–3.13 matrix and the testenv image collect. All data in the
tests is invented. There is no new dependency.

Housekeeping (I removed nothing, per the harness rules):

- The mutant runs left a backup copy of `rules.py`. I moved it into the worktree's git
  dir as `pdca-rules.bak`, so it is outside the tree and outside the patch.
- A stray `git diff` copy went to `/tmp/x` by mistake. It contains only this patch, which
  is synthetic code and docs. It can be deleted.
