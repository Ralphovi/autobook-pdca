**Attacker-reachable inputs touched:** the date, amount and currency of staged OFX lines (converter, bank; threat model input 1), and proposed postings, which later come from rules, kNN or a model (inputs 7 and 8). No memo, payee, FITID, document or credential reaches the pass. Nothing calls it yet, so every harm below is latent until #232 and #38.

## Findings

- NEEDS-HUMAN [human] — **High once wired (a transfer booked from both statements); latent today.** `src/autobook/pipeline/correlator.py:408-420` (pair needs both sides to post into each other's account) and `:443-450` (a reservation matches only the exact amount). **Input:** two honest statements plus one wrong proposal for the second side (a rule, kNN or model that calls a credit income); no attacker needed. **What goes wrong:** if the first side also carries an unsplit fee, neither mechanism fires and both rows come back `create`. **Shown by running the patched code:** `a` = A −105.00 → (B, +105.00) and `b` = B +100.00 → (Income:X, −100.00), same day, EUR, gives `a: create`, `b: create`, with one reservation for B +105.00. This follows the brief, and `.oss-scanner/threat_model.md:398-406` discloses it, so it is not a builder defect. The open point is who closes it. That text says "Until then", pointing at the amount-independent screen and apply's second check (#38). As written in proposal 0005, the §7 screen compares with *booked* entries, and the §10.3 step 3 comparison with other created rows needs either reciprocal postings or an exact amount. Neither covers these two rows when they are approved in one batch. Decide whether #38 or #298 must also screen unbooked rows amount-independently, or whether user review plus the balance assertions is the accepted defence. I did not establish whether the closing-balance assertion would always catch it; it can be deferred.

No implementation-level (`[impl]`) security finding.

## Checked, no finding

- **One bad line stopping the batch.** Dates at both ends of the calendar are clamped (`correlator.py:378-386`), and an amount outside signed 64-bit cents is not reserved (`:347`). Both are tested with an unrelated row that must still be decided.
- **Both sides of a recognised pair kept.** Reciprocal pairs keep at most one side. Ambiguous groups, rings and disagreeing amounts queue. Results do not depend on input order for the chain and ring cases, which the tests permute.
- **Ineligible or unmapped side.** It is never kept, and its counterpart is queued both through the pair (`:431`) and through the would-be reservation (`:359`). The unequal-amount pair is now tested for both kinds.
- **Queued first side, second side proposed elsewhere.** The second side stays `create`, for example when the first is "ambiguous transfer". I reproduced this. It is the brief's rule that a queued row holds no reservation, and it is disclosed in the threat model. The first side is not create-eligible, so the pass itself does not propose both.
- **Money.** Integer cents throughout; no float, no SQL sum. Currency is part of the line key and the reservation.
- **Staging write.** Parameterised SQL on `transfers_pending` only. It is a delete and insert inside the caller's transaction, and rollback is tested. Like the other store writes, it relies on the caller holding that transaction.
- **Privacy.** Queue reasons and the `ValueError` at `:329` are fixed text, with no account, amount or memo. Fixtures are synthetic. No new import, network use or subprocess.
- **Resource use.** Cost grows roughly quadratically with the rows per account. 4,000 mutually matching or chained rows took at most about 1.5 s here, which is not a practical concern at personal-statement size.
- **Gate evidence.** `gate-logs/C4-verify.log` shows red without the fix (56 of 158 failed) and green with it. I did not re-run the suite.

<!-- pdca:leaf-complete -->
