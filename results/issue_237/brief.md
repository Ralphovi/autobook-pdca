# Brief — issue 237 / refused-file-system-says-where-to-save

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `3e75efa`.

- **Slug:** refused-file-system-says-where-to-save
- **Defect:** `autobook decide` and `autobook rules accept` believe a file handed back only on tmpfs, ext2/3/4, xfs or btrfs (`src/autobook/pipeline/handback.py:34`). On any other file system, every file is refused with "its file system is not tmpfs, ext2, ext3, ext4, xfs or btrfs" (`handback.py:203-204`), and nothing says what to do about it. A user whose home is on such a file system (for example ZFS with `acltype=posixacl`, f2fs or bcachefs), or who works in a container on overlayfs, gets this for every file saved there, provided that the file system answers the ACL read. That read comes first (`handback.py:189-204`): a file system that reports no ACLs, as a ZFS dataset without `acltype` is expected to (not tried), gets the refusal next to it, which has given that advice since #235 (`:194-200`).
- **Success criterion:** In `tests/test_review_file_privacy.py`, through the injected type lookup:
  1. For every refused type, `decide` exits 5, records nothing and never parses the file (as today). The reason still starts with "its file system is not", names all six accepted types, and now also says to save the file on one of them, with `$XDG_RUNTIME_DIR` as an example and only under the condition that it is on one. The type that was found (`zfs`, `fuse.sshfs`, …) appears nowhere in what is written to standard error; the test asserts this for every refused type.
  2. The refused types tested include `zfs`, `overlay`, `f2fs`, `bcachefs` and `ecryptfs`, besides those listed today.
  3. `rules accept` gives the same advice for a refused type: exit 5, "the candidate file is refused", nothing recorded, and the words "review file" nowhere in the message.
  4. The accepted types are unchanged: the existing test over `ACCEPTED_TYPES` passes unedited, and that list still holds exactly the six.
  5. The advice about ACLs ("does not report ACLs") does not appear in this refusal.
  6. Read by the reviewer, not tested: chapter 6 §6.1 says, next to the list it already gives (`docs/design/architecture/06-runtime-view.md:64-67`), that the list is closed on purpose, and why. It makes this claim and no stronger one: *saving the file is the approval, so a type is accepted only once it is established that the mode and the ACL describe its permissions; a type that is not on the list is refused, which does not mean that it is known to be unsafe.* It does not say that ZFS, f2fs, bcachefs or any other refused type has unreliable permissions, and does not say that every file on ZFS gets this refusal.
- **Falsifiability:** Criteria 1 and 3 go red on the host under C4-verify (plain pytest, no container). With the production hunk reverted, the message is today's, which holds no advice, so the assertions fail as ordinary test failures. Reproduced at Plan: with the lookup injected as `zfs`, `f2fs`, `bcachefs`, `overlay`, `ecryptfs` and `fuse.sshfs`, `handback.check` refuses each with today's bare message. Criteria 2, 4 and 5, and the part of criterion 1 on the type that was found, are guards, green in both legs. The patch changes `src/autobook/pipeline/handback.py`, so C4-verify has a production hunk to revert, and the tests import nothing that the patch adds. The host needs none of these file systems.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No file in common with #196 (`v1.md`, the specs index, ch.5) or #224 (ch.9), so no scheduling field is set. Do not edit ch.5 here: #196 rewrites parts of its *Review file* section. Outside this batch, #288 (same module) and #289 (same ch.6 passage) are open and have no bundle yet.
- **Surfaces:** cli
- **Difficulty:** low
- **Scope:** What the refusal of an unaccepted file-system type tells the user, for both commands that take a file back, and one or two sentences in ch.6 §6.1 on why the list is closed. / out of scope: the list itself, any other refusal's wording or exit code, the order of the checks, proposal 0005 §12 (it already says that any other type is refused, `0005-beancount-ledger.md:3084-3089`), ch.5, the `review-file --help` text (it already names the list and says what to do, `src/autobook/cli.py:133-146`), #288 and #289.
- **Repro instruction:** In a test, replace `handback.filesystem_type` with a function that returns `"zfs"` and run `decide` on a private `0600` file, as `tests/test_review_file_privacy.py:341-346` does. The message is `the review file is refused: its file system is not tmpfs, ext2, ext3, ext4, xfs or btrfs; nothing was recorded`.
- **External dependencies:** none
- **Test file:** tests/test_review_file_privacy.py
- **Citations expected:** `path:line` on the target branch for every change. Peers to follow: the message for a file system without ACLs (`handback.py:194-200`); its assertions (`tests/test_review_file_privacy.py:378-384`); the `rules accept` test (`:396-415`); the test to extend (`:341-346`, types at `:39`).
- **Prior-art check (triage cycles):** Searched by path (`handback.py`, its test, ch.6): the list and the check came with #195 (PR #241), the exit-2 cases with #234 (PR #280), the ACL advice with #235 (PR #283), and the hand-run passage with #236 (PR #284). None changed this message. The repository has no open PR.
- **Disposition hint:** likely-fix

## Settled at Plan (human, 2026-12-23): keep the list, say where to save

The issue offers two ways out: accept more file systems, or keep the list, make the refusal point to `$XDG_RUNTIME_DIR`, and document the list. The maintainer chose the second.

- Saving the file is the approval, so each accepted type widens what counts as one. The list holds types "whose permissions the mode and ACL describe" (proposal 0005 §12).
- The type name alone does not show that for ZFS: it depends on the dataset's `acltype`.
- The tests can only inject a type name. They would show that a name is accepted, not that its permissions behave as the check assumes.
- There is a way round that needs no change: a private directory on a tmpfs, which ch.6 §6.1 and `review-file --help` already describe since #236.

So the documentation half of the second option is mostly done. What is missing is the advice in the refusal, and the reason the list is closed.

## Notes for Do

- `$XDG_RUNTIME_DIR` is usually a tmpfs, but proposal 0005 §12 allows for one on a refused file system. Hence the condition in criterion 1.
- Do not put the type that was found into the message (criterion 1). For FUSE it includes a subtype that whoever mounted it chose.
- `rules accept` prints the same reason after its own prefix (`src/autobook/cli.py:626-630`), so the reason must say "it" or "the file", never "the review file".
- `T2-threat-model` will report exit 77, because `handback.py` changes without an edit to `.oss-scanner/threat_model.md`. No edit is needed: what is accepted, and the threat model's text on it (`:590-600`), stay as they are. Say so in `build-notes.md`.

## Plan review (2026-12-23)

Plan-review response: all three findings hold and are worked in above. The *Defect* names only file systems that answer the ACL read, criterion 6 gives the claim ch.6 must make (from proposal 0005 §12), and criterion 1 checks that the found type is not shown. None of the refused type names is part of an accepted type's name or of the expected advice, so that check cannot fail by accident.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide at sign-off whether the threat model needs to mention the new stderr advice — the path trigger fired, while an AST comparison showed only a static message changed and the documented trust boundary and refusal guarantees still cover it. `gate-logs/T2-threat-model.log:10`, `src/autobook/pipeline/handback.py:203`, `.oss-scanner/threat_model.md:589`. Deferred, not addressed here: 4 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
