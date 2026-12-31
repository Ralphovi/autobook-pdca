# Adversarial review: spec-recovery-commands (#322)

All `path:line` references are to `docs/design/specs/recovery/v1.md` at `$PDCA_TARGET`, unless another file is named.

## Findings

- NEEDS-HUMAN [impl] — **T12j and RS42 require an outcome that R4 and R6 do not give, so the split rule for matches has no valid test** (`docs/design/specs/recovery/v1.md:1585`, `:1669`; rules at `:482-486`, `:658-661`, `:719-723`).
  - Setup: V with `c3`, H's narration changed, then `undo B`. T12j says "`c3`, whose entry the undo removed, and `m1` hold each other". Only one direction holds.
  - `m1` does hold `c3`: H as booked is in `c3`'s search.
  - `c3` holds `m1` only if an entry its hold covers "is S's match". H is hand-written, so `m1` names it by content hash. After the edit no entry has that identity.
  - The edited H may be a possible entry of `c3`, but it is not `m1`'s match. R6 itself says "Autobook cannot tell which entry the edited one is, and it does not try".
  - The counterpart route is closed too: both rows have the source account Checking, and a counterpart needs two different source accounts (`docs/design/specs/apply-in/v1.md:761-769`).
  - So the sets are {`c3`} and {`m1`}. By the text, recovery takes M12a: it commits, `c3` becomes `pending`, and `m1` stays `unverified`. T12j requires "unchanged, the journal kept", exit 4. RS42's first run has the same contradiction.
  - An implementation that follows R4 and R6 fails both tests. One that passes them has invented a hold. These are also the only tests of M12j and of the third test that brief criterion 7 asks for.
  - Possible repair without touching R1 to R6: use an H that carries an `autobook-id`, as RA1 does, and leave the ID on when its narration is edited. `m1`'s identity then still resolves, with another fingerprint, so `c3`'s lost entry can hold it.

- NEEDS-HUMAN [impl] — **M12h departs from 0005 without being listed as a departure** (`docs/design/specs/recovery/v1.md:940-942`; exception list at `:38-42`).
  - 0005 §10.6 says that after a failed exchange back Autobook "keeps every version it holds as a file beside the journal ... naming the files" (`docs/design/proposals/draft/0005-beancount-ledger.md:2564-2567`). The exit 4 row of §4.3 says the same of every displaced version.
  - R7 says that stopping "makes no copy" and leaves the previous content inside the journal's JSON until a `resolve`.
  - Failing case: the second variant of T12h-b (`:1581`), where another file replaces the pre-image just before the exchange back. The foreign file ends at the owned path and the new content at `preimage_path`. The previous content is then in no file, only as base64 in `journal.json`, and the message names two files of which neither is it.
  - The document says that any difference from 0005 is a mistake except three named decisions (21, 27, 10). This is none of them, and *Open questions* does not mention it (22 and 26 cover other points). Either write the file at that stop, or list the choice under "Chosen for v1, to confirm".

- NEEDS-HUMAN [impl] — **"Durable first" misses a newly created parent directory** (`docs/design/specs/recovery/v1.md:1074-1081`).
  - The list has each loaded file, the directory of each file, the directories where a pattern is matched, and the directories of files no longer loaded. It does not have the parent of a directory that is itself new.
  - Failing case: while the batch is stuck, the user moves an entry into the new file `hand/2026/moved.bean`, where both `hand/` and `2026/` are new, and includes it by that path. `resolve` syncs the file, `hand/2026/` and the main file's directory, but not `hand/`, which holds the name `2026`.
  - `fsync` of a file or directory does not by itself guarantee the entry that names it in its parent. After a power loss the ledger can lack the file while the row is `applied` and the journal is gone, which is what criterion 2 is meant to exclude.
  - DT5 to DT7a (`:1616-1619`) would not show it: they check only "their directories". Extending the rule to every directory from the file up to the main file's directory would close it.

## The evidence

- **There is no executable red→green proof, and none is claimed.** `C4-verify` is exit 77 because the patch changes one document. That is not a refutation. The `C4-ci` pass covers formatting, links and spelling, and says nothing about whether the decision table and its tests agree. The first finding is a contradiction that the green gate cannot see.
- **The "red" side holds by reading:** the diff removes the one-sentence placeholders of R7 and R8, and no reference to #322 is left in the file. I re-ran `docs/tools/lint_docs.py` and `docs_links.py`: both clean.
- **Not checked:** criterion 1's `diff` against the archived draft and criterion 10's checks are in `build-notes.md`, which is withheld from this review.

## Attempted, could not refute

- **Coverage (criterion 9):** M01 to M24 are all present and match the 3 × 4 × 2 combinations. All 211 test IDs are unique, and each is mapped by name or by a stated group such as `T12b-*`.
- **M09, M11, M13, M15 (criterion 6):** T09, T11, T13 and T15 reach the states they name, and their outcomes follow the *published* rows.
- **Rows left out (criterion 4):** T12a-left agrees with apply-in R7 and R12 for `k1`, `h1`, `e1`, `g1` and `q1`.
- **Undo results (criteria 5 and 7):** RS30, RS41, T12a-match, T12a-undo and T12a-kept follow from R7.1 and R8.2. In RS41 and T12a-match `m1` is alone in its set, as they say.
- **Counting entries put back:** RS16, RS23 and RS27 to RS29 agree with the `rendered_count` and `removed_count` rules.
- **Versions named (criterion 3):** RS24, RS39 and RS40 agree with the four cases in which a version holds no save.
- **Crash points:** KP1 to KP6 agree with R8.5 and R8.6.

The three decisions of criteria 2, 3 and 7 still need approval at sign-off. The brief already raises that, so it is not repeated as a finding.

<!-- pdca:leaf-complete -->
