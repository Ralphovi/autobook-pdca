# Build notes — issue 42 / rules-file-and-precedence (iteration 3)

Base: folded base `eb0a431` (`main` plus #186). Line numbers refer to the patched tree in
`$PDCA_WORKTREE`. Nothing is committed or pushed, and there is no PR. The PR should carry
`Closes #42` and `Closes #186`.

## Iteration 3: what the carry-forward asked for, and what changed

At sign-off the human kept the approach. They asked for one behaviour change and two
optional tests. I applied `iteration-v2/patch.diff` unchanged (it applied cleanly to
`eb0a431`) and then changed only the following.

1. **A 0-cent remainder now queues the row as `split-mismatch`.** This is required.
   - `src/autobook/pipeline/rules.py:769`. The condition in `_split` changed from
     `remainder < 0 or (remainder > 0 and not has_remainder)` to
     `remainder < 0 or (remainder > 0) != has_remainder`. A template with a remainder
     posting now needs at least one cent left over, and a template with only fixed
     postings still needs exactly zero. The remainder-only template on a 0-cent line is
     the same case (`remainder == 0` with a remainder posting), so the one line covers it.
   - The `_split` docstring (`rules.py:759-766`) states why: the line no longer looks like
     the one the template was written for (the insurer example from sign-off).
   - The `QueueCode` comment (`rules.py:140`) and ch.5 *Classifier*
     (`docs/design/architecture/05-building-block-view.md:1033-1036`) now name the
     0-cent remainder.
   - Tests, `tests/test_rules.py`:
     - The old "nothing left over" decided case (4000 fixed plus remainder on a 4000 line)
       moved to the queue test. `:465-478` adds "nothing left over" and "nothing left over
       for the third" (two fixed postings plus a remainder).
     - So that the decided test still covers a remainder at its smallest size, its slot
       became "one cent left over" (3999 fixed plus a 1-cent remainder, `:434-436`).
     - `:498` `test_a_split_with_a_remainder_fails_a_zero_cent_line` covers a
       remainder-only template and a fixed-plus-remainder template on a 0-cent line. The
       second already went negative before this change and is kept as a control.
     - The queue reason names the rule id, as criterion (3) requires.
2. **Optional test: a fixed posting of 0 cents is refused at load.** This adds `"cents
   zero"` to `BAD_RULES` (`tests/test_rules.py:828`). The loader already refused it
   (`rules.py:474`, `cents < 1`). This test pins that behaviour.
3. **Optional test: the first matching trade rule in file order is named.** This is
   `tests/test_rules.py:1049`. Two identical trade rules are tried in both file orders,
   and the first is the `rule_id` both times. It pins `rule_id=trade[0].id`
   (`rules.py:814`).

Nothing else changed. In particular, the trade-line priority behaviour stays as built, as
sign-off asked: only the highest-priority matching rules of each tier are checked against
the clearing account. The forged creditor-ID finding is left for the follow-up issue the
human named, and is not addressed here.

## Mutants run in iteration 3 (each reverted afterwards; the tree was then checked against the bundle patch)

| Mutant | Result |
|---|---|
| `_split` condition restored to the iteration-2 one (`rules.py:769`) | 3 red: `…fails_the_row[nothing left over]`, `[nothing left over for the third]`, `…fails_a_zero_cent_line[remainder only]` |
| `rule_id=trade[-1].id` (`rules.py:814`) | 2 red: both orders of `test_of_two_matching_trade_rules_…` |
| `cents < 0` in place of `cents < 1` (`rules.py:474`) | 1 red: `test_a_bad_rule_refuses_the_whole_file[cents zero]` |

After the mutants I restored both lines. `git diff` of the worktree then matched the
bundle's `patch.diff` byte for byte, and `tests/test_rules.py` passed 172 of 172.

## Earlier changes (iterations 1–2, carried unchanged)

| Where | What |
|---|---|
| `src/autobook/pipeline/rules.py` (new) | Schema docstring `:1-77`; `load`; private-file check; TOML parse; validation (`_splits` `:458`); `Row` `:517`, `row_from_memo`, `Classification`; `classify` `:609`; `_by_rules` `:722`; `_split` `:758`; `_trade_line` `:786`; `conflict_report` with the `knn` callable |
| `src/autobook/pipeline/mining.py` | Public `read_creditor_id`, which wraps the existing `_read_creditor_id` (no second extractor), and `is_creditor_id`. `mining_rows` uses the former |
| `src/autobook/pipeline/classifier.py` | `classify` stub removed; `__all__` and the docstring updated |
| `tests/test_rules.py` (new) | Now 172 tests, grouped by criterion (1)–(9) |
| `tests/test_skeleton.py` | `autobook.pipeline.rules` added to `IMPLEMENTED` |
| `tests/test_knn.py` | `__all__` set updated; stub test inverted |
| `docs/design/architecture/05-building-block-view.md` | *Classifier*: schema, engine, trade lines, report |
| `docs/design/proposals/draft/0005-beancount-ledger.md` | States that the file is TOML; the YAML split example is rewritten as TOML; pattern errors are reported by position, id and field |
| `.oss-scanner/threat_model.md` | The rules file and engine are now built, with what guards them |

**Where the cascade lives.** `rules.classify` replaces the stub, and `classifier.classify`
is gone. Putting the cascade in `classifier.py` would create the import cycle
`classifier → rules → mining → classifier`.

**Conflict report against kNN (iteration 2).** The caller supplies the results through a
`knn` callable (usually leave-one-out `KnnIndex.query`). The report never runs a query
itself. Each accepted prediction is compared with every matching rule. A trade rule is
compared by its clearing account.

## Judgement calls (please check at sign-off)

1. A clearing account reached without a trade rule is queued (`clearing-account`), per
   0005 §18.1.
2. Priority in trade conflicts: only the highest-priority matches are checked. Sign-off
   on iteration 2 accepted this.
3. Mined rules must carry `source` and `sign`.
4. `created-by` is optional and defaults to `"user"`.
5. A split remainder of exactly 0 now **queues** the row (`split-mismatch`), as sign-off
   on iteration 2 asked. Iteration 2 booked a 0-cent posting instead.
6. When several rules agree, `rule_id` is the first in file order, and one non-`auto`
   rule holds the row back. The same holds for trade rules, and is now pinned by a test.
7. A rule's position in an error message counts from 1.
8. The conflict report counts rule-against-rule disagreements at all priorities, and kNN
   is counted too. The flag proposes no account, so it is not counted.
9. Creditor IDs in the file are shape-checked.

The deferred findings in `deferred-findings.json` are left for the human. They are not
build work.

## Docs left stale on purpose

Unchanged from iteration 1. `05-building-block-view.md:1286` and `:1322` lie outside the
*Classifier* section, which is the only part of ch.5 this bundle may touch.
`rule_pattern.py`'s `RulePatternError` docstring belongs to #186's module.

## Test self-refutation

- **(a) Genuine red? Yes.** The harness's `engine/scripts/run-verify.sh` ran with
  `PDCA_BUNDLE` set to this bundle and `PDCA_WORKTREE` set to the worktree. It printed
  "C4 PASS — red without the fix (175 of 228 failed), green with it", with 0 setup and
  0 collection errors. Of the 175:
  - 172 are all of `test_rules.py`;
  - 3 are the updated pins in `test_knn.py` and `test_skeleton.py`.

  The three targeted mutants above also each go red. That includes the iteration-2
  behaviour of `_split`, which is exactly what this iteration changes.
- **(b) Production path? Yes.** The tests call the real `rules.load` on real TOML files in
  `tmp_path`, then the real `rules.classify` and `rules.conflict_report`. The new cases
  go through the same `load` → `classify` → `_by_rules` → `_split` path. The only thing
  injected is `owner_of`, as the brief asks.
- **(c) Fixture includes the fault? Yes.** The new fixtures contain the failing inputs
  themselves:
  - templates whose fixed postings use up the line exactly;
  - a remainder-only template on a 0-cent row;
  - a `cents = 0` fixed posting;
  - two trade rules that both match.

## Gate and hooks

- `ruff format` reported "69 files left unchanged", and `ruff check` reported "All checks
  passed". Both ran from the worktree's nox venvs over `src` and `tests`.
- `./engine/nox.sh gate` passed every session on the worktree: gate, fmt, lint, types,
  test-3.14, licences-3.14, typos and docs.
- After the gate, I reflowed one line of ch.5 (docs only, no code). `typos` was clean on
  that file afterwards.
- Not run: the 3.11–3.13 matrix and the testenv image collect.
- All data in the tests is invented. There is no new dependency.

Housekeeping (I removed nothing, per the harness rules): I wrote one comparison copy of
the worktree diff to `/tmp/pdca42-check.diff` by mistake. It holds only this patch
(synthetic code and docs) and can be deleted.
