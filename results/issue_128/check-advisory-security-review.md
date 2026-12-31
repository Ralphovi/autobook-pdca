**Attacker-reachable inputs this diff touches:** OFX line amount, currency, date and memo (a counterparty or the converter controls them; the memo selects the rule or kNN guess), ledger entries and `open` directives as loaded (the ledger's other writers), and the review file as handed back.

**No finding.** Nothing here needs a rebuild or a human decision on security grounds. The items under *Observed, not findings* are existing behaviour or limits the threat model already states.

## What I checked

I ran `tests/test_fx_gate.py` in a scratch environment: 263 passed. I also ran my own synthetic probes through `propose`, `review-file` and `decide`.

- **Approval of a leg in another currency.**
  - `decide` recomputes the gate on the saved postings with the live chart and the union of configured and staged currencies. It does not trust the stored result (`src/autobook/pipeline/review_parser.py:892`).
  - An excluded leg refuses the whole file (`src/autobook/pipeline/review_parser.py:919`), typed over or not. This holds for each part of a split, and when a leg of unknown currency stands beside it.
  - The result is compared with the one the review recorded, so a changed `open` cannot turn an old `a` into an approval.
- **Create beside an entry the user already booked.**
  - `match_held` refuses `a` whatever account is typed (`src/autobook/pipeline/review_parser.py:959`).
  - A row staged before the upgrade is covered through its queue reason (`src/autobook/pipeline/decide.py:111`).
- **An approval that stays in force wrongly.** An approved row that is left out loses its approval when the file saves other postings (`src/autobook/pipeline/decide.py:257`). The user is told by row ID.
- **Double booking through the pairing.** One approved row takes at most one held line (`src/autobook/pipeline/disposition.py:680`). In a probe with 100 approved rows and 200 held lines of one amount, 100 lines became "pending transfer" and 100 stayed `out_of_scope` and counted.
- **Forged review structure.**
  - The `FX gate:` comment is built from the chart's account names, the currency and fixed texts; no memo text goes into it.
  - A memo with a newline, a fake gate comment and a fake row produced no extra row or comment in the review. That probe's statement also had a payee name, which is what the review displayed, so it does not exercise a forged name. The diff does not change how names are rendered.
- **Unreadable stored result.** `load_fx_gate` raises on a malformed value and does not read it as "nothing held" (`src/autobook/staging.py:553`).
- **Resource use.** The repeated search and the line assignment are quadratic in lines of one amount, but small in practice.
  - 1,600 identical lines competing for one entry took 3.0 s.
  - 400 approved rows against 800 held lines took 1.0 s.
- **Privacy.** The new notices carry only counts and row IDs (`src/autobook/cli.py:514`, `src/autobook/cli.py:520`, `src/autobook/pipeline/decide.py:563`). I saw no memo, account, name or amount on standard error. The diff adds nothing to a model request.
- **Money and boundary.** Amounts stay integer cents or `Decimal`. `src/autobook/pipeline/fx_gate.py` does not import `beancount`.
- **Tests on the hostile path.** They cover typed-over accounts, split parts, a changed chart, removed sources, conversions booked by hand and stores from before the upgrade, not only the friendly case.

## Observed, not findings

- **Both sides of a transfer can still be approved by hand.** With B's `BACK +10.00` approved into A, `a` on A's `OVER -10.00`, listed as "pending transfer", is recorded (exit 0). I reproduced the same on the base without this patch, so the diff does not introduce it. With an account of unknown currency the row shows "destination currency unknown; pending transfer", and `a` is accepted too. The reason is shown to the user in both cases.
- **A row with several candidate entries can still be created beside them.** Two hand-written conversions that both fit give "ambiguous match", and `a` is accepted. The patch's threat-model text states this limit and names #299.
- **A ledger change after `decide` is not seen.** The gate at apply belongs to #38, as the threat model says.

<!-- pdca:leaf-complete -->
