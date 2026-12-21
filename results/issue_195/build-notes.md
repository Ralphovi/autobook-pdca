# Build notes — issue 195, review-file hand-back privacy check (iteration 3)

Base: the wave's folded base, `642945d` (child-1 / #194 applied). Line numbers below are
on base + `patch.diff` unless marked "base:".

Iteration 3 keeps iteration 2's production code, docs and scanner threat model
unchanged, byte for byte. The patch applies iteration 2's `patch.diff` and changes only
`tests/test_review_file_privacy.py`. That is the one file the round-2 finding (T5) is
about. Design rationale is in `iteration-v1/build-notes.md` and
`iteration-v2/build-notes.md`.

## Read first

1. **C4-verify still cannot run on this base. This is a harness defect, not this patch,
   and it is unchanged since iteration 1.** `engine/scripts/run-verify.sh:209` runs
   pytest with `-m "not applier and not live_paperless"`. Autobook registers only
   `live_paperless` and runs with `--strict-markers` (`pyproject.toml:158-161`), so
   pytest exits 4 (`Unknown marker(s) in '-m' expression: applier`) before it collects
   anything (`iteration-v2/gate-logs/C4-verify.log:11`). The engine is outside my write
   roots. To fix it, drop `applier` from the expressions at `run-verify.sh:209` and `:215`,
   or have Autobook register the marker (out of this PR's scope). I ran both legs through
   the project runner (`./engine/nox.sh test-3.14 -- <files>`). The results are below.
2. **For the PR body:** no writer lock sits between step A and step B (#38). 0005 §12
   runs step B under that lock. Nothing serialises the two steps against another
   `decide`. Both threat models say this.

## Carry-forward finding (T5, round 2) and what changed

**Finding.** The `refused()` helper replaced the parser entry `read_review_id` with
`pytest.fail(...)`. On the pre-fix CLI, every refusal case that reached the parser
(owner, file-system type, and so on) was stopped there. The exit-code and staging
assertions never ran, so the red run did not show what the old CLI actually did with
the file.

**Change** (all in `tests/test_review_file_privacy.py`):

| Where | Before | Now |
|---|---|---|
| `Handed.refused`, `:82-110` | The parser was a `pytest.fail` stub that aborted `decide`. | The real `read_review_id` is wrapped by a spy (`watched`, `:94-96`), which records each call and then calls the real parser. `decide` runs to its end. One assertion then compares `{exit, staging unchanged, times parsed}` with `{5, True, 0}` (`:101-106`). The reason, `nothing was recorded` and no-secret assertions follow unchanged. |
| `test_a_fifo_is_refused_without_blocking`, `:286-320` | The pre-fix `open()` blocked on the FIFO until the 20 s alarm, and the alarm's `pytest.fail` ended the test. That was also an abort. | This uses the brief's other option, a **non-blocking writer**. A thread (`feed`, `:291-310`) polls `os.open(O_WRONLY \| O_NONBLOCK)` until a reader exists (`ENXIO` until then), writes the approving review, and closes. So a `decide` that opens the FIFO receives the review and runs to its end. A `decide` that refuses it unopened returns, and the thread stops on the `done` event (`:317-320`). The alarm stays as a last guard only. |
| `test_anything_but_a_regular_file_is_refused_unopened`, `:323-336` | An `assert` inside the `os.open` wrapper raised from within `decide`. | The wrapper records each path it is asked to open (`opening`, `:330-332`). After `refused()` returns, the test asserts the path is not among them (`:336`). |

I checked the non-blocking-writer behaviour before using it. A plain
`open(fifo, "rb")` with a polling `O_WRONLY|O_NONBLOCK` writer returned the written
bytes after about 10 ms (scratch run in the worktree's gitignored `.nox/`).

`real: Callable[[bytes], str]` (`:91`) is annotated because `importlib.import_module`
returns `Any`, and mypy's `no-any-return` rejected the spy without the annotation (the
`types` session).

### Alternatives considered

- **Spy on `decide.decide` or `staging.open_current` instead of the parser entry.** Not
  better. `read_review_id` is the first thing `_decided` does with the bytes
  (`src/autobook/cli.py:503`). A spy there is the earliest point that shows "the refused
  file was parsed", and it now observes without stopping anything.
- **Keep the stub, but have it raise an exception `decide` maps to an exit code.** That
  still changes the old CLI's path, and the reviewer asked for the old CLI to finish.
  Rejected.
- **FIFO with only the alarm guard.** This is allowed by the brief. But the pre-fix leg
  would still end in an abort from the signal handler, which is the pattern T5 objects
  to. With the writer, the old CLI finishes, so the red run shows what the old CLI did.
  The cost is about 25 lines (`:288-320`).

## Refuting the tests

**(a) Genuine red? Yes.** I saved `git diff --cached -- src/` and applied it in reverse
(`git apply -R --index`), which is the same production-only split C4 uses. Then I ran
`./engine/nox.sh test-3.14 -- tests/test_review_file_privacy.py tests/test_decide.py tests/test_skeleton.py`.
Result: **50 failed, 121 passed**. With the fix re-applied: **171 passed**.

- The owner case, the 7 refused types, type-lookup-raises, the 3 `lstat` errors, the 3
  ACL cases, the NFSv4 ACL, the symlink and the **FIFO**: each now fails on what `decide`
  did, as one ordinary assertion:
  `{'exit': 0, 'staging unchanged': False, 'times parsed': 1} != {'exit': 5, 'staging unchanged': True, 'times parsed': 0}`.
  This was checked for the owner, FIFO and nfs4 cases with `--tb=short`. All 17 of these
  hit the same assertion (`test_review_file_privacy.py:102`). None ends in
  `pytest.fail`, a `ModuleNotFoundError` or a hang. The FIFO case finished pre-fix: the
  old plain read got the review through the FIFO and recorded it.
- The directory and device cases also finish. Pre-fix they exit 2 ("Is a directory") or
  exit 5 with a parse error ("no `# autobook-review` header"), and they fail on the same
  assertion.
- Modes ×8, unknown ACL form, ACL read error ×2, open denied, placement ×2 and the
  decide-swap case fail on `decide`'s exit or message.
- The module-level cases fail on the missing module. These are the lstat→open race ×2,
  the `check`/`read` swaps ×9, owner-changed, the two-steps sanity case and the `/proc`
  type lookup. The brief places them at module level (*Scope*), so this is expected.
  `test_skeleton` fails too, because `handback` is listed as implemented.

In iteration 1 I disabled each check separately, and the tests caught all 17
mutations (`iteration-v1/build-notes.md`). Iteration 3 does not change the production
code.

**(b) Production path? Yes.** The tests call `autobook.cli.main(["decide", …])` against
a real configuration, ledger and staging store, or they call the real `handback.check`
(`src/autobook/pipeline/handback.py:99`) and `handback.read` (`:128`). The parser is now
only **observed**: the spy calls the real `read_review_id`. Only these are injected,
because a test cannot create them for real: the owner and type lookups (`:75`, `:80`),
the `ENOTSUP`/`EIO` xattr errors, the NFSv4 attribute name, a denied `open`, and the
`lstat` errors.

**(c) Fixture includes the fault? Yes.** Each refused file really has its fault: real
modes, a real POSIX ACL xattr with mask 0 (the mode stays `0600`, and the test asserts
this), a real symlink, a real FIFO now carrying a real approving review, a directory,
`/dev/null`, and a real rename or rewrite between the two steps. Every file holds an
approving review over a staged row. A `decide` that believes the file records it, and
the pre-fix run shows that it does.

## Commit-readiness

On the final tree, `./engine/nox.sh gate` passed fmt, lint ("All checks passed"),
types, tests (**2392 passed**, 15 deselected, Python 3.14), licences, typos and docs.
The target's pre-commit hooks (`.pre-commit-config.yaml`) are a machine-local-file
guard (no such file is in the patch) and gitleaks. `gitleaks stdin` over the staged diff
reported "no leaks found". There is no new dependency. Nothing was committed or pushed.
The scratch files are in the worktree's gitignored `.nox/scratch195/` and are not part
of `patch.diff`.

## Residuals (unchanged)

- A same-length edit within the timestamp granularity passes the second check. 0005 §12
  states this limit.
- Ownership of the directories on the path is the driver's job.
- Without `/proc`, every file is refused (fail closed).
