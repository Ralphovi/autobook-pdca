# Adversarial review — issue 171 (refusal-scan-cost-and-card-issuers)

Verdict: **I tried to refute the fix and could not.** I attacked the red→green evidence, the dedup rewrite in `scanned()`, the per-body issuer, the depth-limit cases and the cost bound. Every attack failed except one: a residual issuer carry-over. It is a matter of scope, the patch does not cause it, and it is listed below for the human.

## What I tried, and what happened

- **Evidence for (b), re-run myself (it held).** I ran `read_statements` on the brief's n-accounts × n-balances file under `python3.13 -I` and `python3.11 -I` (both on PATH). I used copies of the pre-fix (`git show HEAD:`) and patched `statement_source.py`.
  - Pre-fix on 3.13: n=1000 made 1,001,000 `EodBalance.__hash__` calls, and n=4000 made 16,004,000.
  - Patched: exactly 2n calls on both 3.13 and 3.11 (n=500…16,000), and wall time grows linearly (0.12 s at n=8000 on 3.11).
  - The test drives the production path: `read_statements` → `_Parse.scanned()` at `src/autobook/pipeline/statement_source.py:1193-1245`. It does not use a copy of it.
  - `gate-logs/C4-verify.log` shows the red leg failing with `1001000 hashes…`, which proves the test ran on ≤3.13 and was not skipped. The green leg shows 666 passed and no skips.
- **Evidence for (a), adjudicated from the log (it held).** I could not re-run `tests/test_admission.py` here: `beancount` is not installed for the host interpreter. That is a toolchain gap, not a refutation.
  - `gate-logs/C4-verify.log` shows both new admission tests red with the production hunks reverted and green with them applied.
  - They go red for the right reason: before the fix, body 2 scans under issuer A, or under no issuer when the first body has no FI.
- **Dedup equivalence (could not break it).** `scanned()` now dedups with an `is`-based shape (`statement_source.py:1208-1219`). I ran a differential fuzz of about 45,000 random refused files comparing pre-fix and patched code. The files mix 1–3 bodies, nested statements, duplicate/unclosed/missing FI, extra ORG, markers, and nesting past `_MAX_DEPTH` (34–42 levels of `CCSTMTRS`/`STMTRS`/`FOO`/`BANKTRANLIST`).
  - No accepted/refused divergence.
  - With issuers stripped, the set of (identity, markers, closings) never differed.
  - For single-body files, the `Refused.scanned` tuple was identical, order included.
  - So the scan still keeps every account, closing balance and marker, and `Scanned` is untouched. That answers the iteration-1 "drops a balance past the depth limit" concern.
- **Per-body issuer (could not break it).** On the same fuzz, I checked every card identity from each top-level body scanned on its own: each one appears in the combined file's scan under the same issuer, with no misses.
  - Bodies that the parser really treats as top level never leak an issuer into each other.
  - The nested-`OFX` check `self.names[-1] != self.signon_at` (`statement_source.py:899`) prevents the iteration-1 "OFX in a let-go element becomes a body" case.
- **Cost attacks (could not break them).** All of these stayed linear on 3.11 and 3.13:
  - alternating-issuer bodies that share one entry (re-read per run, `:1226-1242`);
  - statements alternating markers, so entries are not shared (pre-fix was quadratic here: 64 M hash calls at 400×400, versus 320 k patched);
  - a 1 MB ORG with 8,000 accounts that share a 2 KB ACCTID prefix;
  - 4,000 bodies alternating two 4 KB ORGs that share a prefix.

  The issuer comparison is by object (`read.org is org`, `:1235`), and `each_issuer` (`:888`) canonicalises each issuer once per body.

## Findings

- NEEDS-HUMAN [human] — **One missing `</FI>` in body 1 still gives a later body's card issuer A.** The fix does not cause this; it is unchanged from before the fix. Repro, after `b.HEADER`:

  `<OFX><SIGNONMSGSRSV1><SONRS><FI><ORG>ISSUER A<FID>9001</SONRS></SIGNONMSGSRSV1></OFX><OFX>…<FI><ORG>EXAMPLE CARD<FID>1111</FI>…<CCSTMTRS>…<ACCTID>CARD-0001…<CORRECTFITID>C-1…<BALAMT>-99.00…</CCSTMTRS></OFX>`

  This scans as `('card','CARD-0001','ISSUER A','9001')` with markers and the −99.00 closing. So the `cash_correction` hold lands on issuer A's source and issuer B's `balance_conflict` is missed, which is exactly the outcome #171 reports.

  The cause is `close` at `statement_source.py:1112-1120`. `</SONRS>` with an aggregate of another name still open (the unclosed FI) is skipped as stray (`:1114`). Everything after it therefore nests inside body 1's FI, and the second `<OFX>` never reaches `_count` (`:860-874`) as a top-level element.

  This fits the brief's definition ("an `<OFX>` nested below the top level is not a new body"; attribution of malformed files is #172), and the pre-fix code behaves the same. A human should still decide whether that definition is enough for a hold-routing safety property: one dropped closing tag reopens the defect. If yes, record it as an accepted limitation or a #172 follow-up. If no, it is a parser-level change outside this brief's scope.
- (informational, not blocking) `tests/test_ofx.py:1928-1944` (`_COUNT_HASHES`) counts only `EodBalance.__hash__`. A regression that made dedup O(A·B) through `__eq__` instead of hashing (for example comparing `kept.closings == closings` at `statement_source.py:1216` instead of `is`) would pass the bound at `tests/test_ofx.py:1997`. The brief asked for a hash count, and the current code uses `is`, so this is only a note about test strength, not a defect in this patch.

## Where the reviewer could have rationalised

I found no claim in `check-gates.json` that the evidence does not support. C4-verify's "red without the fix (12 of 666 failed), green with it" matches the log. T2 is supported: the threat-model text at `.oss-scanner/threat_model.md:137-141` and `:172-176` describes the as-built behaviour. T4 is correctly `deferred`.
<!-- pdca:leaf-complete -->
