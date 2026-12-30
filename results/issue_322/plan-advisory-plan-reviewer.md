# Plan review: spec-recovery-commands

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` and `ai` is `docs/design/specs/apply-in/v1.md`, both read in the target at `57a9443`.

**Not checked.** This bundle has no `notes.json` and no `sources/`, so I could not compare the brief with the tracker thread or look for an ignored comment. The archived draft and its `SUMMARY.md` are outside my inputs, so what the brief says about their content is unconfirmed.

## Findings

- NEEDS-HUMAN — **Criterion 7 departs from the text the brief calls governing.** The goal says "0005 §10.4 to §10.6 governs; a difference is a mistake here". 0005 §10.4 sends a matched row through the staging-only undo path "whenever the created part of the undo is accepted" (`0005:2404-2405`). Criterion 7 narrows that to "only where a created row of the batch was undone". The brief records this as a reading in *Open questions*, but also puts any edit of 0005 out of scope. By the brief's own rule a reviewer can fail the slice for meeting criterion 7. The brief should name criterion 7 as a deliberate exception and say who approved it.

- NEEDS-HUMAN — **Criterion 7 leaves a contradiction about undoing an `unverified` match.** 0005 §10.5 says an undone matched row "releases its claim: its `matched_entry` is cleared", and that undoing a matched row first is the order that "always works" to unblock another batch's undo. Criterion 7 says an undo "does not end the hold of an `unverified` match whose entry was edited or lost". This has support in §8.2 ("The hold follows the write or the matched entry, not just its ID"). The brief does not say what happens to the row: does it stay `unverified` with its `matched_entry`, or return to `pending` with the hold kept elsewhere? It should state the resulting status, `matched_entry` and claim, and whether a dependent undo still refuses with exit 4.

- NEEDS-HUMAN — **Criterion 7's branch "or the batch had none" looks unreachable in `resolve`.** `ai` R4 says "A batch of matches alone has no journal, and leaves no row `unverified`" (`ai:313`), and an undo of matched rows "changes staging only" (0005 §10.5). `resolve` exists to clear a journal (`0005:250`). Criterion 9 asks for a test of every *reachable* branch, so Do must either invent a setup or leave the branch untested. Name a case that reaches it, or drop it.

- NEEDS-HUMAN — **Criterion 9's 24 combinations are not defined, and 0005 branches on more than the three axes named.** The brief gives "owned file, pre-image and journal" without listing the values of each, so "falsifiable by counting" has nothing to count against. 0005 §10.4 also branches on metadata: the pre-image's mode, owner, group and ACL state (in both the *before* and *after* cases), and the live file's metadata before an exchange back. It branches on the operation and on whether the checks pass too. A table could have exactly 24 rows and still omit those. List the axis values, and require the metadata, operation and check-result branches explicitly.

- NEEDS-HUMAN — **Criterion 2 adds a contract rule that 0005 does not have, and applies it to one command only.** For `resolve`, 0005 asks only for one staging transaction, then removal of the journal and an `fsync` of its directory (`0005:2418-2423`). Its other `fsync` rules cover Autobook's own files and the owned file's directory, never the user's other ledger files. Making those durable, with exit 4 on failure, is a new decision and should be cited as one. The brief's invariant ("never reports a row `applied` that the ledger on disk does not hold") covers automatic recovery too. There 0005 syncs only the owned file's directory before marking rows applied (`0005:2360`). Say whether R7 has the same exposure or why it does not.

- NEEDS-HUMAN — **The brief does not account for what 0005 requires this specification to settle.** `0005:2409-2416` lists, among others: how retries leave out the batch's own and sibling writes, the commit set of a joint resolution, how a staging-only reapproval of an `unverified` row replaces its evidence, and the footprints of a hard hold on an edited or lost entry. `ai` *Not decided* also hands #302 the reapproval and hold questions. These bear on `resolve`, yet no criterion mentions them, *Citations expected* omits §8.2 and §18.1, and the brief does not say whether R1 to R6 cover them. Map each item to R1 to R6, to R7 or R8, or to a named open question. Otherwise all ten criteria can pass with a required decision missing.

- NEEDS-HUMAN — **Criterion 1 cannot be checked from what the bundle carries.** "The text is the draft's, except for the changes below" depends on a patch at an absolute path in another repository's results directory. No checksum is given and there is no copy in the bundle. No gate checks it either: the brief itself expects C4-verify to report UNVERIFIABLE. The only record of deviations is `build-notes.md`, which Do writes itself. Put the draft's R7 and R8 in the bundle, or pin the patch by hash, and make the check a diff against it.

- NEEDS-HUMAN — **The base this slice needs does not exist yet.** `docs/design/specs/recovery/` is absent at `57a9443`, and `dependency-state.json` gives #321 as `PLANNED`. The brief discloses the dependency and has a stop rule, but several statements are written as present fact: "The base already holds its R1 to R6", "Red on the base: R7 and R8 hold one sentence each", "no file is new". Its rule and test numbers (RS13, RS24, RS30, DT7, T12a, M09 to M15) also rest on text that has not landed. Hold Do until #321 is merged, then recheck those identifiers and the line citations.

- NEEDS-HUMAN — **The scope is several contract decisions, not one fix.** The goal is to fill two placeholders. Criteria 2 (durability of user files), 3 (what `resolve` reports about each version) and 7 (undo of matched rows, and the hold) each set behaviour beyond the 0005 passages quoted above. Criterion 7 needs a human ruling on 0005's meaning. Either split it out, or list these three at the top as the decisions sign-off has to approve, so they are not reviewed as corrections to a draft.

## Checked and not faulted

- The cited lines `ai:217`, `ai:1047`, `ai:1217` and `0005:2374-2407` point at what the brief says they do.
- Criterion 4 matches `ai` R7 and R12, and criterion 5 is consistent with `ai:217`.
- `src/autobook/staging.py:230` allows only `before` and `rejected`, so leaving `conflict` as an open question for #38 is accurate.

<!-- pdca:leaf-complete -->
