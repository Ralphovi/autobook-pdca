# Adversarial review: issue 237

**Attempted to refute the evidence, the fix and the verdict; could not.** There are no NEEDS-HUMAN findings.

## Evidence

- **Red→green reproduced independently.** I ran `tests/test_review_file_privacy.py` on a scratch copy of the target (Python 3.14.4, dependencies freshly installed from PyPI). With the patch, 79 passed. With only `src/autobook/pipeline/handback.py` put back to the pre-fix base, 11 failed and 68 passed. This matches `gate-logs/C4-verify.log`. All 11 fail on the missing advice (`tests/test_review_file_privacy.py:359`), not on an import or setup error.
- **It runs the production path.** The tests call `cli.main` for both `decide` and `rules accept`. Only the type lookup is replaced; the refusal at `src/autobook/pipeline/handback.py:203-208` is the real one.
- **The guards are not empty.** They are green in both legs by design, so I mutated the fix. Putting the found type into the message fails all 10 refused-type cases, at the `found not in err` assertion (`tests/test_review_file_privacy.py:393`). Adding `zfs` to the accepted set fails the `zfs` case and the `rules accept` test.
- **The test refactor loses nothing.** The existing `rules accept` test for a file system without ACLs now uses `_refused_by_rules_accept`. Every assertion it had (exit 5, empty stdout, unchanged digest, the "candidate file" prefix, no "review file", no rules file made) is still there. The test over `ACCEPTED_TYPES` is unedited.

## Fix

- **Wording holds for both commands.** The reason says "it", so it reads correctly after both prefixes (`src/autobook/pipeline/handback.py:57` and `src/autobook/cli.py:628`).
- **Behaviour is unchanged.** The accepted set, the order of the checks and the exit code are untouched. Only the text of one refusal differs, and it does not reuse the ACL advice.
- **`$XDG_RUNTIME_DIR` unset, or itself on a refused type.** The message offers it only "if that is on one of them", as the brief requires. Where it is unset, the six named types are still valid advice, and `review-file --help` (`src/autobook/cli.py:133-146`) covers the rest.

## Documentation and verdict

- **Chapter 6 makes the claim the brief allows, and no stronger one** (`docs/design/architecture/06-runtime-view.md:66-71`). It names no refused type as unreliable and does not say that every file on ZFS gets this refusal. The shell command that follows is unchanged.
- **T2 `unverifiable` (exit 77) is not a defect.** The threat model describes which types are accepted and that a refusal names its reason. Neither changes here.

## Not verified

- I did not see the refusal on a real overlay mount: the sandbox does not permit `unshare`. The evidence for refused types therefore rests on the injected type name, which is what the brief specifies. The lookup itself is not changed by this patch.

<!-- pdca:leaf-complete -->
