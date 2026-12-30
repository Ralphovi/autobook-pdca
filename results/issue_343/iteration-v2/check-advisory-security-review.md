**Attacker-reachable inputs this diff touches: none.** The patch adds or changes only files under `tests/`: no file under `src/`, no spec text, no gate or tool. The tests feed invented memos and edited review files to the existing `decide` and `review-file` code. What the patch can get wrong for security is the *record*: a protection listed as covered that no test covers, or one left uncovered without anyone seeing it.

## Findings

- NEEDS-HUMAN [human] — **Two approval guards have no test, and the list leaves both `untested`** (no live defect, so not rated; if either regressed, the result would be in the threat model's Critical or High class, a booking other than what the review showed). The 60-part limit of criterion 6 is used up (59 parts are covered only by the new file), so this is a choice of order or limit, not a missed step. Decide whether these go first in the `untested` follow-up issue, or are swapped in now.
  - **C85 and C92**, `tests/review_file_cases.py:364` and `:385`. Input: a review record whose `shown` holds an entry, or a second occurrence, that no candidate line shows (cause: a renderer bug or a damaged record, not a remote attacker). The guard is `_check_shown`, called at `src/autobook/pipeline/review_parser.py:977`. Without it, `a` binds to an entry the user never saw. Showing test: a recorded baseline with that entry in `shown.transfer` and `lines` empty, saved with `a`, expecting exit 5.
  - **C322, first part**, `tests/review_file_cases.py:1084`. Input: a destination account name with U+202E, which the review shows as U+FFFD. The guard is `_shown_as_proposed` in `may_premark`, `src/autobook/pipeline/review_file.py:444`. Without it, the row is pre-marked `a` while the column shows a name other than the staged one. Showing test: a row with every gate passed and the destination `Expenses:Zeta\u202eMarkt`, expecting `?`.
  - Evidence: in a clean scratch copy I replaced the `_check_shown` call with `pass`, and separately let U+202E through `may_premark`. Each change alone left the seven review and decide test modules green (872 passed). With both, the whole suite stayed green (4852 passed, 1 skipped).

## Checked, no finding

- **Privacy of refusals (C331).** `World.refused` (`tests/test_decide.py:197`) rejects any error text that holds the synthetic memo, name or typed account. Quoting the typed account in the refusal at `src/autobook/pipeline/review_parser.py:496` turned 4 existing tests red. The new assertion in `_refused_beside` (`tests/test_review_refusals.py:562`) compares the whole message, so the G5 refusals cannot start quoting.
- **Hostile review-file text.** The list's claims for an injected row in a memo (C319), and for a homoglyph account at `a` (C320), name tests that do exercise them: `test_a_memo_with_an_injected_row_round_trips_as_one_row` and the parser's abuse cases. The homoglyph at `?` and `s` is openly listed `untested`.
- **`TRADE_NONE`** (`tests/review_file_cases.py:92`): `decide` takes an account typed over `(none)` on a trade line. This is existing behaviour that the patch records and does not cause, and it needs the user's own typed account and `a`. The brief already sends each `defect` to the human, so it is not raised again here.
- **Subprocess in the audit test** (`collected_names`, `tests/test_review_file_cases.py:48`): a fixed argument list, no shell, this interpreter, a timeout. It collects only the repository's own tests or a `tmp_path` sample. It is test code, so the rule against Autobook starting programs does not apply.
- **Test data.** The names, accounts and amounts in the new tests are synthetic; I saw no IBAN, credential or real-looking memo.

## How this was run

The unchanged patch passes here: the audit test, the new examples and the refusal tests, 179 passed, which agrees with `gate-logs/C4-ci.log`. All runs quoted above used a private copy and virtual environment in this leaf's cwd, `scratch.VRiZ9m/`; `$PDCA_TARGET` was not changed.

An earlier attempt used `$TMPDIR` (`/tmp/claude-1000`), which turned out to be shared with other sessions; none of its results are used here. It left changes there that I did not undo:

- `/tmp/claude-1000/w`, an existing scratch tree of another session, had files overwritten with this target's versions: `src/`, `tests/`, `docs/`, `tools/`, `testenv/`, `.github/`, `.oss-scanner/`, `noxfile.py`, `pyproject.toml`, `typos.toml`, `AGENTS.md`, `README.md`, `LICENSE`. Uncommitted edits to those files there may be lost.
- `/tmp/claude-1000/v`, an existing virtual environment, gained `hypothesis` and `sortedcontainers`.
- New copies of `src/`, `tests/`, `docs/` and `pyproject.toml` lie directly in `/tmp/claude-1000`.

<!-- pdca:leaf-complete -->
