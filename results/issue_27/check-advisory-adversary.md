# Adversarial review: issue 27 / paperless-read-client (iteration 4)

The iteration-3 sign-off limits this round to two items: `RecursionError` in `_SHAPE_ERRORS` with a loopback test, and the ch.8 view-grant note. It cleared everything else and said not to reopen it. I attacked only those two items and the evidence for them.

**Result: I could not refute the fix. There are no NEEDS-HUMAN findings.**

## Refutation attempts

- **The red→green evidence holds, and the test fails for the right reason** (`src/autobook/pipeline/paperless.py:87`, `tests/test_paperless.py:960-981`). In a sandbox copy on Python 3.14, the full `tests/test_paperless.py` passes (159 passed). I then removed only `RecursionError` from `_SHAPE_ERRORS`. Exactly one test failed, `test_an_answer_nested_too_deeply_is_an_error_that_chains_to_nothing`, with the bare `RecursionError` from `json/decoder.py`. The other 158 still passed. Putting it back made the run green again. The test calls the production path: `_bills(_client(server.url))` goes through `_get` → `_decode` → `_shaped("answer", json.loads, …)` (`paperless.py:627`). The test is not tautological. It asserts `type(...) is PaperlessError` exactly, so a subclass would fail it. It checks that the message names the v10 shape, that the exception chain is empty (`:980`), and it runs `_assert_leaks_nothing`. The frozen `gate-logs/C4-verify.log:2674` also shows the test red in the reverted leg.
- **The test's precondition holds on other Pythons** (`tests/test_paperless.py:967`). The test assumes that `json.loads(b"["*200000 + b"]"*200000)` raises `RecursionError` and does not crash the interpreter. I confirmed that on Python 3.12, 3.13 and 3.14. No 3.11 interpreter was available here, and the gate's own run was `test-3.14` only (`gate-logs/C4-ci.log:104`). The CI matrix covers 3.11, and 3.11's C JSON scanner also uses `Py_EnterRecursiveCall`, so I see no reason to expect a different result. This is a note, not a refutation.
- **The error chains to nothing** (`paperless.py:233-235`). `contextlib.suppress` ends the handling of the `RecursionError`, and `PaperlessError` is raised after the `with` block, so `__context__` is None. A deep `RecursionError` unwinds to the shallow `__exit__` before suppression runs, so suppression cannot itself fail for lack of stack.
- **Nesting just below the limit does not get through later** (`paperless.py:276-319`). I passed a decodable value nested 990 deep through `_listed` (as the total, and as `tags`), `_named_rows` (as `name`) and `_history_entries` (as `actor.username`). The total became `SkipReason.UNPARSEABLE`. Every other case raised `PaperlessError` with `__context__` None. No helper recurses over a value (no `repr`, and no deep `==` against a list), so there is no second `RecursionError` outside `_shaped`.
- **Other exception types are covered** (`paperless.py:87`). These are the error types paperless's JSON can still cause:
  - invalid UTF-8 raises `UnicodeDecodeError`;
  - an oversized integer string raises `ValueError` (the int-digits limit);
  - a lone-surrogate date raises `UnicodeEncodeError`.

  All three are `ValueError` subclasses, so `_SHAPE_ERRORS` catches them. I found no path that indexes paperless data by integer position, so `IndexError` and `OverflowError` cannot arise there.
- **The ch.8 view-grant note is in the right place and matches the seed** (`docs/design/architecture/08-crosscutting-concepts.md:282-287`). It sits next to the `secret-tool store` line as the sign-off asked. It names the three types the seed grants (`testenv/seed/seed_paperless.py:203`) and the configuration error that name resolution raises (`paperless.py:503-507`). The phrase "statement types Autobook asks for by name" is loose: Autobook names `Kontoauszug` only as an allowed type for the visibility probe, and it never reads statements. But the human dictated this wording at sign-off, so I am not raising it.

The rubric's defect classes this diff touches are Privacy, Documents and Boundary. The new code adds nothing to them: no logging, no quoted values, and no new program or import.

<!-- pdca:leaf-complete -->
