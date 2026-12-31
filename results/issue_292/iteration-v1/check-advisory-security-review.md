**Attacker-reachable inputs this diff touches:** two, at the design level only. They are the review file as handed back (threat model, *Where untrusted input enters*, item 5) and a ledger edited by its other writers between two commands (item 4). The patch changes `docs/design/specs/review-file/v1.md` and no code.

**No finding.** The patch tightens a guard. On the threat model's scale the relevant harm is High: "another entry takes its place", or a chosen match accepted without the entry the review showed. The new rule G4 closes the route to it that C122 and C222 used to accept. Everything below was checked by reading the specification; there is no code to run for this rule yet.

What was checked, by input:

- **A file that puts another entry in place of a lost match.** G4 refuses `match`, `confirm` and `create` with Edited `no`, on any entry and not only the edited one (`docs/design/specs/review-file/v1.md:1025-1044`). The decide table's cells for `pending` and `approved` rows agree (`:816`, `:820`, `:822`), as do C122, C221 and C222 (`:2521`, `:2572`, `:2573`).
- **The two-save bypass: give the match up, then save the same review with `m` on the edited entry.** Every outcome that clears a lost match or releases its claim raises the revision in the same transaction (`:1045-1054`), so the second save exits 3 under R9 (`:1533-1535`). C227 and C228 cover it for `?`, `x`, `s` and a typed-over account (`:2578`, `:2579`). These are the abusive sequences, not only the friendly path.
- **A lost match that is kept, with no new revision.** The row still holds the lost match, so G4 keeps refusing an approval (`:1055-1060`). C229 saves the `m` before and after the `?` and expects exit 5 both times (`:2580`).
- **Held matches.** `?` or a missing row decodes to `match`, so a lost held match is still refused rather than silently approved (`:1062-1064`; C200, `:2563`).
- **An identity that still resolves, to an edited entry or to two entries.** G4 leaves these to G2, which still requires one entry, the reviewed fingerprint and no other claim. The patch does not weaken G2.
- **Counterparty text.** G4 decides on the row's status, its recorded match and whether that identity resolves in the loaded ledger. No memo, name or narration text steers it, and the patch adds no message or comment that echoes such text.
- **A retry after an interruption.** If `apply --from` records a file that gives up a lost match and then stops before booking, handing over the same file again exits 3. That follows from the price stated in question 56 (`:3020-3035`). It fails closed: nothing is booked twice and nothing unapproved is booked, but the user needs a new review. It is not a finding on the threat model's scale.
- **Privacy.** The new cases use the specification's synthetic rows and accounts. They contain no IBAN, credential or real memo.

Two limits on this result:

- `skipped` and `rejected` rows are outside G4 (`:1068-1069`), as the brief scopes it. An `m` on such a row still passes through G2's checks.
- C4-verify is unverifiable because the patch ships no test, which the brief expects for a docs-only change. Whether `decide` enforces G4 can only be checked when #299 builds it. Today `decide` refuses any candidate line (threat model, *Review file*).

The brief already puts two choices to the human at sign-off: `decide` doing the reset without a `propose`, and refusing `a` over a lost chosen match. Neither opens a path to an unapproved booking, so they are not raised again here.

<!-- pdca:leaf-complete -->
