# Build notes — issue 140 (iteration 2)

Base: `origin/main` 12f1bee. Line cites are on the patched worktree unless marked "was".

## Change
- `src/autobook/pipeline/classifier.py`
  - `:281-289` new `_distinct_words(text)`: `" ".join(dict.fromkeys(text.lower().split()))`.
    It keeps each repeated word once, at its first position. A word is the whitespace token
    after lowercasing, which is how `char_wb` splits (`TfidfVectorizer(analyzer="char_wb", …)`,
    `:204-206`). `char_wb` never builds an n-gram across two words.
  - `:196` fitted rows: `tokens = [_distinct_words(row.token) for row in rows]` (was `[row.token …]`).
  - `:268` query: `Counter(self._analyse(_distinct_words(token)))` (was `:265`).
  - `_distances` docstring `:243-260` (was `:243-255`) now describes the word rule, and says
    why `exclude` needs no change.
- `docs/design/architecture/05-building-block-view.md` Distance paragraph: only the weighting
  wording (`:1149-1152`) changed, plus one sentence on a repeated word. The exact-match/`exclude`
  caveat is untouched.
- `.oss-scanner/threat_model.md` kNN bullet (`:497-502`, added after the bullet's `:492-496`): how distance is measured,
  including repetition.
- `tests/test_knn.py:602-693`: the #140 block.

## What changed vs iteration 1 (carry-forward)
1. **The fitted-side hunk is now pinned.** Iteration 1's only row-side test used
   `BEISPIELMARKT BEISPIELMARKT`. Its row vector is a uniform scaling of the query's, so the
   distance is 0 with or without the hunk. New tests:
   - `test_an_indexed_token_that_repeats_a_word_is_measured_like_the_query` (`:650-666`),
     parametrised over `NEUERLADEN BEISPIELMARKT BEISPIELMARKT` (a mixed repeat) and
     `ANANAS ANANAS` (a repeat with in-word n-gram repeats). Each row is queried with its own
     token at `max_distance=0` and must give `0.0` and no failed gates.
   - `test_repeating_a_word_in_an_indexed_token_does_not_move_it_closer` (`:669-680`):
     row-side invariance. The row `NEUERLADEN` + `BEISPIELMARKT`×5 against `NEUERLADEN BEISPIELMARKT`
     gives 0. For two other queries, its distances equal those of the row
     `NEUERLADEN BEISPIELMARKT` (`abs=1e-12`).
   - Mutant: I reverted only `:196`, re-ran `tests/test_knn.py`, and got **3 failed** (both
     parametrised cases at 0.02888 / 0.00220, plus the row-invariance test at 0.0763).
     Query-only mutant (reverted only `:268`): 4 failed.
2. **The `exclude` hunk was removed rather than left unpinned.** Iteration 1 changed
   `dropped = set(self._analyse(_distinct_words(exclude.token)))`. That is an *equivalent
   mutant*: `dropped` is a **set** of n-grams. The analyser lowercases and splits on whitespace,
   so dropping a duplicate word cannot change the set. The fitted `df` counts presence too, and
   presence is also unchanged by deduplication. I proved this by reverting that hunk alone: all
   59 tests stayed green. No test can tell the two apart, so the line was dead weight that would
   draw the same "unpinned hunk" finding again. The brief asks that the treatment be applied
   "identically … to exclude's dropped set, so that an identical token stays at distance 0".
   Its *effect* is identical with no code. The docstring (`:257-259`) says so, and
   `test_exclude_counts_a_repeated_word_of_the_excluded_row_once` (`:683-693`) pins that
   `exclude` of a repeated-word row matches `exclude` of the same row with the word once.
   Cost of keeping it instead: one line (`:265`) that no mutant can detect.
3. **Threat-model sentence no longer over-claims** (a deferred adversary finding, which needed
   only a wording fix). It now says that a near-duplicate word (suffix, attached punctuation)
   is a different word and still counts. Only exact repeats are collapsed. This is the brief's
   fixed unit. Whether near-duplicates need more is still a deferred human question.

## Why this mechanism (unchanged from iteration 1)
Word-level deduplication is the only unit the brief allows. N-gram binary TF would re-weight
`ANANAS BANANE` / `ANANASANANAS`. The pins 0.592322 / 0.617124 / 0.572761 hold, which shows
that text with no repeated word is unchanged. Deduplication is a text pre-step, so the
vectoriser, idf, the `(1 + ln c)` n-gram weighting and the `exclude` arithmetic are untouched.
The normaliser was not changed (out of scope, and changing it would change what rules match on).

## Refutation questions
- **(a) Genuine red? Yes.** The project runner (`engine/scripts/run-verify.sh`, with
  `PDCA_BUNDLE` pointed at my output dir) reverted the production hunks and got
  `3 of 59 failed`: the N-sweep (N=3 gives 0.3163 against 0.5923; N=5 is accepted), the
  mixed-case repeat, and the row-side invariance test. With the fix: 59 passed, C4 PASS. The
  single-hunk mutants above are also red (fitted only: 3, query only: 4). The pins, the
  exact-zero-for-`BEISPIELMARKT BEISPIELMARKT` test and the `exclude` test are green both
  ways, by design. They guard the fix's shape.
- **(b) Production path? Yes.** Every test goes through `KnnIndex.build` / `.query` via the
  existing `_build` / `_query` helpers (`tests/test_knn.py:83-95`). There is no stand-in.
- **(c) Fixture includes the fault? Yes.** The brief's single `BEISPIELMARKT` row at
  `max_distance=0.3` with the real repeated-word memo. For the row side, rows that actually
  carry repeated words, including one with in-word repeated n-grams.

## Gates and commit-readiness
- `./engine/nox.sh gate` on the worktree: fmt, lint, types (mypy, 81 files), test-3.14
  (2919 passed), licences, typos and docs all succeeded. This needed PyPI reachable for nox's
  build backend.
- The target's pre-commit hooks are the secret guard only (forbidden local files, gitleaks).
  The diff touches none of those paths and adds no secrets.
- Runner note: `run-verify.sh` writes a dependency-stamp lock next to the instance `.venv`,
  which is read-only to me. I pointed `PDCA_DEPS_STAMP` at a copy of the same stamp in the
  worktree's git dir, so no install ran. The real Check run is unaffected.

## For sign-off (per brief)
This changes what can be pre-marked `a`. The distance of every query or indexed row that
contains a repeated word moves, so a `max_distance` calibrated by an earlier backtest may need
re-checking (human-run, on real history). Near-duplicate dilution (`BEISPIELMARKTA`, …)
remains possible by design of the unit. It is listed in the deferred findings.
