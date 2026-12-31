# Security review (advisory): issue 292

Attacker-reachable inputs this diff touches: the **review file as handed back** (threat model input 5; edited by the user, replayable by the user or the driver) and the **ledger's other writers** (input 4: an editor, Fava or a script that changes or deletes a matched entry between two commands). The patch changes specification text only (`docs/design/specs/review-file/v1.md`), no code. I therefore judged whether an implementation that follows the text could break "no booking is written without the user's approval" or "another entry never takes its place".

**No finding.** The patch narrows what a review file can do: every changed outcome is a new refusal (exit 5), a new revision that makes older reviews stale (exit 3), or unchanged. None approves a row that the base refused.

What I checked, by reading the text:

- **Rebinding a lost match with one file.** `m` on the edited entry or any other entry, a confirm, and a create over a lost match all exit 5 (`docs/design/specs/review-file/v1.md:1051`). This covers `chosen` and `search` matches, and creates that G3 does not reach. Cases C122 (`:2564`), C222 (`:2616`), C225 (`:2619`), C228 (`:2622`) and C229 (`:2623`) exercise the hostile path, not only the friendly one.
- **Rebinding it with two files.** Saving the review with `?`, without the row, with `s`, with `x`, or with an account typed over that changes the searches, and then replaying it with `m`. Each outcome that clears a lost match or releases its claim raises the revision in the same transaction (`:1061`), so the replay exits 3. The outcomes that raise no revision keep the match, so G4 goes on refusing (`:1085`). C227 (`:2621`), C228 and C229 test the replays.
- **Leaving the row out to avoid the stale check.** The file then decides its other rows and not this one, so it cannot approve the lost row (`:1578`, C227).
- **Repeated or interrupted `apply --from`.** After an exit 4, the same command exits 3 and books nothing. After a run that booked, the repeat also exits 3, so no row is booked twice (C227).
- **An identical copy that keeps the recorded identity.** The match is then not lost and G4 stands aside. G2 still requires that the identity of the entry being matched resolves to exactly one entry with the fingerprint shown, and `held_match` names the copy's line (C225). No entry is substituted silently.
- **Held matches, and `skipped`, `rejected`, `unverified` and `applied` rows.** The text leaves them to the existing rules, and I found no route from them back to approving a lost match with an older review (C200 at `:2606`, C221 at `:2615`).
- **Money, privacy, model and paperless surfaces.** Not touched. The new cases use the specification's synthetic data.

Limits of this review:

- Nothing was executed. `decide` does not implement this rule yet (#299), and `gate-logs/C4-verify.log` is unverifiable because the patch ships no test. The cases above are the tests #299 needs; the replay cases in C227 to C229 matter most, since they alone show that the revision is raised.
- Whether a new review may stand in for the `propose` search is already put to the human in the brief (open question 1) and recorded as question 56 (`:3063`), so I do not raise it again. From the security side, either reading still needs a fresh, deliberate `m` before anything is approved.

<!-- pdca:leaf-complete -->
