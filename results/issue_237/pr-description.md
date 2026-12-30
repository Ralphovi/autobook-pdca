## Summary
**User impact:** if you save your review file or rule candidate file on a kind of file system that Autobook does not accept (f2fs or bcachefs, for example, or the overlay file system inside a container), it is refused and the message does not tell you what to do next.

The refusal now says to save the file on one of the accepted file systems, and gives a place that may work. Which file systems are accepted does not change.

Reported in [#237](https://github.com/Ralphovi/autobook/issues/237).

## Motivation
Saving the file is how you approve what is in it, so Autobook only believes it where it can tell who was able to write it. The list of accepted file systems stays closed for that reason, which means the refusal has to show the way out and the documentation has to say why the list is closed.

## What to look at
- The new wording: "its file system is not tmpfs, ext2, ext3, ext4, xfs or btrfs; save it on one of them, for example under $XDG_RUNTIME_DIR if that is on one of them". Both `autobook decide` and `autobook rules accept` show it, each after its own prefix.
- The example is conditional because that directory can itself be on a file system that is not accepted. The architecture chapter on the runtime view already gives a fallback for that case.
- The kind of file system that was found is deliberately not shown.
- To try it, save a private file on a file system outside the list and hand it to either command. The tests simulate the file system type instead; no real mount of a refused type was tried.

A file system that does not report ACLs at all is refused earlier, with its own message, which this change leaves alone.

## Root cause
The refusal for an unaccepted file system type, shared by both commands, only listed the accepted types. The neighboring refusal for a file system without ACLs already said where to save.

## Fix
- `src/autobook/pipeline/handback.py`: extend the refusal message. The accepted types and the order of the checks are unchanged. The type found is left out because whoever mounted a FUSE file system chose part of its name.
- `docs/design/architecture/06-runtime-view.md`: say that the list is closed on purpose, and why. A refused type is not thereby known to be unsafe.
- `.oss-scanner/threat_model.md`: record that the reason names the accepted types and never the type found.
- `tests/test_review_file_privacy.py`: test the advice for both commands.

## Verification
- **Claim:** every refused type gets the advice, and the type found is not written to standard error.
  - **Checked:** `src/autobook/pipeline/handback.py:203-208` (a fixed string, with nothing inserted).
  - **Test:** `tests/test_review_file_privacy.py:387-393`, over the ten types at `:39-50`, including `zfs`, `overlay`, `f2fs`, `bcachefs` and `ecryptfs`.
- **Claim:** `autobook rules accept` gives the same advice, records nothing and does not call the file a review file.
  - **Checked:** `src/autobook/cli.py:626-630` puts its own prefix before the shared reason.
  - **Test:** `tests/test_review_file_privacy.py:396-403`, with the shared steps at `:365-384`.
- **Claim:** the accepted types are the same six.
  - **Checked:** `src/autobook/pipeline/handback.py:34` is not edited, and neither is the test over the accepted types.
- **Red before, green after:** with only the change to `handback.py` reverted, 11 of the 79 tests in `tests/test_review_file_privacy.py` fail on the missing advice (ten refused types and the `rules accept` case). With it, all 79 pass, and the full `nox -s gate` passes.

Fixes #237
