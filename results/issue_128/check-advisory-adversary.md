# Adversarial review: issue 128, iteration 5

**Result: I could not refute the fix.** I found one small regression (first bullet). It needs no human decision and does not justify another build round.

How I tested: I ran everything on a copy of `$PDCA_TARGET`, using the PDCA instance's Python environment. For the pre-fix side I used the same tests on the target's `HEAD`.

## Finding

- **Low: a zero-amount line into a sterling source is now `create`; the base queued it.** `src/autobook/pipeline/fx_gate.py:129` skips any leg whose net movement is 0, and the base's "account has another currency" hold for destinations is gone (`src/autobook/pipeline/disposition.py:1106`).
  - Failing case: G has GBP statements and an `open` that names no currency. An EUR line of A for `0.00` is ruled to G. The base gives `queue`, "account has another currency". The patch gives `create` with `fx_gate = []`, and `a` approves it.
  - It moves no money, so it is outside the brief's invariant ("postings move money into..."). If G's `open` names GBP only, the line is still queued. No test covers a zero line.

## What I tried to refute and could not

- **The red→green evidence.** `tests/test_fx_gate.py` passes on the patched source (263 tests). In the frozen pre-fix leg (`gate-logs/C4-verify.log`), 240 of those 263 fail.
  - Most fail inside the test bodies on wrong dispositions, reasons, messages or exit codes, through `cli.main` and SQL on staging, so they exercise the production path.
  - The headline "346 of 1599 failed" overstates the behavioural evidence. Some failures only show that a new name or column is missing (`KeyError: 'fx_gate'`, `TransferRow.__init__() got an unexpected keyword argument 'gate_held'`). The conclusion does not depend on them.
- **The five mutants named at sign-off.** Each makes a test fail: `src/autobook/pipeline/review_parser.py:916` and `:922`, `src/autobook/pipeline/rules.py:811`, `src/autobook/pipeline/correlator.py:175` and `:180`, `src/autobook/pipeline/decide.py:93`. Iteration 4's source is not among my inputs, so I could not confirm directly that each new test fails on it.
- **15 further mutants of the new code.** Thirteen fail a test. The two that survive are not gaps, as far as I can see: `src/autobook/pipeline/disposition.py:708` is only an early return, and I found no reachable path for the `None` case in `src/autobook/pipeline/decide.py:262`.
- **"One approval books one line" (`src/autobook/pipeline/disposition.py:680`).**
  - 1,800 random books with one or two transfers and up to three held lines: approving either side gave the same dispositions and the same "book by hand" count, and no held line was marked "pending transfer".
  - 600 random books with approvals in between: a repeated `propose` changed nothing, revisions included. Held lines marked "pending transfer" never outnumbered the approved rows, and no pending `create` had a held leg.
  - 500 random books: the result did not depend on the order in which the statements were handed over.
- **The withdrawn approval (`src/autobook/pipeline/decide.py:257`).** The sign-off repro now ends `pending` with a notice that the row is no longer approved. An unchanged approved split stays approved, with a notice on how to withdraw it.
- **Removed accounts.** I removed a source from both the configuration and the ledger. `propose` still exits 0, and the excluded row stays `out_of_scope` and counted.
- **Cost of searching dropped matches one by one (`src/autobook/pipeline/disposition.py:577`).** 1,500 dropped matches in one `propose` took about 1.1 s.

## Seen, but not caused by this diff

- A row queued as "ambiguous match" can still be approved with `a` when two conversions in the ledger fit it. The patch documents this limit and leaves it to #299.
- A "pending transfer" row typed over to an expense is accepted while its other side is approved. The brief accepts an edit to an expense account, and the check at apply is #38's.

<!-- pdca:leaf-complete -->
