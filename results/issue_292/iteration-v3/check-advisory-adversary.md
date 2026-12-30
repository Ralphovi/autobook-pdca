# Adversarial review: issue 292, round 3

Verdict: G4 itself was not refuted. One sentence pair contradicts it in a concrete state, and one route around `propose` needs a human decision. All `path:line` are on the patched `docs/design/specs/review-file/v1.md` unless another file is named.

## Findings

- NEEDS-HUMAN [impl] — **R1 and *Left open* call a match lost that G4 says is not lost** (`docs/design/specs/review-file/v1.md:390-392`, `:3121-3123`, against G4 at `:1028-1031` and `:1085-1089`). R1 now says: "Where the user's edit gave it another [identity], the match is lost, and G4 refuses the `m` and the `a` alike". *Left open* says of a hand-written entry: "the same edit gives it another identity, so the match is lost". G4 asks something else: whether the *recorded* identity still resolves to an entry. Failing case: C127's ledger, where hand-written P has an identical copy and `b8d1c4` holds a `search` match on that identity. The user moves the counterpart of one of the two into `Aktiva:Bank:Waehrungskonto` (P'). P' has a new identity, but the recorded one still resolves to the other copy, so under G4 the match is not lost. A review written then offers P' as a §7 candidate (`fx_offered` `true`), and `m` on it is legal. By G4 and G2 the file is accepted; by R1 it exits 5. An implementer following R1 refuses a choice between two real entries, which criterion 1 and G4 leave alone. Fix: in both places, make the condition "where the recorded identity then resolves to no entry", as `:1131-1132` already does.

- NEEDS-HUMAN [human] — **`s` lets a create through over a lost `search` match without the `propose` that `?` has to wait for, and no case shows it** (`:1060-1063`, `:1231-1235`, `:3052-3054`). Take C225's row, `b8d1c4`, with the offer `no_chosen_match`. After the edit of P, `a` exits 5, and after `?` it goes on exiting 5 until `propose` runs. But save that review with `s`: the row is `skipped` with a new revision. In a review written next, `a` is a create on a `skipped` row, which neither G3 nor G4 reaches (`:1021`, `:1089-1090`; table row `:820`). It is approved, bound to the candidates shown, P' included (as in C106), so `apply` compares it with that set and does not queue it for P' (`docs/design/proposals/draft/0005-beancount-ledger.md:1883-1887`). The payment can then be booked beside the user's own edited entry. The match the user probably wants is not available there, since `no_chosen_match` allows no `m`. The brief accepts `s` (criterion 2) but also says that for a `search` match "`propose` stays required" (*Open questions*, 1). Question 56 names `s` as an alternative to `propose`, but not that on such a row the only approval it opens is a create. C228 and C229 test `s` only under the offer `full`. Decide whether that is intended. If it is, question 56 should say so and C225 should gain the `s`, new review, `a` sequence.

## Evidence

- **Red to green holds by reading only.** On the pre-fix base C122 accepts "a chosen match on R, with the approval, the match on Q replaced", C222 accepts the `m` on Q', and `C227` occurs 0 times. In the patched text both exit 5 (`:2546`, `:2598`) and C227 to C229 exist (`:2603-2605`). `gate-logs/C4-verify.log` exits 77 because the patch ships no test, which the brief expects. The green `C4-ci` row shows formatting, spelling, links and existing tests; it is no evidence that G4 is right, and `src/autobook/pipeline/decide.py` does not implement G4.

## Attempted, could not refute

- **Saving a review twice.** Giving up a lost match with `?`, omission, `s`, `x` or a typed-over account that changes the searches, then `m` on Q' from the same or another earlier review: exit 3 each time through the new revision (`:1050-1060`, R9 `:1557-1561`).
- **The round 2 finding on `apply --from`.** C227 and question 56 now cover the exit 4 run and the repeat after a successful run, and both agree with 0005 §10.3 step 5 (`0005-beancount-ledger.md:1971-1983`).
- **The round 1 findings.** `reject` no longer promises a later approval (`:1063-1066`), and C225 and C229 now test creates that only G4 refuses.
- **C228's change of row for the typed-over account.** The brief asked for it on C222's review. The reason given for using `6a7b8c` instead is sound: 0005 §7 aborts the parse on a typed-over account that the gate puts out of scope (`0005-beancount-ledger.md:1269-1271`).
- **Other cases that might approve over a lost match.** C14, C119, C125, C126, C132, C134, C136, C143, C149, C152, C168, C180, C200, C205, C206, C221, C223, C224 and C226: none does.
- **An edit reverted for a while.** If Q is restored, the match withdrawn, and Q edited again, a review that showed Q' can still choose it. The match resolved when it was given up, so this is outside G4 as the brief defines it.
- **Form.** Every link reference in the file is defined and used, the decide table keeps its columns, case IDs are unique, and `docs_links.py` reports 0 broken links.

<!-- pdca:leaf-complete -->
