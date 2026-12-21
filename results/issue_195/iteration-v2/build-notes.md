# Build notes — issue 195, review-file hand-back privacy check (iteration 2)

Base: the wave's folded base, `642945d` (child-1 / #194 applied). Line numbers below are
on base + `patch.diff` unless marked "base:".

This iteration keeps iteration 1's design (`iteration-v1/build-notes.md`: the two-step
module, `/proc` type lookup instead of `ctypes`, descriptor kept above 2). It changes
what the four carry-forward findings asked for, and nothing else.

## Read first

1. **C4-verify still cannot run on this base. That is a harness defect, not this patch.**
   `engine/scripts/run-verify.sh:209` runs pytest with
   `-m "not applier and not live_paperless"`. Autobook registers only `live_paperless`
   (`pyproject.toml:159-161`) and runs with `--strict-markers` (`:158`), so pytest exits 4
   (`Unknown marker(s) in '-m' expression: applier`) before collecting anything. The
   iteration-1 log shows this (`iteration-v1/gate-logs/C4-verify.log:10`). It affects
   every bundle on this base, and the engine is outside my write roots. Fix for the
   human: drop `applier` from the expression at `run-verify.sh:209` and `:215`, or have
   Autobook register the marker. I ran both legs through the project runner
   (`./engine/nox.sh test-3.14 -- <files>`) instead; results are below.
2. **For the PR body:** there is no writer lock between step A and step B (#38). 0005 §12
   runs step B under it. Child-1's read is outside the staging transaction, so nothing
   serialises the two steps against another `decide`. The scanner threat model now says
   this too.

## Carry-forward findings and what changed

| Finding | Change |
|---|---|
| **C4** — four ACL fixtures got `EINVAL` on a sandbox that maps only UID/GID 1000 | `_named_acl` now names the running user's own UID/GID (`tests/test_review_file_privacy.py:128-147`, the ID at `:133`). The kernel accepts a named entry for any *mapped* ID. A named entry for the owner's own ID is still a named entry beyond the three base ones, so the check must refuse it and does. The fixture still writes a real `system.posix_acl_access` with mask 0, and the mode stays `0600` (the test asserts this). The marker-expression half is the harness defect above. |
| **C5** — `lstat` EIO/EACCES gave exit 2 | `handback.check` now catches the `lstat` error (`src/autobook/pipeline/handback.py:105-110`). Only `FileNotFoundError` (no file there, child-1's `test_a_file_that_cannot_be_read_is_a_usage_error`, `tests/test_decide.py:1670`) propagates as exit 2. Every other error (EACCES, EIO, ELOOP, ENAMETOOLONG, …) is `RefusedError("it cannot be checked: …")`, which is exit 5. `cli.py:455` now catches only `FileNotFoundError`. New test: `test_a_file_lstat_cannot_inspect_is_refused[EACCES/EIO/ELOOP]` (`tests/test_review_file_privacy.py:327-343`). |
| **T2** — scanner threat model still said "designed only; read plainly" | `.oss-scanner/threat_model.md:446-460` is rewritten in the present tense. It covers `lstat`/regular file, `O_NOFOLLOW \| O_NONBLOCK`, owner, `& 0o077`, POSIX and NFSv4 ACL, the accepted types, the re-check after the read, the "cannot be checked" refusals (exit 5) against no-file (exit 2), the test file, and the #38 lock gap. The *Known gaps* bullet at `:918-919` already reads correctly and is unchanged. |
| **T5** — owner and type refusal cases hit `ModuleNotFoundError` pre-fix | New helper `_inject` (`tests/test_review_file_privacy.py:107-120`). If the module is there, it patches the lookup, and a renamed lookup fails loudly (`monkeypatch.setattr` with `raising=True`). If the module itself is missing (checked with `exc.name`, so any other import error still raises), it injects nothing. `decide` then runs its old plain read and the test fails on `decide`'s behaviour. It is used by the owner case, the seven refused types, the type-lookup-raises case and the accepted-type cases. Module-level tests (the swap cases, `check`→`read`) still import the module directly, as the brief's *Scope* specifies. |

### Alternatives considered for T5

- **Patch `os.getuid` instead of `owner_of`.** This exists pre-fix, but it drops the
  brief's named seam ("owner and type lookups go through a narrow injectable seam").
  Staging's own `_check_private` would also see the fake UID, so pre-fix the test would
  pass on staging's exit 2 path instead of the hand-back check. Rejected.
- **Put the seams in an existing module.** There is no file-system-type lookup anywhere
  pre-fix, so any home for one would be new code. Rejected.

## Unchanged from iteration 1 (summary)

- `src/autobook/pipeline/handback.py` (new): `check` :99, `read` :128, `owner_of` :75,
  `filesystem_type` :80, `_checked` :169, `_has_acl` :184.
- `src/autobook/cli.py:448-458`: step A is the first statement of `_decide`. Base: the
  plain read at :458-463, which `handback.read` at `cli.py:474-478` replaces. Exit 5 is
  child-1's `_EXIT_REVIEW_FILE` (`cli.py:71`) through `_fail`.
- `tests/test_decide.py:163`: child-1's fixture saves the file `0600`. No assertion
  changed.
- `tests/test_skeleton.py:28`: `handback` is listed as implemented.
- Docs: `14-threat-model.md:179-184` (extended, not flipped; the `[OPEN]` bullet is
  untouched); ch.5 `05-building-block-view.md` as in iteration 1.

## Refuting the tests

**(a) Genuine red? Yes.** I reverted the production hunks (`git diff -- src/` applied in
reverse, the same split C4 uses) and ran
`./engine/nox.sh test-3.14 -- tests/test_review_file_privacy.py tests/test_decide.py tests/test_skeleton.py`.
Result: **50 failed, 121 passed**. With the fix: **171 passed**. Breakdown of the
failures:

- `--tb=line` on the owner, 7 refused types, type-lookup-raises, 3 `lstat` errors,
  3 ACL, NFSv4 ACL, symlink and FIFO cases: all 18 reach `decide`. 17 fail with
  "the refused file was parsed", and the FIFO case fails with "blocked on a FIFO" (the
  alarm guard, no hang). None of them hits `ModuleNotFoundError` now; that was T5.
- Modes ×8, unknown ACL form, directory/device, ACL read error ×2, open denied,
  placement ×2 and decide-swap fail on `decide`'s exit or message.
- The module-level cases (lstat→open race ×2, `check`/`read` swaps ×9, owner-changed,
  the two-steps sanity case, and the `/proc` type lookup) fail on the missing module.
  The brief places these at module level, so that is expected. Skeleton fails as well.

In iteration 1 I also disabled each check separately in the patched code, and every one
was caught (17 mutations, `iteration-v1/build-notes.md`). The new `lstat` branch is
caught by the three new cases: with `except OSError` narrowed back, they exit 2 and the
`code == 5` assertion fails.

**(b) Production path? Yes.** The tests call `autobook.cli.main(["decide", …])` against
a real configuration, ledger and staging store, or call the real `handback.check` and
`handback.read`. Only these are injected: the owner and type lookups, the
`ENOTSUP`/`EIO` xattr errors, the NFSv4 attribute name, a denied `open`, and the `lstat`
errors. A test cannot create any of those for real.

**(c) Fixture includes the fault? Yes.** Each refused file really has its fault: real
modes, a real POSIX ACL xattr with mask 0 (now on a mapped ID, so it is set on
single-ID sandboxes too), a real symlink, FIFO, directory and `/dev/null`, and a real
rename or rewrite between the two steps. The content is an approving review that would
otherwise be recorded, and `refused()` fails if the parser is reached at all.

## Commit-readiness

`./engine/nox.sh gate` on the final tree passed fmt, lint (ruff "All checks passed"),
types, tests (**2392 passed**, 15 deselected, Python 3.14), licences, typos and docs.
No new dependency. Nothing was committed or pushed. Scratch diffs are in the worktree's
gitignored `.nox/` and are not part of `patch.diff`.

## Residuals (unchanged)

- A same-length edit within the timestamp granularity passes the second check (0005 §12
  states this limit).
- Ownership of the directories on the path is the driver's duty.
- Without `/proc`, every file is refused (fail closed).
