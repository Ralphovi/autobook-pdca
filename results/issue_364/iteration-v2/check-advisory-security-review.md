**Attacker-reachable inputs this diff touches:** amount, sign, date and currency of OFX lines (converter or bank), and the memo only through the rule or kNN guess it triggers (counterparty). A split the user typed and `decide` kept also reaches the new code; that is trusted intent, but it matters below.

One finding. It is a case the new hold does not cover, not a regression: before the patch the same line was a `create` too.

- NEEDS-HUMAN [human] — **High by class (a transfer booked from both statements); narrow reach.** `src/autobook/pipeline/disposition.py:1416`. **The hold uses the sign of the whole held line, not the direction of the leg into the other account.** When a split part runs against its line, the real other side stays a `create` and an unrelated line is held instead.
  - **Input and who controls it:** a split the user typed with parts of mixed sign, kept by `decide`, on a row the gate later holds. No attacker is needed. Rules cannot produce it, because their fixed parts must be positive.
  - **Reproduced** in a scratch copy, synthetic data: G's `open` names `EUR,GBP` and G is not configured yet. A has a -10.00 EUR line. The user types the split `15,00 Expenses:Food` / `-5,00 Assets:Pound` and marks it `a`; `decide` keeps the edit and leaves the row pending. G is then configured as a source, and its GBP statement has -4.00 and +4.00 lines that a rule books to income.
  - **Result:** the row of A is `queue`, "possible FX leg", with an *FX leg* into G. Money leaves G, so the -4.00 line is the possible other side, yet it is `('create', None)`. The +4.00 line is queued as "counterpart not bookable". If the user books A by hand and also approves the -4.00 line, G's movement is booked twice.
  - **Limits:** if G is already configured, `decide` refuses the split (exit 5), so this needs a source added after the edit was kept. The row still shows `?`, and no writer exists yet (#38).
  - **Decision needed:** the brief and proposal 0005 §7 (`docs/design/proposals/draft/0005-beancount-ledger.md:1265`) say "every opposite-signed line", which the code follows literally. Either take the direction from the leg's net amount (`gated(pid).postings` has it, `fx_gate.Leg` does not) and add this case as a test, or record it as a limit beside those in `.oss-scanner/threat_model.md`.

**Checked, no finding**

- **The High finding of round 1 is fixed.** `kept` is computed before the new hold, and a line the held row would have reserved stays "pending transfer". `tests/test_fx_gate.py:3330` covers the one-way shape, both with B's line ruled to an income account and with no rule for it.
- **An outdated review cannot approve a newly held line.** I took a review, staged the EUR statement, then ran `decide` with the old file: exit 3, nothing recorded, row still pending. `CLASSIFIER_VERSION` is raised as well.
- **The review shows the reason.** The held line appears as `?` with "queued: counterpart not bookable". The user can still mark it `a`, as with the existing queue reason of that name.
- **Edited rows are still warned.** A pending row with a typed account keeps its proposal and is told the new reason.
- **Booking by hand works as intended.** With an entry moving -100.00 EUR and 85.00 GBP in the ledger, A's line is counted as "may be in the ledger already" and G's line is queued for confirmation. Neither becomes a `create`.
- **A hostile memo fails safe.** A memo that triggers a rule into G can only move G's nearby lines from `create` to `queue`. It approves nothing and changes no amount or account.
- **Resource use is in proportion.** The new scan compares held lines with lines of the other account. Called directly, it took 0.3 s for 2,000 × 2,000 lines and 1.3 s for 4,000 × 4,000, all in one window.
- **Money and privacy.** Only integer signs and dates are compared. No float, rate or cross-currency amount comparison is added. The queue reason is fixed text, nothing new is logged or sent, and the fixtures are synthetic.
- **Attacker-reachable test coverage.** The tests cover the window edges, same-sign lines, other accounts, either staging order, guesses, discarded destinations, and matched or already queued lines. Only the mixed-sign split above is missing.

**Limits that are already settled, not raised:** a line of G approved before the EUR line arrives stays approved (out of scope in the brief, now stated in the threat model), and a row held only for its candidate entry's postings holds no line of G (decided at Plan).

**How this was checked:** I ran targeted probes in a scratch copy of the target. I did not re-run the full gate; its result is taken from `gate-logs/`.

<!-- pdca:leaf-complete -->
