# Advisory security review: issue_210 (review-file `unverified` rows, G1, E4)

Attacker-reachable inputs touched: none at the code level, because the patch only changes the design spec `docs/design/specs/review-file/v1.md`. `pipeline/review_file` is still a stub, so no parser, writer or staging code changes. As design text, the patch specifies how decisions in **the review file as handed back** (threat model, *Where untrusted input enters*, item 5) are decoded on `unverified` rows. Its cases also cover hand edits to matched entries (item 4, a save by the ledger's other writers). I reviewed that design for the threat model's properties.

## What I checked (no finding)

- **Nothing reaches the ledger from an `unverified` row.**
  - Every new `unverified` table row has one of these outcomes: `no-op`, `exit 5`, `unreachable`, a staging-only reapproval or rebind ("nothing is written to the ledger"), or `rejected` (`target/docs/design/specs/review-file/v1.md:842-859`).
  - R6 states the invariant outright: staging-only, never part of the write batch (`v1.md` R6 paragraph, citing 0005 §10.3 at `0005-beancount-ledger.md:1648-1660`).
  - Every case that touches the ledger requires it to stay byte-identical (C13, C44, C45, C47, C48, C181).
  - Result: no path to the Critical item "an entry is written that the user did not approve".
- **G1 group rejection (`v1.md:928-940`).**
  - Rejecting a member the review did not list is staging-only. It releases the claim and leaves the entry as the user's, so the ledger is unchanged.
  - Relinquishing the entry *narrows* what a later undo may remove. The High item "undo removes an entry relinquished to the user" is not reached.
  - G1 never lifts an `exit 5` (C171), and a `create`/`confirm`/`match` on a member refuses the whole file (C170). So one `x` cannot be combined with an approval of a group member, and no edit is half-applied.
  - The grouping follows 0005 §10.3 ("together, never one alone") and §10.4 (`0005:2235`). This is a 0005 design choice, not something the patch adds.
- **Orphaned and edited entries (item 4).**
  - A claim orphaned after the review was written refuses `a`/`m` (`v1.md` table row "the claim was orphaned after the review was written"; C180).
  - A rebind onto an entry edited since the review refuses the file (C183).
  - A different candidate under a held match refuses the file (C177, C184, C185).
  - This matches the High item "a chosen match is accepted although its entry no longer has the review fingerprint".
- **Edits on `unverified` rows.**
  - The widened *Edited* definition makes every typed-over account an edit on an `unverified` row. Only `x` may go with it, and the edit is not applied (C174-C176).
  - A typed-over destination therefore can never be recorded as an approval the review did not show.
- **`m` on an `unverified` create.** It exits 5 and records nothing (C13; Open question 33, `v1.md:2161`). No row is both matched and created, so this cannot lead to a double booking.
- **Review-file structure versus memo text.**
  - The patch adds no parsing rule.
  - E4's row and candidate lines use the existing ID-keyed format. Memos such as `MUSTERMARKT`, `ZETA MARKT` and `KAUF MUSTER ETF` sit only in the free-text column.
- **Privacy and fixtures (rubric *Privacy*).**
  - All E4 data is visibly synthetic: Muster/Zeta names, the placeholder ULID `01K1A2B3C4D5E6F7G8H9J0KMNP`, and made-up hex row IDs.
  - There is no IBAN, no real memo and no credential.
  - Account names appear only in the spec, not in any model-adapter payload.
- **Money.** No float is introduced. Amounts appear only as displayed review-file text (`-64,30 EUR`).
- **Gates.**
  - `check-gates.json` overall is `pass`, and `C4-ci` (`nox -s gate`, including docs) passes.
  - `T2-threat-model` reports "no security-relevant path touched", which is correct for a docs-only change to a component that is designed only.
  - `C4-verify` is unverifiable (no code, no test). That is expected and is not a security gap, because nothing executable changed.

## Findings

None. This patch introduces no attacker-reachable defect and widens no trust boundary. Whether G1's reach and the K4 `exit 5` match what 0005 intends is a question of how closely the spec follows 0005. That belongs to the reviewer and the human at sign-off, not to this security pass.

<!-- pdca:leaf-complete -->
