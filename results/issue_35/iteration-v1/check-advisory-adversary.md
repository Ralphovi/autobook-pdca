# Adversarial review: issue 35, reader `existing` contract

I tried to refute the evidence, the fix and the verdict. The evidence holds up. The fix has one real gap, which comes from the brief's flag rule rather than from the code.

- **Evidence: re-run independently, holds. Informational, not NEEDS-HUMAN.** The gating C4-verify row is `unverifiable`, and its log shows why: the harness ran `pytest -m "not applier"`, and the target's `--strict-markers` (`pyproject.toml:158`) rejects the unknown `applier` marker, so pytest exited with status 4 before any test ran. That is a harness or environment fault. It says nothing about the fix. I re-ran both legs myself in a scratch venv (beancount 3.2.3, Python 3.14):
  - **Green:** `tests/ledger/test_existing.py` gives **64 passed**.
  - **Red:** on a copy of the target with `src/` reverted to the pre-fix base, the same 64 tests **all fail**. The cause is `AttributeError` at call time, not a collection error.

  The module imports only existing modules (`tests/ledger/test_existing.py:19-20`) and goes through the production path: `reader.read(...).existing(...)` at `:125-136`, not a re-implementation. The assertions are pointed rather than tautological. For example, `:270` runs the request under a caller context with `prec=4`, which pins the exact-sum context at `src/autobook/book/reader.py:742`. `:421-434` pins "a security declaration wins over currency inference". `:535-553` uses a pad entry that even carries a valid ID. The one unwarranted claim in `check-gates.json` is `"overall": "pass"` while a gating red→green row says it asserted nothing. The red→green I reproduced backs the verdict, but the gate itself did not.

- NEEDS-HUMAN [human] — **A transaction the user wrote with a flag other than `*` or `!` is silently left out of every section, so its movement can be booked twice.** The cause is the allowlist at `src/autobook/book/reader.py:769`, together with `src/autobook/contracts.py:111-112`. Beancount's lexer accepts any of `! & # ? % P S T C U R M` as a transaction flag. I probed the reader with a ledger holding `2026-03-02 # "x"` (and in turn `?`, `%`, `&`, `M`, `R`), moving `Aktiva:Girokonto` by `-42.90 EUR`:
  - Every one of these ledgers **loads clean**.
  - Each gave **0 candidates** for a `-4290 EUR` search on that account in the window. The same entry flagged `*`, `!` or `txn` gives 1.

  So `match_existing` (#36) would find nothing, and the line would be created a second time. That is the rubric's *Double-booking* class. The same filter also drops such an entry from `ids`, `screen` and `settlement`. If the user re-flags an Autobook-created entry `?` or `#`, its ID vanishes from `ids`: idempotency then sees it as removed, and the §7 screen and §18.1 settlement evidence go blind to it. The brief's principle is "every transaction someone wrote" (brief §Eligible transactions), but its rule is "`*` or `!`". These diverge, because only `P S T C U` (plus `M`) are loader flags, and a user can type even those.

  The builder followed the brief literally, so this needs a human scope decision. Options:
  1. Exclude only the loader's own flags and carry the flag text, which widens `EntryFlag`.
  2. Have the reader refuse or report a hand-written transaction with an unhandled flag on a searched account, so the failure is loud rather than silent.
  3. Explicitly accept the gap and document it.

- **Fix: other attempts I could not turn into a failing case.** None of these is NEEDS-HUMAN.
  - **Numbers and JSON round trip.** I ran edge ledgers through `existing()` plus a JSON round trip, and all came out exact, with no float and the right `amount_cents` or `null`:
    - zero and negative-zero postings;
    - posting flags, tags and links;
    - a total cost `{{…}}`;
    - a sub-cent `1E-7` amount;
    - a 32-digit amount (rounded at load by the existing `_LOAD_CONTEXT`, `reader.py:288`, before this diff);
    - an entry with no narration.
  - **Net movement.** The sum and sign logic (`reader.py:742-749`, the occurrence sign test) is correct for `-100 +20` and for net zero.
  - **Trade evidence.** The flag (`reader.py:848-873`) matches all five §18.1 branches, and each branch is isolated by its own test case.
  - **Contract invariants.** `ids` counts and screen counts are cross-checked in `ExistingContract.__post_init__`.
  - **Corpus refactor.** `_cents`, now `abs(whole_cents(...))`, keeps the corpus behaviour unchanged, and the full gate passes with 2396 tests.
  - **Bookmarks.** Version 1 has no bookmarks. The brief already raises this as its own NEEDS-HUMAN (Open question 2), so I have not filed it again.

<!-- pdca:leaf-complete -->
