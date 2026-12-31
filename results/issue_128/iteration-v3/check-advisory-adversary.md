# Adversarial review: issue 128, FX-leg gate

I ran everything on scratch copies of `$PDCA_TARGET`, in my own venv (Python 3.14, beancount 3.2.3). The target was not changed.

**Verdict: the evidence holds, but the fix has one concrete failing case.**

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:607` (with `:680`, `src/autobook/pipeline/correlator.py:385` and `src/autobook/cli.py:514`): **a line that is already the other side of a transfer Autobook will book is hidden, and the user is told to book it by hand.**
  - Input: `Assets:Checking` has a -10.00 EUR line that a deciding rule books to the GBP source. `Assets:Savings` has a +10.00 EUR line that a rule books to `Assets:Checking`. Both are proposed in one run.
  - Result: the Savings row is `create` and reserves Checking's -1000 line. The Checking row is `out_of_scope`, and stderr says `1 bank line(s) Autobook cannot book; book them by hand`.
  - I followed that advice, ran `propose` again and marked the Savings row `a`. `decide` exits 0 and approves it. The -10.00 is then in the ledger once by hand and approved a second time.
  - The same happens where the Savings row was approved in an earlier run.
  - This is a regression. With the production change reverted and the destination's `open` naming GBP only, the Checking row is `queue`, "pending transfer", and is in the review.
  - Cause: a gated row is passed as `eligible=False`, so neither the pairing nor `_behind_approved` looks at whether another row reserves its line. The counterpart is only held when the *held* row's own postings name it.
  - Brief case 6 says B's matching line is queued "counterpart not bookable", not created. The tests cover only held rows whose own postings name B (`tests/test_fx_gate.py:527`, `:548`).
  - Either queue the create that reserves a held row's line, or keep the reserved row out of `out_of_scope` and out of the "book by hand" count. Add a test for the pending and the approved case.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/fx_gate.py:139`: **no test covers the "worst leg" of a row with mixed results.** This is the rule that stops an FX leg from being approved.
  - I changed `any(...)` to "all legs are excluded". The suite stayed green (3941 passed; `tests/test_import_boundary.py` left out, because it does not import in my environment).
  - Under that mutant, a guessed split with one part to the GBP source and the rest to an account whose `open` names no currency is queued as "destination currency unknown", and `a` on it exits 0. The real code correctly exits 5.
  - `test_every_part_has_its_own_result` (`tests/test_fx_gate.py:456`) uses two *unknown* legs, so it cannot tell the two apart. Add a split with one FX leg and one unknown leg, for a deciding rule and for a guess with `a`.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:148`: **no test covers `decide` using the currencies staging holds.**
  - I replaced `store.held_currencies()` with an empty mapping. The same suite stayed green (3941 passed).
  - Under that mutant, typing an EUR row over to a source that is configured EUR only, but has an admitted GBP statement, exits 0 and approves it. The real code exits 5.
  - The existing test of that union (`tests/test_fx_gate.py:417`) stops at `propose`. Extend it to a typed-over account in `decide`.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/fx_gate.py:89`: **no test shows that a liability account is ever held.**
  - I removed `"liabilities"` from the root check. The same suite stayed green (3941 passed).
  - The only liability in the tests is `Liabilities:Card`, whose `open` names EUR (`tests/test_fx_gate.py:62`), so it passes the gate either way. Brief case 3 names liabilities explicitly. Add a GBP-only card, and one with no currency.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:288`: **the brief's *Impact* section understates what changes in books with one currency.**
  - It says only rows *a rule books* into an account without a currency are affected, and "Other rows in such books are not affected".
  - In fact, a line the user already booked by hand into such an account (a cash account opened without a currency) also loses its automatic match. Without the change it is `match_existing`. With it, the row is `queue`, "an entry already in the ledger needs your confirmation".
  - `decide` then refuses `a` on it, and nothing can confirm the entry until #299. The user can only mark it `s`, leave it at `?`, or add the currency to the `open` directive.
  - The code follows brief case 7, so this is not a builder defect. Please decide whether to ship it before #299, and correct the impact text in the PR.

## Tried and could not refute

- **Red to green.** `tests/test_fx_gate.py` has 108 passed with the fix. With the production files reverted, 99 fail and 9 pass, all inside test bodies with no collection errors. The tests drive `cli.main` and read staging with SQL, so they exercise the production path.
- **Gate evidence.** `gate-logs/C4-verify.log` and `gate-logs/C4-ci.log` agree with `check-gates.json`.
- **A conversion booked by hand.** `a` is refused when one such entry fits the line, also when two lines wait for the same entry. With two such entries the row is "ambiguous match" and `a` is accepted. The brief limits the refusal to exactly one candidate, so I do not count that against the patch.
- **An older review after the `open` directive changed.** Without a new `propose`, the row is left out and the rest of the file is recorded. After a new `propose`, the file is refused with exit 3.
- **A source removed from the configuration**, with its account also closed in the ledger or missing from it. `propose` exits 0 and the rows keep a sensible state.
- **Other mutants.** I tried 26 plus a control. Those not reported above were caught, make no difference to behaviour, or are minor.

<!-- pdca:leaf-complete -->
