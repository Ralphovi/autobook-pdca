**Attacker-reachable inputs touched:** the OFX statement file (period, closing balance and its date, line dates, amounts and keys), controlled by the bank or converter; and the ledger files, including what a plugin returns, through the new balance query. Both feed the new check `_opening` in `src/autobook/pipeline/admission.py`.

No finding that breaks a property of the threat model, and no NEEDS-HUMAN item. The patch makes admission stricter; I found no input that gets a statement past the check outside the exemptions the threat model lists.

- **Low (documentation only)**, `src/autobook/pipeline/admission.py:1437`: after an adjustment, standard error shows a further amount, the ledger's balance "without the entries that the bank booked later". The exception at `.oss-scanner/threat_model.md:216` lists only the ledger's balance, the derived opening balance and their difference. The input is a ledger entry dated before the period that one statement line matches, plus a closing balance that still disagrees. It goes to the same user on the same stream and discloses nothing new in kind, so it needs no rebuild; naming it would make the exception exact.

**What I checked** (by reading, and through `autobook propose` on synthetic data where marked *run*):

- **Refused means nothing staged.** `_opening` runs before `store.admit` (`src/autobook/pipeline/admission.py`, `_judge`) and only reads staging. A periodless first call still goes through `_all_or_none`. The rejected row holds only the fixed reason and no balance (*run*).
- **Bypass by dates.** A closing balance dated before the period is rejected earlier (`BALANCE_BEFORE_PERIOD`, `src/autobook/pipeline/admission.py:1040`), so it cannot become an anchor unjudged. One dated after the period never anchors, so the next balance that can be compared is judged over the whole run.
- **Extreme values** (*run*). Lines and closing balances at both ends of the 64-bit cents range, and a period on 9999-12-31, neither crash nor wrap. A 97-digit ledger amount stops the call with exit 2 and nothing recorded; a 5000-digit one is a ledger load error. `_moved_cents` bounds the magnitude before `int()`, so a plugin's huge exponent cannot hang the new query.
- **Money.** Integer cents or `Decimal` under `_SUM_CONTEXT` throughout; `_money` uses integer arithmetic. No float.
- **Disclosure** (*run*). A memo and name carrying marker text and an encoded newline reach neither standard error nor `--json`. The account, day and balances appear on standard error only, which is the exception the threat model now states and the brief records as confirmed by the human. `_describe` in `src/autobook/cli.py` still leaves the detail out.
- **Transaction order.** `return_skipped()` now runs before admission but inside the same transaction, so a refused call rolls it back.
- **Resource use** (*run*). 80 rejected first statements over a 5000-entry ledger, with older open rows to search, took 0.85 s, against 0.20 s for one. A statement of 3000 distinct lines, all inside the search window, took 7.1 s. A profile puts most of it in the reader's existing `_candidates` scan (`src/autobook/book/reader.py:1014`), which grows with searches times ledger entries. `propose` already runs that scan for every admitted line, so the patch repeats a known cost for the lines near the period's start rather than adding a new kind. I did not time the unpatched code.
- **Tests.** `tests/test_opening_balance.py` passes here (65 tests). It covers the hostile direction as well as the friendly one: mismatches, claims held by other rows, duplicate IDs and contents, a balance not in whole cents, and the stored reason and `--json` holding fixed text only.

**Not covered:** the kNN index was not configured in my probes. `claims_before` rebuilds it for each judged statement that has older open rows, so the timing above does not include that cost.

<!-- pdca:leaf-complete -->
