# Security review (advisory): issue 317

**Attacker-reachable inputs this diff touches:** the saved review file (item 5: the typed account or split, stored in `human_correction` and now read back by `propose`), and OFX line facts (item 1: amount, date and currency, which decide which ledger entry is searched for and matched). Ledger entries (item 4) feed the same search. No model, paperless or rule-pack input is touched.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a row booked twice, is High on the scale; rated down because the user must still mark `a`, the row is queued, and the writer is not built) — `src/autobook/pipeline/disposition.py:812`: **on a source account that is no longer configured, a kept edit removes the refusal to create beside an entry the gate holds, and nothing replaces it.**
  - **Input and who controls it:** a statement line of A, an account the user typed for it, and an entry already in the ledger that may be the same payment. No attacker is needed: the user removes or renames A in the configuration while the row is pending.
  - **What goes wrong:** the `passed_over` branch is taken before the `held_back` one, so the row never gets `match_held`. The replacement warning, `_NOT_THE_TYPED`, is set only where `line.source_account in configured` (`:813`). Even if it were set, `_disposed` would drop it, because a hold replaces the whole reason (`:590`). The review says only "queued: the source account is not configured", and `a` is accepted.
  - **What it contradicts:** the patch's own threat-model text says "the queue reason is the only warning". The existing text says the search on such a source exists "so that `decide` creates nothing beside one the gate holds".
  - **Reproduced** with the helpers of `tests/test_propose_typed_over.py`: `world.configure(A, B); world.start(); world.keep(B); world.configure(B)`, then book `POUND_ENTRY` (or `ABROAD_ENTRY`) on 2026-01-10, `world.again()`, and mark X `a` in a new review.

    | | `match_held` | Review comment about the entry | `decide` with `a` |
    |---|---|---|---|
    | Without `keep(B)` | 1 | "an entry already in the ledger may be this line, so a is refused …" | exit 5, still `pending` |
    | With `keep(B)` | NULL | none | exit 0, `approved` to B |

  - **Fix:** for a source that is not configured, either keep `match_held` where `held_back` refuses the entry, or show the `_NOT_THE_TYPED` text beside the hold's reason.
  - **Test gap:** the only test of an unconfigured source, `tests/test_propose_typed_over.py:958`, has no entry in the ledger. Add the case above for both entries.

## Checked, no finding

- **Approval without the user:** a kept edit is only proposed. `review_file.py` drops `method` for it, so it is never pre-marked `a`. The new `propose` raises `revision`, and the older review exits 3 (covered by the first test).
- **Silent second booking on a configured source:** an entry that does not move the typed account queues the row with a fixed reason, whichever line comes first. An entry that the gate holds and that does move the typed account still sets `match_held`, and `a` is refused.
- **An entry that moves the typed account but is taken by an earlier line** leaves the row a plain `create` with no warning (I ran this). Rows without an edit behave the same way, and the threat model already lists it under *Limits* ("a new line with an earlier date can take a match nobody has confirmed"), so it is not raised.
- **Money:** split amounts stay integer cents through `load_saved` and `dump_splits`. The new code only compares `Decimal(m.amount)` with zero. No float is added.
- **Privacy:** the new queue reason is fixed text and engine codes, with no account, memo or amount. `human_correction` has `repr=False` in `ProposalColumns`. No new output, log or model path is added. Test data is synthetic.
- **Termination:** each repeat of the search loop needs a refused row, and that row leaves the loop. Extra passes need edits the user typed, so a statement file alone cannot cause them.
- **What was run:** the reproduction and the comparison without an edit, on copies in this sandbox with `beancount` and `scikit-learn` installed. The bundle's own 59 tests were not re-run in full; `gate-logs/C4-verify.log` shows them green with the fix and red without it.

<!-- pdca:leaf-complete -->
