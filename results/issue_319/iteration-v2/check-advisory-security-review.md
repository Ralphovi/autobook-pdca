**Attacker-reachable inputs this diff touches:** the raw memo of every pending OFX line (threat model, *Where untrusted input enters*, item 1; written by any counterparty). `propose` now runs it through the normaliser, the creditor-ID reader, the rule engine and the kNN index. The memos in the ledger's corpus and in corrected staging rows reach the index too. The rules file, the profiles and `[knn]` are the user's own configuration, so trusted.

## Findings

No security finding.

## What was checked

I ran the patched source at `$PDCA_TARGET` with synthetic data. The probes were throwaway tests and are not part of the patch.

- **Memo text forging or leaking into the review.** The only new free text staged for the review is `queue_reason`: fixed strings, or an engine code with rule IDs (`src/autobook/pipeline/disposition.py:220`, `:241`). I admitted 13 hostile memos: one with a newline and a fake review row, a bidi override, U+2028, an emoji, blank and digits-only memos, and an instruction to a model. `propose` exited 0, and `review-file` showed one `?` row per line with no memo text in it.
- **Hang or resource exhaustion from a memo.** I timed the three shipped profiles and the creditor-ID reader on 21 repeated-unit memos of 20,000 and 80,000 characters, and `default` on 7 more long runs. All took 16 ms or less, growing about linearly. A re-run of `propose` over a statement with a 1 MB memo, against 5,000 booked entries with `[knn]` set, took 0.69 s. Rule patterns keep their existing step bound (`src/autobook/pipeline/rule_pattern.py:220`).
- **A stale review approving a changed proposal.** `classify_row` compares all six bound columns, NULL included, and only ever raises `revision` (`src/autobook/staging.py:1245`). I marked a row `a`, removed its source, ran `propose`, then restored the source so the proposal was identical again. `decide` refused the old review with exit 3 both times. A changed `confidence` alone does not raise it; the brief asks for that and the threat model now says so.
- **Approval bypass.** Classification writes no decision column, skips rows that are not pending and `chosen` or `rebound` matches (`src/autobook/staging.py:829`), and nothing here writes to the ledger. Nothing sets the `batch`, `fx_leg`, `auto` or `unambiguous` gate, so no row can be pre-marked, ambiguity-flagged merchants included.
- **Held rows.** A row queued by a hold keeps its proposed account, and a plain `a` approves it (tried: a EUR line into a GBP source, exit 0). This is not a finding: the review shows the account and the hold's reason, the brief asks for the proposal to be kept, and the approval is the user's.
- **kNN gates and accounts.** An account is used only if both gates passed. It is then checked against the live tree, the open dates, the currency and the source account (`src/autobook/pipeline/rules.py:641`). The index takes only `observed` and `corrected` rows.
- **Money.** Amounts stay integer cents. In a split of an incoming 20.00 the destination postings summed exactly to minus the line's amount, and a 0.00 line under the split rule was queued. The only float stored is `confidence`.
- **Privacy of errors.** A refused profile is replaced by fixed text, and a refused rules file is told in the engine's own words, which quote no pattern, account or amount. No model backend or network is involved.
- **Refusal and crash.** The rules file, profiles and `[knn]` are read before the store is opened, so a refusal neither creates nor upgrades it. Admission and classification share one transaction, so a crash leaves neither.
- **Tests.** `tests/test_propose_classify.py` and `tests/test_import_boundary.py` pass here (83 tests). The new module covers the security-relevant cases: stale reviews of a changed account, split, rule ID, reason and first proposal; refusals that leave the store as it was; and error text that quotes no row data. It has no hostile-memo case. I do not raise that as a finding, since no memo text reaches the new output.

## Already with the human

Until #232 lands, a line the ledger already holds, or either side of a transfer, can be proposed as `create`, and a row approved meanwhile stays approved. The brief already puts this to sign-off and `.oss-scanner/threat_model.md` states it under *Classification cascade*. Nothing writes to a ledger yet (#38), so I do not raise it again.

<!-- pdca:leaf-complete -->
