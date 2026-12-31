# Adversarial review: spec-recovery-commands (round 4)

Two findings, neither a data-loss path. I could not refute the rest of the change after a real attempt; the attempts are listed below.

## Findings

- NEEDS-HUMAN [human] — **"Durable first" can make `resolve` refuse forever on an ordinary host layout** (`docs/design/specs/recovery/v1.md:1149-1159`, `:1170-1171`). `resolve` must make every directory up to the root durable, and none is "passed over for its owner or its mode". Where one cannot be opened for reading, `syncfs` stands in, "through any file or directory of the same file system that can be opened".
  - *Failing case:* `/home` has mode `0711` and its own file system, and each home is a separate one (one ZFS dataset or mount per user). `/home` then holds only mount points, so the user can open nothing on that file system.
  - *Result:* nothing is recorded, the journal stays, exit 4, and the same on every later run. Where the owned file was edited after the crash (M17 to M24), `resolve` is "the one way to clear a journal while keeping the user's version" (0005 §10.4, `docs/design/proposals/draft/0005-beancount-ledger.md:2375`), so `propose`, `apply`, `undo` and `decide` stay blocked too.
  - *What I measured:* as a normal user, opening a `0311` directory gives `EACCES`, and both `fsync` and `syncfs` on an `O_PATH` descriptor give `EBADF`, so there is no way round it. I did not build the mount layout itself.
  - *Why no test shows it:* DT7b (`:1777`) always has an openable file on the same file system, and open question 21 (`:1971-1985`) does not name this limit.
  - *Why it needs you:* it belongs to the criterion 2 decision that is waiting for sign-off. The refusal is safe, but permanent. The options are to accept and document it, or to commit with a warning where the directory cannot be opened and no file of its file system can.

- NEEDS-HUMAN [impl] — **Low: for an undo, `resolve` says the ledger may lack a part of a version that is byte-identical to the owned file** (`docs/design/specs/recovery/v1.md:1226-1232`). For `previous_content` and the new content, the owned file is "compared **instead**" with the previous content without the spans of `removed`. That replaces the equality test as well.
  - *Failing case 1:* U at K4, then the undo's previous content is written back over the owned file (M04, `:916`). Both paths now hold the same bytes. The owned file neither equals the span-less content nor begins with it, because the entries follow where the undone file has only separators. So `preimage_path` gets answer 2, "The ledger may lack a part of it" (`:1237`), which is false. I modelled this with the entry-format separators: equal is true, begins-with is false.
  - *Failing case 2:* U at K3 with only the metadata of the pre-image changed (M06b, `:918`). The owned file still holds everything, and the version Autobook prepared is reported as possibly missing from it.
  - The error is on the cautious side, but criterion 3 asks for a correct statement. The caveat at `:1250` covers merges and edits in the middle, not an identical file. RS30 (`:1821`) runs an undo that was never exchanged, but states no answer for any version.
  - *Fix:* give answer 1 first wherever the owned file equals the version, and for an undo also where it equals or begins with `previous_content`. Add the M04 case for an undo as a test.

## Evidence

- **Red before, green after: confirmed, but only as text.** On the base, R7 and R8 are one placeholder sentence each. With the patch they are complete, and `patch.diff` equals the diff of the target tree. No executable test exists, so the exit 77 in `gate-logs/C4-verify.log` is correct. The green C4-ci row shows only that spelling, links and the existing code tests pass; it says nothing about whether the rules are right.
- I re-ran the docs lint and the link check on the target: both pass. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## Attempted and not refuted

- **R1 to R6 unchanged** (criterion 1): a diff of that section against the base shows only references to #322 replaced by references to R7 and R8.
- **Coverage** (criterion 9): M00 and M01 to M24 are all there, every test named in the document is defined, and every defined test is reached from *Requirements to tests*, directly or through a range or wildcard.
- **RS49** (`:1840`): I expected the apply's pre-image to equal the undo's new content, which would force the answer "holds none". It does not: with two creates, a separator line stays behind after the undo.
- **RS41, RS42, T12j, T12a-match**: the commit sets and the split rule follow from R4 and R6 for each setup.
- **T12b-own, T12h-b, T14c, T16c, RS44, T06a-copy, T12a-file**: I traced each version through the exchanges. Every one ends in a file that is kept, or in the journal that is kept.
- **The last comparison** (`:1173-1197`): replacing a file by equal bytes and rewriting it in place are both caught. The two remaining gaps are named in open question 21.
- **`--dry-run`** (`:1091-1101`; RS9, RS50, RS51): the exit codes agree with the table in R8.5.

<!-- pdca:leaf-complete -->
