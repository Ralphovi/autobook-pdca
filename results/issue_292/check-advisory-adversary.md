# Adversarial review: issue 292, G4 (a lost match)

All `path:line` are in `docs/design/specs/review-file/v1.md` at `$PDCA_TARGET` unless another file is named.

- NEEDS-HUMAN [impl] — **`x` and then `s` still leaves a skipped row holding its `chosen` match, so the state that round 4 closed for `s` can still be reached by another route** (`v1.md:837`, `v1.md:838`, against `v1.md:1096-1098` and `v1.md:3103-3107`).
  - **Why:** the `reject` cell only releases the claim. The `rejected` + `skip` cell says "record `skipped`; the claim stays released". Neither clears a `chosen` match, while the `pending`/`approved` `skip` cell (`:835`) does. `decide` as built agrees: `src/autobook/pipeline/decide.py:471-478` clears it only where the row was `approved`. I called `_changes` with stub rows for both steps (`reject` on `approved`, `skip` on `rejected`), and neither sets `matched_entry` or `match_source`.
  - **Failing case (E6):**
    1. F1 with `m` on Q under `c9e2d5`, recorded.
    2. F1 with `x` on `c9e2d5`, recorded. Q still resolves, so there is no new revision and F1 stays current (as in C119).
    3. F1 with `s` on `c9e2d5`, recorded (the C141 sequence). The row is `skipped` and still records its chosen match on Q.
    4. The user edits Q to Q'.
    5. The next `propose` returns the row as `?`.
  - **Result:** by question 56's own account, `propose` as built "passes over a row that holds a `chosen` match", so a lost one can "come back with the skipped row, and G4 would go on refusing every approval" (`:3105-3107`). The row is then `pending` with a lost `chosen` match. `m` on Q', `m` on R and `a` with the account as shown all exit 5. On this row the only way out through a file is a second `s` and then another `propose`: C228 (`:2626`) says that an account typed over that adds a search refuses the file on a multi-currency source. Before this patch the `m` on Q' was accepted.
  - **What the text gets wrong:** G4 presents this state as one that no outcome of the table leads to (`:1096-1098`), and question 56 names only `apply` as a source of it. Here two table outcomes and a `propose` reach it.
  - **Fix:** let `skip` on a `rejected` row clear a recorded `chosen` match (`:837`), and add the sequence to C141 or C228. Otherwise, name this route in G4 and in question 56.

- **Red to green evidence: holds, as text only.** On the base, `C227` occurs on 0 lines, and C122 and C222 each contain the old "accepted … the match on Q replaced" outcome. On the target, `C227` is present and both old outcomes are gone. `gate-logs/C4-ci.log` shows the frozen gate passing, with 0 broken links. That says nothing about whether the rule is right: `gate-logs/C4-verify.log` is exit 77 because the patch ships no test, which the brief expects. No executable check of G4 exists until #299.

- **Attempted to refute, could not:**
  - Getting an approval from an old review after a lost match is given up with `?`, by omission, `s`, `x` or a typed-over account. Each outcome raises the revision (`:827`, `:830`, `:835`, `:838`), so R9 gives exit 3 where the file lists the row (`:1576-1582`).
  - A lost `search` match kept under `?`: it gets no new revision, but G4 refuses every approval until `propose` (`:1090-1094`; C225, C229).
  - Round 4's four points: `:835`, `:1068-1071`, `:1096-1102`, C228 (`:2626`) and question 56 now agree on `s` over a lost `chosen` match on a `pending` row, also where its claim was already gone.
  - An identical copy that keeps the recorded identity: R1 (`:393-396`), G4 (`:1108-1110`), *Left open* (`:3157-3162`) and C225 agree that the match is not lost.
  - Other accepted cases where the ledger changes (C14, C136, C152, C179, C180, C190, C199, C204, C206, C211, C212, C220, C223, C224, C226): I found none that approves a `pending` or `approved` row over a lost match.
  - Structure: every row of the decide table keeps its 9 columns, no case ID is defined twice, and every link reference is defined.

<!-- pdca:leaf-complete -->
