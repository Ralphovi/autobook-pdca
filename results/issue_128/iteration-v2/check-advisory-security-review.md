**Attacker-reachable inputs this diff touches:** OFX memo text (threat model input 1, written by any payer or biller), which picks the rule or kNN neighbour the gate judges; OFX amounts and currencies; the review file as handed back (input 5); and ledger entries written by others (input 4), through the early-match search.

No Critical, High or Medium finding. I ran the patched code with synthetic data on the host. One item needs a human decision; one Low item is for information.

## Findings

- NEEDS-HUMAN [human] — **Low** (closest fit: nothing is booked wrongly). `src/autobook/pipeline/disposition.py:434`, `src/autobook/staging.py:1519`, `src/autobook/cli.py:511`: **counterparty text can now take a bank line out of the review, and nothing says which line.**
  - *Input and who controls it:* the memo of an incoming payment, written by the payer.
  - *What goes wrong:* if the memo matches a deciding rule whose target is an account in another currency, the row becomes `out_of_scope`. The review omits it, and the user sees only a count on standard error. Before this patch such a row was queued and listed.
  - *Shown by:* a rule with pattern `^TOPOUND(?!\w)`, no `sign`, and target `Assets:Pound` (GBP), and a line of +50.00 EUR on a EUR account with memo `TOPOUND HELLO`. The row is `out_of_scope` and not in `review-file`. The only trace is `note: 1 bank line(s) Autobook cannot book; book them by hand`.
  - *Limits:* it needs a rule of the user's that matches the text and does not restrict `sign`.
  - *Decision:* the brief chose this on purpose (Open question 1, #299), so it is not a builder defect. The threat model says out-of-scope lines are "recorded and shown as skipped". Decide whether a bare count is enough until #299 ships, or whether the two must ship together.

- **Low**, for information, no rebuild asked. `src/autobook/pipeline/disposition.py:541`: **the repeated search can grow about cubically with the statement.**
  - *Input and who controls it:* the number of same-amount lines, which a counterparty can raise with many tiny payments.
  - *What goes wrong:* each round drops one line per contested entry and then searches every remaining line again. Each search also rebuilds the claim list (`src/autobook/pipeline/correlator.py:162`). The staging transaction stays open throughout.
  - *Measured:* n lines of -0.01 EUR that share one matching entry and that a rule leads into a held account, plus n ordinary lines that each match their own entry, all on one day:

    | n | `propose`, lines held by the gate | same lines, rule into an expense account |
    | --- | --- | --- |
    | 200 | 1.28 s | 0.11 s |
    | 400 | 5.1 s | 0.26 s |
    | 800 | 36.2 s | 0.72 s |

  - *Limits:* the loop always ends, and ordinary statements have few lines that share one entry. With no matched lines beside them, 1600 held lines took 2.8 s. The threat model's scale has no entry for resource use, so Low is my nearest reading.

## Checked, no finding

- **Approval of an excluded leg.** `a` is refused (exit 5) for a typed account, a split part and an unchanged guess. Typing a GBP account over a row already matched in the ledger is refused too.
- **Unknown currency typed over.** The row stays `pending` with no approval, also over a matched row. `corrected()` reads only `approved` and `applied` rows, so the kept edit does not enter the kNN index.
- **Result changed since the review.** The comparison with `reviews.gate_results` comes before the refusal, and the row is left as it was. The memo cannot affect that comparison: it uses only account, currency and result.
- **Creating beside a held entry.** `match_held` is read from the staged row, so an older review cannot get round it, including on the first run after the upgrade.
- **Still approvable beside an entry.** I confirmed that `a` is accepted with several candidate conversions, and with an expense account typed over a matched row. Both are documented limits tracked in #299 and #38, so I do not raise them.
- **Money.** The gate adds integer cents, or `Decimal` built from the contract's amounts. No float is involved.
- **Privacy.** The new notices on standard error hold only counts, row IDs and fixed text. The gate comment names an account only inside the private review file, through the existing escaping. No new log or model path.
- **Stored gate result.** `load_fx_gate` raises on a malformed value and never reads it as "nothing held". `may_premark` refuses any row with a held leg.
- **Schema upgrade.** Version 6 only adds two nullable columns. `decide` reads an older store without upgrading it.
- **Boundary.** `fx_gate.py` imports only the standard library and `autobook.contracts`. No new dependency, program or network access.
- **Tests.** `tests/test_fx_gate.py` covers the hostile paths that matter: typed-over accounts, stale reviews, entries that turn up later, and memos under an ambiguity flag. The frozen gate logs show C4-ci and C4-verify passing; I did not re-run the full gate.

<!-- pdca:leaf-complete -->
