Attacker-reachable inputs this diff touches: none in code (docs only). As a design, it governs what Autobook does after the ledger's **other writers** (editor, plugin, `chmod`; threat model input 4) or a crash change what a batch wrote. It also covers the review file as handed back (input 5) and statement lines that later collide with a held entry (input 1).

Findings (threat-model severity scale; each needs a design decision and none is a defect in shipped code):

- NEEDS-HUMAN [human] — **High by outcome, low likelihood** — `docs/design/specs/recovery/v1.md:730` (with `:692`): the ownership rule can drop the hold on the very entry that was lost.
  - **Input and who controls it:** the user's edit of the `autobook-id` on an `unverified` create's entry. The state table names this case ("removed or **changed**").
  - **What goes wrong:** R6 rules out every entry that is "not nobody's for the claiming row's account, in the sense of apply-in R5". There, an entry is "A's own" whenever any line of account A has its proposal ID, "whatever its `status`", with no check that the ID is on one entry only (`docs/design/specs/apply-in/v1.md:543`). So if another Checking row's ID is pasted over the lost entry's ID, the lost entry is no longer *possible* and the hold stops reaching through it. The validated-claim rule and the own-write rule both require a unique ID; this rule does not. R6 still says ownership rules an entry out "safely".
  - **Concrete input:** FP9, plus an `applied` create `a1` of Checking in an open statement. Instead of removing `c1`'s `autobook-id`, replace it with `a1`'s and move the Checking posting to Savings as FP9 does. Review `d1` (Savings −10.00) over that entry with `a`, `decide`, then `resolve B2 --keep-current`. FP9 requires `d1` to stay `unverified`; by the text as written it becomes `applied`. No FP or OE test changes an ID to another row's; they only remove IDs.
  - **Limit:** the user must have approved `d1` over the shown entry, so this is not a silent double booking. But 0005 §8.2 says that no such approval overrides a hard hold.
  - **Decision:** either let ownership rule an entry out only while its ID is on exactly one entry, and add this FP9 variant, or accept the case in open question 7 (identity is all Autobook has). It is tagged human because the ownership rule is part of the wide hold already approved, and because W23 in apply-in uses the same definition.

- NEEDS-HUMAN [human] — **High by outcome, low likelihood** — `docs/design/specs/recovery/v1.md:1062`: open question 16 leaves a double booking open, and it sits inside a decision marked "Decided".
  - **Input and who controls it:** the user's edit of a matched entry, followed by a later statement line.
  - **What goes wrong:** a reapproval adds accounts but keeps `postings` as first matched. If the edit flips the sign of a posting in an account the entry already moved, no part of the footprint covers the new movement once the entry is deleted. The text says a create for it "may not be held". The brief's invariant is that no edit lets Autobook write a second booking for a line.
  - **Concrete input:** `m1` matches H, which carries an `autobook-id` and posts Checking −30.00 / Savings +30.00. Change H to Checking −30.00 / Savings −20.00 / Groceries +50.00, reapprove with `m`, `decide`, then delete H. Approve a create for a Savings line of −20.00 on the same day and run `apply --from`. As booked, H moved Savings the other way. The two rows' amounts have the same sign, so they are not counterparts. The create is written, and putting H back books the −20.00 twice.
  - **Test gap:** RA7 covers only an account that is new to `moved_accounts`.
  - **Decision:** accept this limit explicitly at sign-off, or have the evidence also keep the reapproved sums, or count a reapproved account in either direction.

Checked, no finding:

- **Exchange and conflicts (R1).** The last compare names the files, the include set, the kept pre-images and the `lstat` of the owned path, for `apply` and `undo`, and JT6a tests it. A change of mode, group, ACL or extended attribute at the exchange is caught in item 7 (JT10). A second save is never exchanged away (JT11).
- **Reported applied without validation (R1).** Passing item 7 commits nothing (JT9). The `resolve --keep-current` exception leaves failing rows `unverified`.
- **Lost record of a displaced file (R1).** Every staging record must be durable before the journal is removed, a `rejected` file's included. The gap in today's `staging.py` is stated and assigned to #38.
- **Privacy.** The journal holds the previous ledger content. It is `0600` in a `0700` directory, under its scratch name too, and JT3 tests this with umask `022`. The examples are synthetic, with no IBAN or real memo.
- **Money.** Amounts are integer cents or decimal strings; there is no float.
- **Approval binding (R2, R5).** An invalidated approval is stored and does not come back when the configuration reverts (RA6). Another account typed over a booked create is refused (RA5).
- **Lost ID with unequal amounts (R6).** The transfer screen still shows such an entry (FP10a).
- **Accounts added by a reapproval, for a hand-written match.** RA7 uses an entry with an `autobook-id`. A hand-written entry whose posting moved has a new content hash, so it cannot be reapproved under the same identity, and RA7 needs no such variant.
- **Narrower W23 for `apply` until #38 widens it.** This is disclosed, its tests are marked pending, and the wide hold was approved, so it is not raised again.

These are readings of prose against 0005 and apply-in. No writer or `resolve` exists yet, so neither reproducer was run. The C4-ci failure is only the accepted broken link to `recovery/v1.md`.

<!-- pdca:leaf-complete -->
