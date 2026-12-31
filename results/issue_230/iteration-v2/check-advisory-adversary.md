# Adversarial review: issue 230

Toolchain: I built a scratch environment and ran everything on a copy of `$PDCA_TARGET`. The six new test functions (seven cases) pass, and so does the whole suite (4168 passed, 15 deselected). There is no pre-fix red to reproduce, because the patch changes only documents and tests. C4-verify's exit 77 is therefore the expected result. I tested the guard tests by mutation instead.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1017-1019`: the patch makes G3 contradict the new definition of **Edited**. `v1.md:793` now says Edited is `yes` "too where L1 queues the row for an account typed over", and `:859` says this holds without a `shown`. G3 still says the table decides a typed-over `a` "with Edited `yes` where the edit changes them [the searches] and `no` where it changes none". Concrete case: a `pending` row with a `search` match and no `shown`, its account typed over to an asset account whose `open` names no currency. No recorded search changes, so G3 reads `no`, and the table's `create`/`no` row clears and releases the match. By `:793` it is `yes`, and the match and claim are kept. G3 needs the same clause ("or where L1 queues the row for it").

- NEEDS-HUMAN [impl] — `tests/test_fx_gate.py:2105`: half of the new rule has no guard. 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3048-3051`) and R10 (`v1.md:1592-1596`) allow the split on a row queued as a "possible FX leg" **or** with "destination currency unknown". Every new test that accepts a split starts from `_possible_fx_leg`. The only "currency unknown" row is the refused one at `:2192`. Mutation: in `_decision` (`src/autobook/pipeline/review_parser.py`), refuse any written split on a row whose recorded gate result is "destination currency unknown". All 597 tests of `test_fx_gate.py`, `test_decide.py`, `test_review_file.py` and `test_propose_classify.py` still pass. The behaviour is right today: with a deciding rule to `LOOSE`, a split into `FOOD` and `FEES` exits 0 and is approved, and a part to `M` exits 5. One test that stages that row and saves two expense parts closes the gap. The brief's criterion 5 asked only for "possible FX leg" rows, so this gap comes from the brief.

- NEEDS-HUMAN [impl] — `tests/test_fx_gate.py:2167`: nothing holds the new sentence 'A "possible FX leg" never becomes one that way' (`0005-beancount-ledger.md:3053-3054`). The candidate in this test is not `fx_offered`, so the row's ground never meets a candidate's ground. Mutation: in `_offer` (`src/autobook/pipeline/review_file.py:366-384`), return `fx_confirmation` when `fx_ground` is set and a candidate is `fx_offered`. That would refuse the split on such a row, yet all 458 tests of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` pass. Giving this test's candidate `fx_offered=True` would catch it.

## Attempted and not refuted

- **The guard tests can fail.** On the copy, each mutation the brief names turns the expected tests red:
  - `_WRITABLE` emptied: five new tests fail, a to d among them.
  - The gate call skipped: b and c fail.
  - `searches_changed` forced false: d fails, and it is the only test in the file that does.
  - `no_create` and `fx_confirmation` added to `_WRITABLE`: both cases of e fail, and nothing else in the file does.
- **Production path.** Tests a, b, c, e and the `match_held` test save through the real `decide`. Test d stops at the parser, with facts loaded by `decide.load_facts`; the brief asks for that until #299. The reviews in a, d and e are recorded by a helper, not by `review-file`, so they do not show that production sets `fx_ground` or `fx_offered`.
- **The previous round's two findings.** `match_held` now has an exception in R10 (`v1.md:1596-1600`), and it matches the code: `a` is refused, and the same split at `?` is accepted (`tests/test_fx_gate.py:2223`). L1's third result now goes to R3's recording (`v1.md:856-862`), which matches `decide` returning `typed_over` for `unshown_currency`. Only the G3 sentence above was missed.
- **Question 50.** No reference to it remains under `docs/`, `src/` or `tests/`, and chapter 5 no longer lists it.
- **C342's refusal line.** The line named for the part into the guessed account is the row line, as test b asserts and as my run showed.

<!-- pdca:leaf-complete -->
