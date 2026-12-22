# Adversarial review — issue 171 / refusal-scan-cost-and-card-issuers

Lens: refute the red→green evidence and find the input that breaks the fix. I grounded every claim on `$PDCA_TARGET` (patched worktree; pre-fix taken from `git show HEAD:`). I ran each experiment against a pre-fix and a post-fix copy of `statement_source.py` on the host's `python3.14` and `python3.13`.

## Findings

- NEEDS-HUMAN [impl] — **The scan now drops a closing balance, an account or a marker that it reports today, in bodies 2+ nested past the depth limit.** The cause is `src/autobook/pipeline/statement_source.py:913-918` (`first or parent.tag == _ROOT`) together with `:925` (`here.reads = … or here.path > 0`). These make every top-level `<OFX>` after the first a level the scan reads, together with its `SIGNONMSGSRSV1`/`SONRS`. Before the fix those levels were idle. That changes which level `_let_go` (`:950-963`) lets go of past `_MAX_DEPTH`. Two concrete cases, each after `b.HEADER`:
  - (1) `<OFX></OFX><OFX>` + `<CCSTMTRS>`×37 + `<SONRS><FI></FI></SONRS></CCSTMTRS><LEDGERBAL><BALAMT>1<DTASOF>20260101<CURRENCY><CURSYM>EUR</CURRENCY></LEDGERBAL><BANKACCTFROM><ACCTID>B1`. Pre-fix, `Refused.scanned` holds card `B1` with closing 1.00. Post-fix, `B1` is **gone entirely**, so no `balance_conflict` can be raised for it.
  - (2) `<OFX></OFX><OFX><SIGNONMSGSRSV1>` + `<CCSTMTRS>`×35 + `<BANKACCTFROM><ACCTID>B0<CCSTMTRS><LEDGERBAL><CURRENCY></CURRENCY></LEDGERBAL></CCSTMTRS><STMTTRN><CORRECTFITID></STMTTRN>`. Pre-fix, `B0` has `markers=True`. Post-fix, `B0` has `markers=False` plus a loose `(None, True)` entry. The `cash_correction` hold (`admission.py:444`) moves off the card's identity onto `None`, so it no longer lands on the card's source.

  This breaks the brief's Scope ("keep every account, closing balance and marker it reports today") and Invariant (1) ("must not be bought by dropping balances or accounts").

  Context for the human: post-fix, body 2 now behaves exactly as a lone body already does on main. Case (1) alone loses `B1` pre-fix too. So the underlying loss is existing depth-limit debt, and this diff extends it to every body.

  A one-line fix keeps today's let-go choice: `here.reads = here.owns or here.collect or (here.path > 0 and self.tops <= 1)`. I tested that line together with the guard in the next bullet:
  - 4,000 random multi-body files gave 0 issuer-blind differences from pre-fix (the patch as built gives 3).
  - 3,000 balanced multi-body files gave 0 differences between per-body and whole-file issuer attribution.
  - 2,000 single-body files gave 0 differences from pre-fix.

  A regression test pinning case (1) or (2) belongs beside `tests/test_ofx.py:1787`.
- NEEDS-HUMAN [impl] — **An `<OFX>` nested below the top level can still become a body.** The new disjunct at `statement_source.py:916` ignores `hidden`. When a non-OFX top-level element (an idle level) is let go past the depth limit, `stack[-1]` becomes the root while the element is still open. An `<OFX>` opened inside it then gets `path = 1`, and its FI is recorded via `setdefault(self.tops - 1, …)` (`:1110`) as that top-level element's issuer.

  Concrete case: `b.HEADER` + `<FOO>` + `<CCSTMTRS>`×39 + `<CCACCTFROM><ACCTID>CARD-0001</CCACCTFROM>` + `</CCSTMTRS>`×39 + `<OFX><SIGNONMSGSRSV1><SONRS><FI><ORG>EVIL<FID>666</FI></SONRS></SIGNONMSGSRSV1></OFX></FOO>`. Post-fix, the card is scanned as `("CARD-0001", "EVIL", "666")`. Pre-fix it was `(None, None)`. Without the depth nesting, post-fix also gives `(None, None)`.

  This breaks the brief's body boundary: "An `<OFX>` nested below the top level is not a new body", and "an FI anywhere other than the sign-on path still establishes nothing". `test_an_ofx_nested_in_a_body_is_not_a_body_of_its_own` (`tests/test_ofx.py:1787`) only covers a nested `<OFX>` with no let-go, and that test was green pre-fix too. Fix: `(first or (parent.tag == _ROOT and not hidden))`, plus a test with this input.
- Not a NEEDS-HUMAN item, recorded for the builder: `statement_source.py:846` appends 8 bytes to `starts` for **every** top-level element, including junk leaves of 4 bytes or more. For a 1 MB file of top-level `<A/>`, peak memory goes from 1.01× to 3.03× the file size. With one astral character forcing a UCS-4 body it reaches 6.03× (pre-fix 4.00× on 3.14). That is still under the `< 8 * len(data)` bound (`tests/test_ofx.py:1711`), but most of the margin is gone. No `JUNK_FILES` case covers it, because all of them wrap the junk in `<OFX>`. Appending only when a statement opens in a new top-level element would remove the cost.

## Refutation attempts that failed

- **The evidence is genuine.** `gate-logs/C4-verify.log` shows (b) *ran* rather than skipped. On the reverted leg it fails with `1001000 hashes … for 1000 + 1000`, which can only come from a ≤3.13 subprocess (the test asserts `< (3, 14)`). It goes through the production `read_statements` via the module's own `src`. Test (a) (`tests/test_admission.py:2758`) is red with the hold on `"ISSUER A","9001"`, a configured source, so its assertions discriminate. The C4 gate log shows no skips.
- **Cost is linear on 3.13** even when one shared entry spans several issuers. An n = 1,000 accounts × 1,000 balances card statement repeated in 1, 2 or 5 bodies with distinct issuers takes 2,000 / 3,000 / 6,000 `EodBalance.__hash__` calls (pre-fix about 1,001,000). `admission._scan` (`admission.py:426-460`) never hashes `Scanned`, so the quadratic cost has not moved downstream.
- **`_drain` on the last issuer of a run** (`statement_source.py:1174`) could lose accounts if one entry object reappears in a later, non-adjacent run. I fuzzed 4,000 multi-body files, draining vs non-draining: 0 differences. Reasoning about re-reports (`:796-805`) shows that the slot between two such runs would need about 36 read-levels outside any statement, and the sign-on path offers at most 5. So that path is unreachable.
- **Single-body files are unchanged.** 4,000 fuzzed single-body files gave identical `scanned`, in the same order, pre and post. `read_statements`' `issuers.get(0, …)` (`:1489`) is equivalent to the old `issuer or (None, None)`.
- The `Scanned` contract is kept as the brief requires: same fields, frozen, de-duplication by `(identity, markers, shape-id)`, which is equivalent to value equality.

The C4 verdicts hold on the inputs they test. The reviewer could have been fooled only on "keeps every account, closing balance and marker it reports today". The bundle's tests never exercise depth-limit inputs across several bodies, so nothing in the evidence backs that claim for those files.

<!-- pdca:leaf-complete -->
