# Adversarial review: issue 36, match-existing search and claims

**Result: attempted to refute the evidence, the search and the claim lookup; could not.** No implementation defect found. One item needs a human decision; it is about text outside this diff's scope.

## Needs a human

- NEEDS-HUMAN [human] — Merged rules still forbid what this diff builds for postings in transit, and no issue is named for aligning them. `src/autobook/pipeline/correlator.py:233-238` keeps an entry dated on or before the bookmark as a candidate if the bookmark lists it. That is settled in the brief and supported by proposal 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2904-2907`). But `AGENTS.md:342-344` says such an entry "is never a new match candidate", and its review rubric (`AGENTS.md:711-713`) lists offering one as a defect. `docs/design/architecture/14-threat-model.md:91` and proposal 0005 §8.2 itself (`:1451-1453`) say the same, and `docs/design/architecture/06-runtime-view.md:398-399` has apply require the matched entry to be "dated after the account's bookmark". Concrete case: B's 1 April credit matches A's listed 31 March entry here; if #38 implements the runtime view as written, apply queues that row. The brief calls "absent → queue" the only departure from merged text and gives #308 that wording only. Decide whether #308 also takes the in-transit exception, and whether #38 is told.

## Attempts that did not refute it

- **Red to green, re-run.** In a scratch copy with beancount 3.2.3, `tests/test_match_existing.py` gives 98 failed and 5 passed with the two source files at base, and all pass with the patch. The frozen log's 98 of 107 also counts `tests/test_skeleton.py`. The tests go through `autobook propose`, the real store and the real reader (`tests/test_match_existing.py:123-300`), not a copy of the logic.
- **Is the red leg meaningful?** Mostly not by itself: 85 of the 98 failures are only `correlator` having no `Line`, as the brief admits. So I made 28 single-point mutations of `src/autobook/pipeline/correlator.py:88-238` and `src/autobook/staging.py:440-850`: dropping either in-transit identity check, moving the bookmark's date boundary, letting holds ignore claimed candidates, narrowing the create condition, and others. The test module failed for all 28, so it does tell the correct search from a wrong one. I did not run the new tests against round 4's `correlator.py`, which is not among my inputs.
- **Identical entries, claims by hash and the bookmark's list** (`src/autobook/pipeline/correlator.py:152-193`). I compared the code with an independent brute-force model over 1,018 combinations of one to three identical entries, with and without IDs, under every claim and list. There was no wrong match and no wrong "no match". Three combinations are stricter than needed: three identical entries that all have IDs, two of them claimed by ID, the third listed by ID and the hash listed too. The code answers "ambiguous match" where one entry is provably free. That fails safe and is very unlikely, so it is not worth a round.
- **Multi-currency sources** (`src/autobook/pipeline/correlator.py:92-98`). Decided before the search is looked up, so a zero amount or a missing search raises nothing, and the line adds no claim. Found no input that gets past it.
- **`Store.claims()` and its consumer** (`src/autobook/staging.py:829-850`, `src/autobook/pipeline/decide.py:481-506`). The query returns at most one tuple per row, so a created entry cannot displace a row's match claim. The decide, staging, skeleton and import-boundary tests pass with the patch (305 in total, the new module included).
- **Cost.** 500 lines against 10,000 claims take about 0.5 s, so the per-line scan of the claims (`src/autobook/pipeline/correlator.py:127`) is not a problem at a private ledger's size.

## Not findings

- The edited or unlisted in-transit entry, and the `unverified` hold released by an edit, are real gaps. The brief leaves them to #274, #302 and #38, and the code marks them as deferred (`src/autobook/pipeline/correlator.py:138-139`, `:231-232`).
- I did not re-run the full `nox -s gate`. Its frozen log shows 3,392 tests passed and every session successful.

<!-- pdca:leaf-complete -->
