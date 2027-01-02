**Attacker-reachable inputs this diff touches:** the OFX file's lines, period and closing balance (threat model, *Where untrusted input enters*, item 1). They now decide a comparison with the ledger, and two reasons print values on standard error. The ledger is read for its balance only (item 4; trusted once the load guards pass). Memos and names reach none of the new code.

## Findings

- NEEDS-HUMAN [human] — **A statement rejected for its opening balance is admitted on the next handover, with the ledger unchanged, once a later month was admitted.** No severity: the threat model's High item covers only the cases its admission bullet compares, and that bullet exempts this one. `src/autobook/pipeline/admission.py:1412` skips the check as soon as any admitted statement states a balance that can anchor.
  - **Input and who controls it:** two ordinary OFX files from the driver, and a driver or user who hands a rejected file over again. No attacker is needed.
  - **Shown by:** I ran this through `autobook propose` on synthetic data. The ledger holds only an opening entry of 985.00 EUR, dated 2026-01-10. Hand over January (one line of -15.00, closing 985.00) and February (one line of -20.00, closing 965.00) in one call. January is rejected ("the ledger has 0.00 EUR, the statement opens with 1000.00 EUR") and February is admitted. Hand the same January file over again without touching the ledger: exit 0, admitted.
  - **What goes wrong:** January's -15.00 is then proposed on top of an opening entry that already includes it. If the user approves it, the ledger is 15.00 off the bank, which is what the check exists to stop. The refusal is lost without a message.
  - **Why a human:** the code does what the brief says, and the human confirmed that an older statement arriving later is not judged (*Open questions*, 2). The brief does not say that this also lets through a file the check has just refused. Either accept that and write it down as a known gap, or judge again a file whose recorded rejection is this reason. If this is already among the deferred findings, it needs no second decision.

No implementation defect found for the builder.

## What I checked, without a finding

- **Private data:** the values go only into `Outcome.detail`. `_describe` (`src/autobook/cli.py:798`) leaves it out of `--json`, and only `exc.reason` is stored. A mismatching statement with a marked FITID, name and memo showed none of them on standard error. The account, day and amounts shown there are the exception the human confirmed, and the threat model now states it. The second judging in `_scan_rejected` cannot attach these values to another reason: it takes a detail only with failing balance pairs, which the new rejections never carry.
- **Whole or nothing:** `_opening` runs before anything is staged and only reads. A periodless first call is still rejected whole on a mismatch. Moving `return_skipped` ahead of admission stays inside the one transaction, so a refused run rolls it back.
- **Money:** integer cents and exact `Decimal` sums throughout, no float. A balance that is not whole cents rejects the statement.
- **Extreme input:** lines and a closing balance at the 64-bit limits, and a period ending 9999-12-31, are rejected cleanly with correct figures. A period from 0001-01-01 is covered by the patch's own test, which passes.
- **Taking an entry out of the balance:** each entry is taken out once, and claims of other rows count. A payment that recurs at the same amount just before the period can make a right ledger be refused (985.00 in the ledger and in the statement, rejected). That follows from the rule in proposal 0005, fails closed, and the message shows the adjusted balance. Booking the January payment resolved it in my run.
- **Resource use:** one mismatching file took 0.30 s with 2,000 lines and 1.01 s with 4,000; without a closing balance, so not judged, 0.31 s and 0.81 s. 48 mismatching files over a ledger of 10,000 entries took 1.12 s. I have no timings of the unpatched code.
- **Tests:** `tests/test_opening_balance.py` passes here (48 tests). It covers the rejecting cases as well as the friendly ones: claims, currencies, coverage gaps, bookmarks and re-handover after a correction. It has no case for the finding above.

<!-- pdca:leaf-complete -->
