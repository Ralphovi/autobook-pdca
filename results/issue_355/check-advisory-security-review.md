**Attacker-reachable inputs this diff touches:** OFX file contents (threat model input 1: line dates, amounts, currencies, closing balance and, indirectly, memos through the rules that decide what an older row holds) and the loaded ledger entries (input 4). They reach the new admission check `_opening` / `_booked_later` and a new line on standard error. No model, pack, paperless or ledger-write path is touched.

## Findings

No Critical, High or Medium finding. Two Low ones. The threat model's scale names neither class. I rated them Low because both fail closed and nothing wrong is booked or leaked.

- NEEDS-HUMAN [human] — **Low, `src/autobook/pipeline/admission.py:1437`: a correct first statement over a correct ledger is rejected when an equal payment recurs across the period start.**
  - **Input:** ordinary bank lines; no attacker needed.
  - **What goes wrong:** the bank booked -15.00 on 30 December, before the period, and the user entered it on that day. A second, separate -15.00 falls on 3 January and is not in the ledger yet. The December entry is then the only `match_existing` candidate of the January line, so it is taken out of a ledger balance that was right.
  - **Shown by** (run in a scratch copy, with this patch's test helpers): `ledger(world, OPENED, EARLY)`, then `january("970.00")`. It exits 7 with "the ledger has 985.00 EUR (1000.00 EUR without the entries that the bank booked later), the statement opens with 985.00 EUR, difference -15.00 EUR".
  - **Why it matters:** the raw balances agree, yet the message states as fact that the bank booked the entry later, and the documents tell the user to correct the ledger. That invites a wrong edit to a right ledger. The user cannot overrule it in review either, because nothing is staged. Booking the 3 January payment by hand gets the statement admitted (also run).
  - **Why this is for a human:** the code follows proposal 0005 §5 as written, and `test_an_entry_dated_before_the_period_is_taken_out` pins this exact rejection. The choice is whether to keep the rule, also accept a statement that agrees without the adjustment (which weakens the check), or only word the message as a guess and name the way out.

- **Low, `src/autobook/pipeline/disposition.py:383` (called through `admission.py:1511`): quadratic work inside the store's write transaction.**
  - **Input:** the number of lines in an OFX file, controlled by the driver or converter.
  - **What goes wrong:** `passed_over` reads and rebuilds every open proposal again for each searched line that has one candidate. The cost is those lines times the open rows, all under `BEGIN IMMEDIATE`.
  - **Shown by:** n staged lines of -15.00 on 3 January, the test file's `CONVERTED` entry (which is never claimed, so every line finds it), then a one-line statement for 1 to 2 January. With a closing balance the second call took 0.7 s, 2.7 s and 10.7 s for n = 500, 1000 and 2000. Without one it took at most 0.1 s.
  - **Reach:** it needs thousands of lines with a candidate within five days of the period start, so a normal statement is not affected. Reading the open rows once per call would remove it. Not worth a rebuild on its own.

## Checked, no finding

- **Partial admission:** `_opening` runs before `store.admit` and before any recheck is written (`admission.py:456-475`), so a rejected statement stages nothing. It runs after every other rule, so their reasons and holds stand.
- **Ways round the check:** a periodless first call, a retried file, a balance dated after its period, an uncovered day, an older month handed over later, a second currency, and a bookmark that is invalid or in another currency. Each is either compared or exempt for a reason the brief and the threat model list.
- **Money:** integer cents throughout. `_money` uses `divmod`. The ledger sum reuses the exact, bounded `_moved_cents`, and a balance that is not whole cents rejects the statement.
- **Privacy:** the account, day and balances go to standard error only for the two new reasons. The stored reason and `--json` carry the fixed text (`hand_over` in the new tests asserts it). No memo, payee name, bank ID or path is in the detail. The brief decided this exception and the threat model records it, so I do not raise it, though a driver that keeps standard error will also keep balances.
- **Boundary and SQL:** `beancount` stays inside the ledger package. The new f-string SQL interpolates only the constant `_CREATES`; the values are bound.
- **Order change:** `return_skipped` now runs before admission, still in the one transaction, so a refused call rolls it back.
- **Tests:** the new tests cover rejections as well as the friendly path. `tests/test_opening_balance.py` passes in my scratch copy (79 passed), and the frozen C4 logs show red without the fix and green with it. Fixtures are synthetic.

<!-- pdca:leaf-complete -->
