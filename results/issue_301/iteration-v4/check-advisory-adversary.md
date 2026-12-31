# Adversarial review: issue 301, `apply-in` / `apply-out` v1

Two concrete cases break the specification's own rules. Both are in R6. The red gate is not a defect of the patch.

## Findings

- NEEDS-HUMAN [impl] — **Editing only the narration of a hand-written entry in transit blocks the account, and can book its line twice.** `docs/design/specs/apply-in/v1.md:824-825` puts into `in_transit` the entry of an applied line dated after D whose entry is dated on or before it. For a hand-written entry that identity is the content hash, which covers the narration (`src/autobook/book/identity.py:7`). After such an edit the bookmark names nothing.
  - **Failing case.** The bookmark of 31 July has bank 1,500.00, ledger 1,480.00 and `in_transit: [H]`. H is a hand-written -20.00 of 31 July, matched by an `applied` line of 1 August. The user corrects its narration, so its hash is now H2. The next batch writes -42.90, and the stated balance of 31 August is 1,437.10, which the ledger also holds.
  - **What R6 gives.** The line is not applied, because no entry has the identity in its claim (`:750-752`), so it is outstanding and 1,457.10 is expected. W69 passes, since the balance of 31 July is unchanged. W66 finds no candidate, since the entry is on or before the bookmark and no longer in transit (`:642`). The posting is not a counterpart posting (`:769`) and not unevidenced (`:776-779`). So W72 is `failed` with a difference of -20.00. This batch and every later one whose closing balances for the account reach W72 exit 6, over a change of text.
  - **Double booking.** Once the next `propose` has returned the line to `pending`, an approved create for it finds nothing in W29, for the same reason. The -20.00 is written a second time. Only W72 would stop it, and W72 does not run when an earlier reason defers the balance (for example `candidate`, from another pending line). The batch then ends `applied` with the payment booked twice.
  - **Contradictions in the text.** `:760-761` and open question 19 (`:3085`) say another narration "does not end" an applied line. That holds only for an entry with an `autobook-id`. The open question at `:3130-3137` says "nothing is booked twice", but relies on the reconciled balance having changed. Here it has not.
  - **Possible fix.** Treat an `in_transit` identity that is not on exactly one entry like a changed reconciled period: defer the balance, and drop the date bound for a create's search. Add an example with a content-hash entry in transit; C10 covers only an `autobook-id`.

- NEEDS-HUMAN [impl] — **W23 lets a match through where 0005 has a hard hold.** `docs/design/specs/apply-in/v1.md:571` says that while no entry has the identity an `unverified` claim names, no possible counterpart of the claiming row is **created**. 0005 does not limit this to creates: the hold queues "every match to it", "a removed `autobook-id` or a lost identity never releases it", and "every possible counterpart waits" (`docs/design/proposals/draft/0005-beancount-ledger.md:1478-1485`).
  - **Failing case.** An `unverified` row of account A wrote a transfer `AB-X` into B. The user removes its `autobook-id`, so its identity is now a content hash H. The line of B has an approved `search` match to H. No claim names H, so the first half of W23 passes. The second half covers only creates. W20 to W22 pass too, and the row ends `matched`, against a write that was never validated.
  - **Possible fix.** Write "created or matched" in W23. The table already lists `rows.match.identity` and `other_rows` as sources, but add `rows.proposed_postings`, which *Possible counterparts* (`:703-705`) uses for a match. The deferral to #302 (`:3122-3124`) covers what such a claim holds in general; it does not say that matches are exempt meanwhile.

- NEEDS-HUMAN [human] — **The red C4 gate comes from how the gate runs, not from the patch, so another rebuild will not clear it.** `gate-logs/C4-ci.log` has one failure: `docs/design/specs/README.md:22: broken link: apply-in/v1.md`. The checker resolves links against `git ls-files` (`.github/docs-check/docs_links.py`), and the new file is untracked in the gate's worktree. I added both files to the index of a scratch copy and ran it again: 230 links, 0 broken. The docs lint, the checker's own tests and `typos` on the specs passed there too. In the frozen log every other session succeeded. Rounds 1 to 3 were each sent back partly for this. The gate needs `git add -N` on new files before it runs, or a decision to accept it as explained.

## The evidence

- There is no red→green test to refute. `C4-verify` is unverifiable (exit 77) because the patch changes only `docs/`, which the brief expects.
- `nox -s gate` was not re-run as a whole. I ran only the docs and spelling checks named above.

## Attempted and not refuted

- **Example documents** (`v1.md:1027-3028`). I parsed all 30 blocks and checked keys, nulls, basic types and closed sets against the tables, with no violation. I also cross-checked the documents: rows against lines, lines against statements, claims against matches, closing balances against touched accounts, and `applied_hash` against `match.hash`. No mismatch.
- **Quotes and links.** Every quote in the W01 to W77 table is in 0005, and every heading anchor in the reference links exists.
- **Findings of round 3.** The FX-excluded counterpart (W37), the unaffected account (W62), the moved entry (C13), the two reasons for a copied `chosen` match, the `shown` sets of `search` matches and the transfer booked from the other statement (W33) are each addressed in the text. I found no case that reopens them.
- **R11 against R6.** The `conflict` list now agrees with the On failure column, W01 and W02 included.

<!-- pdca:leaf-complete -->
