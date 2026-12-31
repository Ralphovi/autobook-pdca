Attacker-reachable inputs this diff touches: **the raw memo, amount, currency and date of every staged OFX line** (payee or bank controlled). They now reach the normaliser, the rule engine and the kNN index on each `propose`. Local, user-controlled inputs also touched: `rules.toml`, the normaliser profiles, the `[knn]` table, ledger narrations (as the corpus), and earlier review corrections (as index rows).

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale (a transfer from both statements, a row booked twice), latent until the writer (#38) exists.** `src/autobook/pipeline/disposition.py:200` (engine called with no search or pairing) and `src/autobook/pipeline/disposition.py:163` (index input). No attacker is needed; ordinary statement lines do it. The brief already asks for sign-off on this gap, and the patch's threat model documents it. Two facts for that decision:
  - **Confirmed through the CLI.** `TO SAVINGS -20.00` on Checking and `FROM CHECKING 20.00` on Savings, each with a rule naming the other account, both got `create`. So did `ALPHA BAKERY -4.00`, already in the ledger on that date. One review marking all three `a` with nothing typed over recorded all three as `approved`. `propose` never revisits approved rows, so the next child's pairing and screen will not correct them unless it, or the writer, checks them again.
  - **kNN also learns transfers, which the brief and the documents do not mention.** The `corpus` contract leaves out transfers between configured sources, but `decide.corrected_rows` does not. With `[knn]` set, three `UMBUCHUNG TAGESGELD` lines approved to `Assets:Savings` made the next such line a `create` to `Assets:Savings` with `method = knn`. Decide whether to accept this until pairing lands, or to leave corrected rows whose destination is a source account out of the index.

- NEEDS-HUMAN [impl] — **Low (inaccurate security documentation; no wrong booking).** `.oss-scanner/threat_model.md:597` says a change of "anything a review shows of the proposal" raises `revision`, and the docstring at `src/autobook/staging.py:1251` says the compared columns "are what a review shows". Both are untrue for `confidence`, which the review prints (`src/autobook/pipeline/review_file.py:766`). Confirmed: with `min_margin = 0.1`, a review showed `# knn: Expenses:Food 1.00`. One more ledger entry for the same memo, booked to `Expenses:Fun`, moved the score to `.74` on the next `propose`. `revision` stayed 1, and `decide` accepted the old review with exit 0. The behaviour is what the brief asks for; only the claim is wrong. State the exception in both places, as ch.5 *Revisions* already does.

## Checked, no finding

- **Approval binding:** `classify_row` compares all six bound columns with `IS NOT`, NULL included, in one UPDATE. It touches no decision column. The tests cover a stale review of a changed target and of a first proposal.
- **Hostile memos:** embedded newline, bidi override, U+2028, `#`, blank, `İ`, repeated `ß` and a creditor-ID-like string. `propose` and `review-file` both exited 0, and no queue reason contained memo text. Queue reasons are fixed text or engine codes with rule IDs.
- **Resource use:** 1 MB memos (random, digits, punctuation, repeated words, many words) took at most about 0.6 s with kNN on. 15,000 extra ledger entries with 27 lines took about 0.9 s. No disproportionate growth seen.
- **Money:** amounts stay integer cents. Splits sum to minus the line's amount in both directions, and zero or too-small lines queue as `split-mismatch`. The only new float is `confidence`, besides the thresholds.
- **Refusals:** the rules file is read once through the private-file check, and the same bytes are parsed and hashed. A refused profile is not quoted, and `[knn]` errors name the key only. These run before the ledger loads and before the transaction begins.
- **kNN gates:** both are still enforced by the index. NaN, booleans and out-of-range thresholds are refused.
- **Currency holds:** a held row keeps its proposed account and can still be approved with `a`, with the queue reason shown above it. That is an explicit user decision, and the FX-leg gate is #128, so it is not raised.
- **Boundary:** nothing goes to a model backend or the network, and `disposition.py` does not import `beancount`.

The probes ran the real CLI on synthetic data, in a scratch environment with Python 3.14, beancount 3.2.3 and scikit-learn 1.10.0. I did not re-run the project's own gates; their frozen logs show a pass.

<!-- pdca:leaf-complete -->
