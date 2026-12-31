# Build notes: issue 237 / refused-file-system-says-where-to-save (iteration 2)

Base: `origin/main` at `3e75efa`. "base" marks a line number before the patch; the others
are after it.

## For sign-off: the threat model edit departs from the brief's note

The brief (*Notes for Do*) says no edit to `.oss-scanner/threat_model.md` is needed. The
later carry-forward returns the previous attempt for one point: whether the threat model
should mention the new advice on standard error. The two pull apart. I followed the
carry-forward and added one sentence (`.oss-scanner/threat_model.md:599-601`):

> For a type that is not accepted, the reason names the accepted ones and says to save the
> file on one of them; it never shows the type found, part of which whoever mounted a FUSE
> file system chose.

- It records a property this patch starts to test: text chosen by whoever mounted the file
  system does not reach standard error. The nearest existing text, "never quoted", is about
  the file's content.
- The text on what is accepted, and the guarantees around it, are unchanged. The next lines
  are only re-wrapped, and "The one exception" became "The one exception to exit 5", because
  the new sentence now stands between it and what it refers to.
- **This makes T2-threat-model pass (exit 0), so it will no longer put this question in §6.**
  Please judge the sentence itself. If you prefer the brief's position, drop that file from
  the patch: nothing else depends on it, and T2 then reports 77 as the brief predicts.

## What changed

1. `src/autobook/pipeline/handback.py:204-208` (base `:204`): the refusal now goes on "save
   it on one of them, for example under $XDG_RUNTIME_DIR if that is on one of them". It
   follows the ACL refusal above it (`:194-200`). It says "it", so it also reads correctly
   after the prefix of `rules accept` (`src/autobook/cli.py:626-630`). A comment says why
   the type found is left out.
2. `docs/design/architecture/06-runtime-view.md:66-71` (base `:66-67`): the list is closed on
   purpose, and why. This is the brief's claim and no stronger one. "This makes one" became
   "The command below makes such a directory", as "This" would now point at the wrong thing.
3. `.oss-scanner/threat_model.md:599-607` (base `:599-604`): see above.
4. `tests/test_review_file_privacy.py`:
   - `:39-50` (base `:39`) adds `f2fs`, `bcachefs` and `ecryptfs`.
   - `:386-393` (base `:341-346`) checks the advice, and that the type found is not shown.
   - `:396-403` is new: `rules accept` with a refused type.
   - `:365-383` holds the `rules accept` steps, moved out of the ACL test (base `:396-415`,
     now `:449-453`), so that both tests share them. No assertion was dropped.
   - `NO_ACLS` moved up to `:353`, unchanged. The `ACCEPTED_TYPES` test is not edited.

The code, chapter 6 and test changes are in substance those of iteration 1: its review
raised no defect in them.

## Ruled out

- **Accepting more types**: settled at Plan.
- **One constant for the type list in both messages**: 1 new line plus an edit to the ACL
  refusal (`handback.py:196-200`), whose wording is out of scope.
- **Edits to proposal 0005 §12, chapter 5 or `review-file --help`**: out of scope, and this
  change makes none of them wrong.

## Evidence

- `engine/scripts/run-verify.sh` (C4-verify): `C4 PASS`. 79 passed with the fix, and 11 of 79
  failed with the production hunk reverted.
- `engine/nox.sh gate`: all 8 sessions succeeded (3196 passed, 15 deselected; formatter,
  lint, types, licences, typos, docs).
- `engine/scripts/check-threat-model-touch.sh`: exit 0.
- The target's commit hook, gitleaks: run on `patch.diff`, no leaks found. The hook itself
  was not run, as nothing was committed.

C4-verify did not run as configured at first: its dependency step opens a lock file in the
harness `.venv`, which is read-only to Do, and it stopped before any test. I reran it with the
script's own `PDCA_DEPS_STAMP` setting pointing at a copy of the stamp in `$TMPDIR`, and
`PDCA_PIP=false` so that nothing could be installed. The tests and both legs are the same.

## Refuting the test

- **(a) Genuine red? Yes.** The verifier reverted the production hunk and 11 tests failed: the
  10 refused types and the `rules accept` case. Each is an assertion that "save it on one of
  them" is in the message, against today's bare message.
- **(b) Production path? Yes.** The tests call `autobook.cli.main` for both commands, which
  reaches the real `handback.check`. Only the type lookup is replaced, as the brief specifies.
- **(c) Fixture includes the fault? Yes**, for the defect, which is the wording: a private
  `0600` file that would otherwise be accepted, on a type the check refuses. The type is
  injected. No real ZFS, f2fs, bcachefs, overlayfs or eCryptfs mount was tried, so this shows
  nothing about how those answer the ACL read that comes first.

The checks on the type found, the added type names and the absent ACL advice are guards. They
are green in both legs, as the brief says.
