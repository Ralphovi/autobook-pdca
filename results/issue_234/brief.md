# Brief — issue 234 / mistyped-path-is-usage-error

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `eaa33ba`.

- **Slug:** mistyped-path-is-usage-error
- **Defect:** `autobook decide --from PATH` exits 2 (usage) only when the last component of the path is missing. A path that cannot name a file for another reason exits 5, "the review file is refused: it cannot be checked", as if a file existed and were not private. `handback.check` re-raises only `FileNotFoundError` from its first `lstat` and turns every other `OSError` into `RefusedError` (`src/autobook/pipeline/handback.py:107-112`). `rules accept --from PATH` goes through the same check and has the same defect (`src/autobook/cli.py:578-589`). Reproduced on 2026-12-22 for both commands: `missing` gives 2, `f/x` (where `f` is a regular file) gives 5 with "Not a directory", and a 300-character name gives 5 with "File name too long". It fails safe, since nothing is parsed or recorded, but a driver that reads exit 5 as "your review file is not private" reports the wrong thing.
- **Success criterion:** Tests appended to `tests/test_review_file_privacy.py` show each of the following with real paths, not an injected errno, unless stated:
  1. `decide --from <regular file>/x` (`ENOTDIR`) exits 2. Standard error starts with `error: cannot read the review file: ` and does not contain "refused". The store is byte-identical.
  2. The same for a last component longer than the file system allows (`ENAMETOOLONG`).
  3. The same for a missing file (`ENOENT`). This is a guard: it is green before and after.
  4. `rules accept --from` exits 2 for the paths of cases 1 and 2, with `error: cannot read the candidate file: `.
  5. Every other `lstat` error is still a refusal with exit 5. The existing `test_a_file_lstat_cannot_inspect_is_refused` (`:378`, `EACCES`, `EIO`, `ELOOP`) passes unchanged.
  6. In the second step (`handback.read`), a path that has become `ENOENT` or `ENOTDIR` since the check still raises `RefusedError`, "it cannot be checked again". The existing `_removed` entry of `CHANGES` (`:495-505`) covers `ENOENT`; add an entry there whose parent directory was renamed away and replaced by a regular file. That level is enough: that `decide` turns a `RefusedError` of the second step into exit 5 is already pinned by `test_decide_refuses_a_file_replaced_while_it_loads_the_ledger` (`:540`).
- **Falsifiability:** Cases 1, 2 and 4 go red on the host under C4-verify (plain pytest, no Docker): with the production hunks reverted the commands return 5, as reproduced above. Cases 3, 5 and 6 are guards and stay green in both legs. The new tests need no name the patch adds, so the module still imports on the red leg.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 235, 236
- **Ordering note:** #235 edits the same module and the same test file. #236 edits `cli.py` and ch.5, which this one touches too. Bundle 234 has the lowest id, so it builds first.
- **Surfaces:** code
- **Difficulty:** low
- **Scope:** What the first `lstat` of the hand-back check reports as "nothing was handed back" (`ENOENT`, `ENOTDIR`, `ENAMETOOLONG`), and that both callers give it exit 2. In the same PR, the statements that stop being true: the docstring of `handback.check` (`handback.py:101-106`), ch.5 `docs/design/architecture/05-building-block-view.md:1476-1478` ("or a `FILE` that `lstat` does not find") and `:1494-1495` ("A check that cannot be made refuses"), `.oss-scanner/threat_model.md:597-600` (both "an `lstat`, … that fails" and "only a path with no file at all is exit 2") and the comment above `test_a_file_lstat_cannot_inspect_is_refused`. / out of scope: the refusal messages themselves (#235), the list of accepted file systems (#237), any errno other than the three (`ELOOP` stays a refusal), errors of the open or of the second step, and any exit-code renumbering.
- **Repro instruction:** With an existing private regular file `f`: `autobook decide --from f/x; echo $?` prints 5 today and must print 2. The same for `autobook rules accept --from f/x --coa f`, and for a name of 300 characters.
- **External dependencies:** none
- **Test file:** tests/test_review_file_privacy.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The two callers to keep in step are `src/autobook/cli.py:503-513` (`_decide`) and `:578-589` (`_rules_accept`); each prints `exc.strerror` and no path, and that stays so. `tests/test_rules_accept.py:907-908` pins the candidate-file message for a missing file.
- **Prior-art check (triage cycles):** Searched by path (`handback.py`, `cli.py`, `tests/test_review_file_privacy.py`): the check came with #195 (`dc9409b`) and `rules accept` reused it with #246 (`6a14f42`). No later change to the first `lstat`. The repository has no open and no closed-unmerged PR.
- **Disposition hint:** likely-fix

## Notes for Do

- Why: exit 5 says something about a file that was handed back, and with these three errors there is none. This is the reason, not the rule. In the docstring, ch.5 and the threat model name the three errors (`ENOENT`, `ENOTDIR`, `ENAMETOOLONG`). Do not write "a path that cannot name a file is a usage error": a path through a looping directory link cannot name one either, and it stays exit 5.
- These sentences speak of a file that is there, stay true and need no edit: the module docstring (`handback.py:14`), ch.5 `:1364-1365`, ch.8 `08-crosscutting-concepts.md:197-198`, ch.14 `14-threat-model.md:259`.
- `ELOOP` from the first `lstat` could also be read as a typo, but the issue keeps it as a refusal and an existing test pins it.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Plan-review response

Plan-review response: all three findings accepted. (1) Scope now lists ch.5 `:1494-1495` and the first half of the threat-model sentence; `handback.py:14` was checked and stays true, as Notes say. (2) Criterion 6 now asks for a `CHANGES` entry on `RefusedError`, not an exit code; the entry was tried on `eaa33ba` and passes there, so it is a guard as stated. (3) The general rule in Notes is replaced by the three named errors.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Keep usage classification tied to the initial lookup — a fault-injected descriptor close `EIO` now returns 2 from `rules accept` after the file was read (`src/autobook/cli.py:581`, `src/autobook/cli.py:588`, `src/autobook/pipeline/handback.py:77`).. Deferred, not addressed here: 4 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
