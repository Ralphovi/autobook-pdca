# Build notes — issue 140

## Change (cites are on the worktree, base 12f1bee)
- `src/autobook/pipeline/classifier.py`: new `_distinct_words(text)` (before `_clamp`) returns
  `" ".join(dict.fromkeys(text.lower().split()))`: each repeated word kept once, at its first
  position. The word is the whitespace token after lowercasing, as `char_wb` sees it.
  Applied identically at the three places that feed the analyser:
  - fitted rows, `_Partition.__init__` (`tokens = [_distinct_words(row.token) ...]`, was `:196`),
  - `exclude`'s `dropped` set, `_distances` (was `:263`),
  - the query's `Counter(self._analyse(...))`, `_distances` (was `:265`).
  `_distances` docstring updated (was `:243-255`).
- `docs/design/architecture/05-building-block-view.md` Distance paragraph (`:1149-1152` weighting
  wording only): one sentence that a repeated word counts once; "(1 + ln c)" now over the query's
  distinct words. Exact-match/`exclude` caveat (`:1162-1164`) untouched.
- `.oss-scanner/threat_model.md` kNN bullet (`:492-496`): added how distance is measured, incl. repetition.
- `tests/test_knn.py`: 5 new tests before "malformed input".

## Why this mechanism
Word-level dedupe is the only unit the brief allows. Binary TF at n-gram level (issue option 1)
would re-weight `ANANAS BANANE` / `ANANASANANAS` (repeated n-grams, no repeated word); the pins
0.617124 / 0.572761 / 0.592322 pass, showing no change for repeat-free text. Dedupe is a
text pre-step, so the vectoriser, idf, `(1+ln c)` n-gram weighting and `exclude` arithmetic are
untouched (about 12 lines of code in total). A row with no repeated word yields the same words, so
fitted vectors are the same. Whitespace runs collapse to one space, which `char_wb` already does.
Rejected: changing the normaliser (out of scope; also would change what rules match on).

## Refutation questions
- (a) Genuine red: reverted the `classifier.py` hunks and re-ran: `test_repeating_a_known_word_does_not_move_the_query_closer`
  and `test_a_repeated_word_counts_once_whatever_its_case` FAIL (N=3/5/10 distances differ from N=1; N=5 accepted at
  0.241). The pin, zero-distance and exclude tests are green both ways, by design (they guard the fix's shape).
  Restored: 56 passed in `tests/test_knn.py`; full `tests` (not live_paperless): 2913 passed, 1 skipped.
- (b) Production path: tests call `KnnIndex.build/query` through the existing `_build/_query` helpers; no stand-in.
- (c) Fixture includes the fault: the index is the brief's single `BEISPIELMARKT` row and the query is the
  actual repeated-word memo with `max_distance=0.3`; nothing curated out.

## Notes
- `exclude` test with a repeated excluded row compares against an equivalent index with the word once; it is
  a guard (green pre-fix too), since pre-fix `dropped` is a set either way.
- Gates: ran project venv pytest by path with `PYTHONPATH=src:.` (the worktree has no .venv). ruff 0.9.6
  from the pre-commit cache: `format` clean and `check` clean on my files. It reports pre-existing,
  unrelated findings in cli.py, decide.py, review_file.py and rule_accept.py (older ruff than the repo pins). mypy not
  available here; the new function is fully annotated.
- Sign-off (per brief): this changes what can be pre-marked `a`; the distance of every query with a
  repeated word moves, so `max_distance` from an earlier backtest may want re-checking (human-run).
