# Adversarial review: spec-recovery-commands

Two concrete refutations (RS48 and the answer about a recorded version) and one gap. Paths are relative to `$PDCA_TARGET`.

- NEEDS-HUMAN [impl] — **RS48 requires a result that the specification's own checks do not give.** `docs/design/specs/recovery/v1.md:1789`. In its V part the only edit is `c1`'s narration, and the test requires `c1` `unverified` after `resolve B --keep-current`.
  - A narration edit passes the create read-back. W54 compares date, accounts, amounts and currencies (`docs/design/specs/apply-in/v1.md:660`), and W55 only cost and price.
  - R3 says the same (`v1.md:426-429`), and three other tests rest on it: RS23 makes the same edit of `c1` in V and expects all rows `applied` (`:1763`), RT5 says the edited `c2` "passes its own checks" (`:1559`), and OE2 has `d1` `applied` (`:1606`).
  - `c2` is −20.00, so no commit set holds `c1` back. A conforming `resolve` gives `applied`, and no implementation can pass both RS23 and RS48.
  - The V run also misses its purpose: a row that passes has no difference to list, so a leak in that listing is not provoked. This is the test added for round 2's standard-error finding. Fix: also change both amounts of the entry, as RS26a does (`:1766`).
- NEEDS-HUMAN [impl] — **`resolve` reports a save that does not exist, for a file an earlier `resolve` recorded.** `docs/design/specs/recovery/v1.md:1171-1202`. The known bytes are this journal's two contents and what a path's `before` or `rejected` record names. Everything else is called "a program's save" and gets answer 3 unless it equals the owned file. A `conflict` record is left out, but it often names bytes that Autobook knows and nobody saved into.
  - Failing case: setup V. Its `resolve` records the untouched `preimage_path` of the apply as `conflict`; the file holds exactly the content before B. Then `undo B`, killed at K4, a line appended to the owned file, and `resolve B --keep-current`.
  - That file is one of "every other `.autobook-preimage-<batch>-*` file of the batch". The owned file begins with it and contains all of it, but is not equal to it. So the output says it "holds a save that the ledger does not contain", which is false and sends the user looking for a lost edit. Criterion 3 asks for the opposite.
  - RS39 (`:1780`) does not catch it, because in U the earlier pre-image has the kind `before`. The tests that do an undo after V (RS6, RS23, RS41, RS42) require nothing about the versions named.
  - Fix: let `resolve` keep, with the record, whether the bytes were known when it recorded them, or give a file that still has its recorded `conflict` hash an answer that does not assert a save. Add a test with V, then an undo.
- NEEDS-HUMAN [impl] — **What `--dry-run` does with a question is not specified.** `docs/design/specs/recovery/v1.md:1063-1067`, `:1412-1419`. The text says that `--dry-run` "lists what it would do", and that a run with "a question to ask and no terminal" exits 4. It does not say whether a `--dry-run` asks.
  - Failing case: U, K4, a save, then `resolve B --keep-current --dry-run` without a terminal. One reading exits 4 and lists nothing; the other lists `c1` and `c2` as "would be asked" and exits 0. For an undo the result depends on the answers, so the listing differs too.
  - Exit codes overlap in the same way: where the result would split a commit set (RS42's state), R8.5 gives 0 for "a `--dry-run` that found work" and 4 for "an undo result would split a commit set".
  - RS9, RS40, RS43 and RS46 do not settle it: none runs `--dry-run` without a terminal, and none has a split. State the rule and add one test for each.

## What I tried and could not refute

- **Red to green.** On the base commit R7 and R8 are one placeholder sentence each, and the patch fills both, so the structural red to green holds. `C4-ci` proves formatting, spelling, links and the unchanged code tests, and nothing about whether the rules or the test tables are right. `C4-verify` is exit 77, as the brief expects for a change to `docs/` only. I did not re-run the gate.
- **R1 to R6.** The hunks there replace the wording about #322 with references to R7 and R8. I found no changed rule.
- **Coverage.** M00 to M24 and all branches of M05, M06, M12, M14 and M16 have a test. M09, M11, M13 and M15 now have tests that tell the prescribed outcome from a generic refusal (missing path named, inodes compared).
- **Round 2 findings.** The deleting save (RS46), the same bytes written again (RS45), a failed check with no row or file to name (T12b-balance, T12b-error, T12b-failed) and a declined question (RS47) each have a rule and a test that agree. The standard-error rule is there, but its test RS48 is wrong as above.
- **The split rule.** T12j and RS42 follow from R4 and R6: `m1` holds `c3` through the located H, and `c3`'s lost entry holds `m1` because `hand.bean` changed.
- **Not checked.** Criterion 1's `diff` against the archived draft and criterion 10 are recorded in `build-notes.md`, which I do not have.

The three decisions of criteria 2, 3 and 7 still need sign-off, as the brief says. I add no separate finding for them.

<!-- pdca:leaf-complete -->
