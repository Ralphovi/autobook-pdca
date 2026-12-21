# Adversarial review — issue #42, iteration 3 (rules file and precedence)

The scope is this round's delta: the sign-off asked that a 0-cent remainder queue the row as `split-mismatch`, and offered two optional tests. Everything else was accepted as built at iteration 2.

## Re-running the red→green evidence

- `gate-logs/C4-verify.log`: red without the fix (175 of 228 failed), green with it. Production is absent pre-fix, so the red comes from `ModuleNotFoundError` and proves nothing about the zero-remainder change in particular. I closed that gap myself. I ran `tests/test_rules.py` on a scratch copy of `$PDCA_TARGET`, with `sklearn` stubbed because it is not installed here. The result was 171 passed. The one failure was the real-kNN leave-one-out test, which needs real `sklearn`, so it is a stub artefact. I then mutated `_split` at `src/autobook/pipeline/rules.py:769`:
  - Reverting to the iteration-2 condition (`remainder < 0 or (remainder > 0 and not has_remainder)`) fails 3 tests: "nothing left over", "nothing left over for the third", and the remainder-only case on a 0-cent line (`tests/test_rules.py:461-504`).
  - `remainder <= 0` fails 2 tests (the exact fixed-only sum).
  - Dropping the `remainder < 0` arm fails 1 test.
  - Forcing kNN `pre_markable=True` fails 1 test.

  All four mutants are caught, so the new tests do separate iteration 2 from iteration 3.
- `gate-logs/C4-ci.log:127-134`: every nox session succeeded. The only skip is the GnuCash-era `tests/book/test_testenv_book.py:20`, which has nothing to do with this change.

## Attacks on the fix

- `src/autobook/pipeline/rules.py:767-770`: I tried to make a split posting come out at 0 cents. I could not:
  - A fixed posting must be at least 1 cent at load (`rules.py:474`), which is pinned by the "cents zero" case at `tests/test_rules.py:828`.
  - A 0 remainder with a remainder posting present queues.
  - A remainder-only template on a 0-cent line queues.
  - A fixed-only template on a 0-cent line has `remainder < 0`, so it queues.

  The postings still add up to exactly zero (`rules.py:772-783`), and every split destination still goes through `_unusable` (`rules.py:745-748`). **Could not refute.**
- Both optional tests asked for at sign-off are present: a 0-cent fixed posting is refused at load (`tests/test_rules.py:828`), and of two matching trade rules the first in file order is named (`tests/test_rules.py:1049`).
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rules.py:737-755` with `rules.py:539`: the sign-off's reason for the change ("a 0-cent posting … something may have changed") stops at splits. `Row` accepts `amount_cents = 0`. My probe of a creditor-ID rule with a single `target` on a 0-cent line got `method='rule'` and `pre_markable=True`, with no queue reason. So a target rule on a 0-cent line proposes, and may pre-mark, a transaction whose two postings are both 0 cents. Under the same template family, a remainder-only split on that same line now queues. An accepted kNN result takes the same path (`rules.py:651-655`). This is not a defect against the brief, which says nothing about 0-cent lines. A human should decide whether 0-cent lines belong to the engine (queue them), to admission or disposition, or are fine to book. It is not build work until that is decided.

## Docs

- `docs/design/proposals/draft/0005-beancount-ledger.md:994-996` still says only "a computed split must sum exactly … a mismatch fails the row". It does not mention the new 0-cent-remainder queue. The living architecture doc does: ch.5 `docs/design/architecture/05-building-block-view.md:1034-1035`, and so does the module docstring at `rules.py:762-765`. The docs-currency rule is met. One optional sentence in 0005 §6.1 would keep the draft design in step. This is a nit, not a blocker, and I am not raising it as NEEDS-HUMAN.

## Verdict

I tried to refute four things:
- the red→green evidence (now checked against mutants);
- the zero-remainder boundary, including fixed-only, remainder-only and 0-cent lines;
- the posting sum and sign;
- the destination checks on splits.

I could not refute any of them. The one open question is the [human] scope call above: a 0-cent line with a single-target rule or a kNN result is still pre-markable.
<!-- pdca:leaf-complete -->
