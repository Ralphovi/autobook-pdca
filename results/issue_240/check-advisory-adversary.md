# Adversarial review — issue_240 (reader-existing-trade-evidence)

Toolchain: I set up a scratch venv (beancount 3.2.3, pytest) in the leaf cwd and re-ran the evidence against `$PDCA_TARGET`. **Green reproduced:** `tests/ledger/test_existing.py` + `tests/ledger/test_existing_evidence.py` gave 148 passed. **Red reproduced:** on a copy with `src/` reverted to the pre-fix base, all 148 failed. The verdict below is therefore not provisional.

## Refutation attempts

- **Red leg proves the API changed, not the behaviour. Attempted; could not refute the evidence.** Every red failure in the reverted copy is a signature-level error before any assertion runs. In `test_existing_evidence.py` (62 tests) that is 23× `TypeError: ExistingRequest.__init__() got an unexpected keyword argument 'clearing_accounts'`, 35× `AttributeError: … no attribute 'SettlementWindow'`, plus regex mismatches on the same causes. The `check-gates.json` C4-verify row ("red without the fix (148 of 148 failed)") therefore does not show by itself that any B-criterion assertion tells right from wrong. The brief anticipated this ("every test fails in its body"). To close the gap I ran seven mutants of `_TradeRules`/`_settlement` (`src/autobook/book/reader.py:893-905`, `:941`) against the green test file. Each one was killed:
  - dropped the `moves` filter: 5 failed;
  - no subtraction of securities from known currencies (`:885`): 1 failed;
  - "either currency known" in place of "both": 3 failed;
  - no cost branch: 1 failed;
  - no securities branch: 3 failed;
  - `>= 4` in place of `>= 3`: 1 failed;
  - settlement filtered on the net sum in place of "any non-zero posting": 1 failed.

  The green-side assertions do pin every branch of B1–B4 and B6, and they go through the production path (`reader.read` → `Reading.existing`), not a re-implementation.
- **Fix edge, posting count vs. account count (`src/autobook/book/reader.py:893-897`). Not a defect.** `Giro −50 / Giro −50 / Lebensmittel +100` (two accounts, three moving postings, one in a settlement account) is flagged `True` (probe). That follows the literal "three or more postings that move something" in the brief and §18.1, and it errs toward more checked (§11.3). I note it but don't raise it.
- **Fix edge, sub-account of a clearing account (`src/autobook/book/reader.py:900`). Not a defect.** A posting to `Aktiva:Broker:Clearing:Sub` with `clearing_accounts=(Aktiva:Broker:Clearing,)` is not flagged (probe). Proposal 0005 `:305` and the brief name configured accounts, and in Beancount a posting to a child account does not move its parent. Exact match is the defensible reading, so I don't raise it.
- NEEDS-HUMAN [human] — **Request consistency, a settlement window whose account is not in `settlement_accounts` (`src/autobook/contracts.py:322-326`, `src/autobook/book/reader.py:880-886`).** `ExistingRequest(…, settlement_accounts=(), settlement_windows=(SettlementWindow(Giro, …),))` is accepted. Probe: the window's three-posting `Girokonto −100 / Lebensmittel 95 / Gebuehren 5` entry comes back with `trade_evidence=False`, because branch 2 only sees the separate `settlement_accounts` list. The brief makes the four inputs required precisely so that "an omitted … settlement list would silently flag fewer trades". This mismatch gets around that guard. The fix is cheap: refuse a window whose account is not listed. The brief does not ask for it, though, and #36 (the first caller) will build both inputs from the same configuration. Whether the contract should enforce it is a scope call, not a builder slip.
- **Failure surface widened, an unbooked-cost (plugin `CostSpec`) entry anywhere in a settlement window (`src/autobook/book/reader.py:951-957` via `_existing_posting`). Attempted; not a refutation.** Before, such an entry failed `existing` only if it was an exact-amount candidate. Now it fails the whole request if it merely moves a settlement account in a window. This matches child-1's documented "fail rather than answer without an entry it must hold" rule (ch.5 §5.1), and the building-block doc is updated to say so (`docs/design/architecture/05-building-block-view.md`, the `CostSpec` bullet). Leaving the entry out would break the brief's second invariant. Under the rubric's *Failure granularity* class this is deliberate, not a per-row problem that halts the batch.
- **Contract (`src/autobook/contracts.py:498`, `:688-691`, `:540-560`). Attempted; could not refute.**
  - `_flag` uses `type(value) is bool`, so `1`, `0`, `1.0` and `"true"` are refused (tested).
  - `SettlementResult` re-checks "dated in window" and "moves the account" at parse time, with the same non-zero rule as the reader (`ExistingEntry.moves`, `contracts.py:417-419`).
  - The claim-key-in-`ids` rule is extended to settlement entries (`contracts.py:621-633`).
  - Version 1 is refused through the constant.
  - No float reaches a `Decimal`.
  - No other `ExistingRequest` constructor exists on the base (grep of `src` and `tests`), so the brief's "update every caller" holds.
- **Reviewer rationalization check.** I don't think any claim in `check-gates.json` is unwarranted beyond the C4-verify red-leg caveat above, and the mutation probes cover that one. T2 is satisfied by a real edit to the threat-model reader paragraph naming the `settlement` section. T4 is deferred to publish, which is correct for a draft.

Summary: I tried to refute the evidence (signature-only red, mirrored implementation), the fix (posting-count, sub-account, zero legs, net-zero settlement movement, securities vs. known currencies, unbooked cost) and the contract (bool/int confusion, window checks, claim keys). None of them broke the fix. The one open item is the request-consistency question above, tagged `[human]` for scope.

<!-- pdca:leaf-complete -->
