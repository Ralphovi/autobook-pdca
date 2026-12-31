Attacker-reachable inputs this diff touches: **the OFX memo, amount, date and currency** of every pending row (written by a counterparty, or wrong through the converter). `propose` now passes them to the normaliser, the creditor-ID reader, the rule patterns and kNN. The rules file, the normaliser profiles and `[knn]` are also read, but the threat model trusts them.

## Findings

One finding, Low. Nothing needs a human decision, and nothing here should block.

- **Low: memory out of proportion to one very long memo, only with `[knn]` set.** `src/autobook/pipeline/disposition.py:193`, reaching `src/autobook/pipeline/classifier.py:268`.
  - *Input and who controls it:* the memo of a statement line. In practice this means a faulty converter, because banks cap the length of memo fields.
  - *What goes wrong:* the query counts every distinct 3- to 5-character n-gram of the token at once, about 200 bytes per memo character. `.oss-scanner/threat_model.md:182` says a malformed file costs "a few times its size in memory". That sentence is about the parser, but the same command now costs far more. If the process is killed, the transaction rolls back, so nothing wrong is booked.
  - *Shown by:* one line whose memo is random `A-Z` and spaces, peak memory of the whole process:

    | Memo | `[knn]` | Peak memory | Time |
    |---|---|---|---|
    | 10 characters | off | 147 MB | 1.1 s |
    | 4,000,000 | off | 190 MB | 1.4 s |
    | 4,000,000 | on | 953 MB | 4.3 s |
    | 8,000,000 | on | 1,762 MB | 7.6 s |

  - Growth is linear, not quadratic. The counting is existing engine code, which the brief puts out of scope; this patch makes it reachable from a statement file. A length cap on the token would be a follow-up, not a reason to rebuild.

## Checked, no finding

- **Hang from a crafted memo.** I ran `propose` with `[knn]` set on 200,000-character memos: digit runs, spaces, punctuation, repeated `SAGT`, `KARTE`, `EREF+` and `CRED+`, date fragments, random text and `ß`. Each call took 0.12 s or less. The `sepa` and `sepa-separated` patterns stayed under 0.3 s on the same memos and on long line-break and `IBAN+` runs. Rule patterns have a step bound when they are compiled.
- **Booking without approval.** `classify_row` writes no `status` and no approved column, and nothing marks a row `a`. Only `pending` rows are selected, without `chosen` or `rebound` matches.
- **An approval bound to something the review did not show.** `src/autobook/staging.py:1264` raises `revision` on a change of disposition, reason, account, splits, method or rule ID, NULL included. A change of `confidence` alone does not, and the threat model now says so.
- **Forged review rows.** The new `queue_reason` is fixed text, or an engine code with rule IDs restricted to `[a-z0-9-]`. No memo text reaches it.
- **Personal data in errors.** Refused profiles are replaced by fixed text, and `RulesError` quotes no pattern, account or amount. No memo, name or amount is added to standard error.
- **Money.** Splits are built from integer cents. `confidence` is the only float written, and it is not money.
- **Refusals.** A faulty rules file, profile or `[knn]` table is refused before the store is opened (`src/autobook/cli.py:465`). Classification runs in the admission's transaction, so a failure takes the admission back.
- **kNN gates.** Both are passed through unchanged, the ranges are checked, and there is no default. Only `observed` and `corrected` rows enter the index.
- **Closed descriptors.** `_open_descriptor_1` (`src/autobook/cli.py:862`) opens `/dev/null` read-only, so a plugin's output cannot land in a file opened later, and the lost report is still reported.
- **Tests.** The hostile or wrong-input cases that matter are covered: stale reviews, narrowed currency lists, rejected statements, incoming lines and faulty inputs.

## Noted, not raised again

- Until #232 lands, a line already in the ledger and both sides of a transfer can be proposed as `create`. The brief already sends this to sign-off, and the threat model states it. Nothing writes to a ledger yet.
- A held row (`queue` with a proposal kept) can still be approved with `a`. I confirmed this for a source with two currencies. The brief and the review-file specification intend it, and the FX-leg gate is #128.

## How this was checked

I ran the probes on a copy of the target in this leaf's scratch directory, with synthetic data and dependencies installed from PyPI. `tests/test_propose_classify.py` passed there (139 passed).

While looking for an interpreter I also listed the Python environments of other autobook checkouts and tested whether they could import the dependencies. The review rules exclude those checkouts. No source was read from them, and no result here uses them.

<!-- pdca:leaf-complete -->
