# Adversarial review: issue 309, own-entry-dash-keeps-judgement

Result: I could not refute the rule. No finding needs another build round. Two points are for the human at sign-off.
All paths are on the target source. `v1.md` is `docs/design/specs/review-file/v1.md`; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## For the human

- NEEDS-HUMAN [human] — `v1.md:2841` (C213) does not contain the step the brief's criterion 4 asks for ("Saved with `x` on `3b5d7f`: accepted, `rejected` … offer `evidence_only`"), and no decide-table row for `unverified` with `reject` names C213 (criterion 6). Both are impossible on this base: `x` is no status of a row line (`v1.md:1740`), `evidence_only` is withdrawn (`v1.md:159`), and the `unverified` rows (`v1.md:857-866`) have no `reject`. The patch reaches the same point through `autobook resolve --reject`, the next `propose`, and `u` in the review after it. I traced that route against 0005 §10.4 and §11.2 and it holds. The brief is out of date here, not the patch; a rebuild cannot fix it. Confirm that the substitute step is accepted.
- NEEDS-HUMAN [human] — `v1.md:1505-1507`: a `u` the user clears on purpose on the own entry's line is accepted and silently withdraws nothing, also after the entry is lost. Concrete case: C192's last file with its `u` cleared, saved after T and its copy are deleted (`v1.md:2841`). The brief chose this deliberately, beyond the issue, because the review record holds no marks. Unlike the similar limit of question 54 (`v1.md:3252`), it is not listed under *Open questions* as a v1 choice to confirm. Decide whether to accept it, and whether it should be listed there.

## Refutation attempts that failed

- **Red to green.** Re-run here: criterion (a) counts 0 cases on the base and 2 on the patch. On the base, R5 has `decide` go by "the own entry the row has under the writer lock, as L4 does". With T and its copy deleted, no line is picked out, so the `-` falls under the ordinary replacement (`v1.md:1458-1462`) and ends the coverage. The defect is real, and `v1.md:1494-1503` closes it by comparing staging with the review record, which needs no ledger lookup.
- **Side effects.** Re-run here: the brief's freeze (c) and L4 check (d) both print nothing, and L4 is word for word the base's. The two table validators of criterion (b) are not in my inputs, so I did not run them. The empty freeze diff does show that no decide-table cell changed except the case list at `v1.md:857`.
- **Gates.** `gate-logs/C4-ci.log` shows `nox -s gate` green. It checks links, typos and code, and says nothing about whether the rule is right. `gate-logs/C4-verify.log` exits 77 because the patch ships no test, which the brief expects for a docs-only change. Neither is a defect the builder can iterate on.
- **Over-protection** (`v1.md:1509-1510`). C195's U7, with the `u` cleared on Z's line after D's `autobook-id` is gone, still ends the coverage, because Z's recorded identity is not `7d9f1b`'s proposal ID. The same holds for the fee in C214's second file.
- **Identity mismatch between staging and the record.** I tried a hand-written T that is edited, one that gains an `autobook-id`, and an Autobook-created T that loses its ID. In each, a review written before the change records the identity `matched_entry` holds, so the line stays protected. A review written after it shows another identity, which the judgement does not cover.
- **C213's `autobook-id` variant** (`v1.md:2841`). The round 1 gap is closed. The other purchase line has the same date and a proposal ID that sorts after `3b5d7f`'s, so `propose` searches `3b5d7f` first and it claims T (`src/autobook/pipeline/correlator.py:159-162`). Two purchase lines of equal amount are not a "trade rule conflict", which concerns rules, not lines (0005:3546-3552).
- **C213's reject step.** Only a changed memo invalidates a judgement (0005:3567-3576), so rejection and return keep it. With the copy back, `held_match` is `null`, so T's line can carry `u`, as in C192.
- **C214** (`v1.md:2842`). After the deletion, L4 leaves out the fee's line because the judgement covers it entirely, so the file saved as written is accepted. Both counterfactuals in its last sentence are right under the base text.

## Minor, no action needed

- `v1.md:1507-1508` cites C213 for ending the coverage once the row is no longer `unverified`. C213 shows the `u` coming back in that review, but not a file that clears it. The sentence follows from R5's ordinary replacement, so this is a loose citation and not an error.

<!-- pdca:leaf-complete -->
