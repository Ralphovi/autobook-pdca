Attacker-reachable inputs this diff touches: OFX line facts (amount, date, order; bank or converter), entries saved by the ledger's other writers, and the review file as handed back (the account or split the user types, now replayed from `human_correction` by `propose`).

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a transfer booked twice, is High on the scale; rated down because the user must still mark `a` and the row is queued) — `src/autobook/pipeline/disposition.py:767` and `:776`: a row with a kept edit can be told that the ledger's entry "does not move the typed account" while an unclaimed entry that **does** move it is in the window.
  - **Input and who controls it:** two statement lines of equal amount on one source (bank or converter), and two hand-written ledger entries. No attacker is needed.
  - **What goes wrong:** a row enters `elsewhere` on the claims in force in that pass of the loop. If an earlier line holds the right entry in that pass and is then refused itself, the entry is freed. The row in `elsewhere` is excluded from the re-search (`:773`), and its reason is fixed at `:776`. The final loop (`:793`) searches again only rows with no result. The queue reason is the only warning until #299, and here it steers the user towards the duplicate: "not my transfer, so approve". The base rule for two free entries is "ambiguous match".
  - **Reproduced** on the patched source with the patch's own `Books` helper, synthetic data only:
    ```python
    world.start(("OTHER LINE", -1000, 3))         # X is on the 10th, same amount
    world.keep(B); world.keep(FUN, "OTHER LINE")  # two kept edits
    world.book(6,  (A, -1000), (B, 1000), narration="moved")    # X's transfer, in both windows
    world.book(10, (A, -1000), (FEES, 1000), narration="fees")  # in X's window only
    world.again()
    assert world.proposal_of() == ("queue", "ambiguous match", B)   # fails: ELSEWHERE
    ```
    Nothing claims "moved" after the run, yet X gets the `ELSEWHERE` text. `a` on the unedited row then gives `approved` with B, a second A to B booking. Without "OTHER LINE", the same ledger gives "ambiguous match".
  - **Fix direction:** once the loop settles, search each `elsewhere` row again by itself against the final `claims`, as dropped rows are, and use the fixed text only if the one candidate left still fails `passed_over`.
  - **Test gap:** `test_the_entry_is_told_of_whichever_line_comes_first` and `test_two_entries_that_earlier_lines_take_are_told_of` cover other lines that keep their match. None covers an earlier line that is itself refused and frees its entry.

## Checked, no finding

- **Approval:** `propose` writes no `approved_*` column or `status`. A row proposed with an edit is never pre-marked, because `_from_staging` drops `method` for it. A review older than the new proposal is refused with exit 3 (tested).
- **Typed account no longer usable:** closed and wrong-currency accounts are queued with the engine's code. Typed accounts pass the FX-leg gate as a guess, so they are never `out_of_scope`.
- **`match_held`:** it is not set for an entry that does not move the typed account, as designed. It is still set, and `a` refused, for a gate-held entry that does (tested).
- **Record of the edit:** I read `_carried` for withdraw, skip, reject, confirm and rebind. `proposed` comes from the record, not from the user's own proposal, and counting needs `typed_over`, so replaying an edit does not inflate a rule's corrections.
- **Money:** split parts stay integer cents, and the source movement is compared as `Decimal`. No float was added.
- **Privacy:** the new queue reasons are fixed text. `human_correction` is kept out of the dataclass `repr`. Nothing new reaches a log or a model adapter, and the fixtures are invented.
- **Memo text:** no new memo path into the review file. Whether a row is an edit comes from staging, not from what the text looks like.
- **Accepted limit, not raised:** approving a typed account beside an entry of the same amount can book twice. The human settled this in the brief (*Open questions*, 3), and it is recorded in the threat model against #299 and #38.

Verification: the patch's 47 tests pass in a scratch copy, and the reproducer above was run there.

<!-- pdca:leaf-complete -->
