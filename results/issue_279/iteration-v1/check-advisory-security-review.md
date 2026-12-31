# Security review (advisory): issue 279, skipped rows return

**Attacker-reachable inputs this diff touches:** none new. Skipped rows carry counterparty text (OFX memo, `raw_memo`) and the user's typed edit (`human_correction`) back into the existing search, classification, pairing and screen. The ledger's other writers decide which entry such a row then matches.

## Findings

- NEEDS-HUMAN [impl] — **Unrated (documentation; no runtime harm).** `.oss-scanner/threat_model.md:57-64` and `:613-619`: the threat model no longer describes the code.
  - It says `status` and `revision` are decision columns written by `decide`. It says that of the decision columns `propose` writes only `human_correction`, and that it "writes no other row" than pending ones.
  - `Store.return_skipped` (`src/autobook/staging.py:1401`, called at `src/autobook/cli.py:550`) now sets `status`, `revision`, `matched_entry`, `match_source` and `human_correction` on every `skipped` row.
  - The file requires that "each change that lands code updates this file to describe the code" (`:17`), and the T2 gate flags the same omission. A later reviewer relying on this text would misjudge which command can move a row out of a decided status.
  - Fix: state that `propose` returns `skipped` rows to `pending` with a new revision and no match, keeping a typed account, and that it leaves `rejected`, `approved`, `applied` and `unverified` rows alone.

No runtime security finding.

## What was checked

I ran the patch's test module (28 passed) and nine synthetic probe cases on a scratch copy of the target.

- **Approval without consent:** a returned row is `pending` and its revision always rises, so the review it was skipped in cannot approve it. Probe: approve with account B, then skip, then `propose`, then hand back the old review marked `a`. It exits 3. A typed account comes back only as a proposal shown `?`.
- **Decided rows:** the update selects `status = 'skipped'` only. The patch's test compares `rejected`, `approved`, `applied` and `unverified` rows in every column.
- **Double booking, claims:** the old match is cleared before the search, whatever its source. Two lines cannot take one entry, and an entry held by an approved, applied or chosen row is not offered. All are tested in the patch.
- **Double booking, transfers:** probe with a line of A skipped and the other side in B approved, in both orders, with no typed account, with B typed and with an expense typed. Wherever the B side was approved, the returned row was queued as "pending transfer", never a `create`. Where the returned row was itself the transfer to B, the B side was queued instead. The patch's own module does not cover a returned row against an approved other side; this is a note, not a defect, because the general pairing tests cover the pending row.
- **FX-leg gate:** a returned possible FX leg is gated again and never matched automatically (tested in the patch).
- **Crash or failure midway:** the return runs inside the one `propose` transaction. Probe with a ledger that does not load: non-zero exit, and every proposal unchanged.
- **Stale typed account:** probe with the typed account closed before the row returns. It is queued with `account-not-open`.
- **Injection, privacy, money, resources:** the SQL is parameterised; nothing new is logged or sent anywhere; no amount is computed; the work is one update per skipped row. The new fixtures are synthetic.

Not raised, because it is already accepted: `a` on a returned row with an account typed over a match, or queued beside an entry that fits, can approve a second booking until #299 and #38 land (threat model, *Limits*; brief, *Open questions* 3). This patch makes skipped rows reach that known gap but does not widen it.

<!-- pdca:leaf-complete -->
