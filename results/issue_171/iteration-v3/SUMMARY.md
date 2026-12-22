# Result — issue 171 / refusal-scan-cost-and-card-issuers

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Two defects in the hold scan that `read_statements` (`src/autobook/pipeline/statement_source.py:1420-1449`) hands to admission. Both are in `_Parse.scanned()` (`:1130-1150`). Line numbers are re-resolved on `origin/main` 12f1bee; the issue's `:1092`, `:1129` and `admission.py:292` have drifted. **(1) Cost.** Each account of a statement becomes its own `Scanned(identity, markers, closings)` dict key (`:1143-1146`), and every key carries the same `closings` tuple. Hashing a key hashes that tuple again, and Python ≤ 3.13 does not cache tuple hashes. A refused file with A distinct accounts and B distinct closing balances in one statement therefore costs about A·B `EodBalance` hashes. Measured on 12f1bee with a header, `<OFX><STMTRS><CURDEF>EUR`, n `<BANKACCTFROM><ACCTID>i</BANKACCTFROM>` and n `<LEDGERBAL><BALAMT>i<DTASOF>20260101</LEDGERBAL>` (n = A = B). `EodBalance.__hash__` is called n²+n times on 3.13: 250,500 / 1,001,000 / 4,002,000 at n = 500 / 1,000 / 2,000. On 3.14 it is called 2n times. Wall time at n = 8,000 (716 KB) is 2.96 s on 3.13 and 0.12 s on 3.14. Admission reads the file inside the store's write transaction (`admission.py:181-205`), so this time is spent holding the lock. **(2) Card issuers.** The issuer is captured once per file, from the first `FI` seen: `self.issuer` is set only while it is `None` (`:1096-1098`). `scanned()` then applies it to every statement (`:1133`, `:1145`, via `_identity` `:1323-1327`). Consider a file of two complete OFX bodies with the same card `ACCTID` and different issuers. The second card's scan entry gets the first card's identity, and if the two entries are equal it is merged into the first. Reproduced on 12f1bee: `b.ofx(card(), org="ISSUER A", fid="1111") + b.ofx(card(), org="ISSUER B", fid="2222")` is refused ("does not parse as OFX") with one scanned identity, `["card",…,"CARD-0001",…,"ISSUER A","1111"]`. As a result, admission's `_scan` (`admission.py:426-460`) puts the second card's `cash_correction` hold on the first card, and it never compares the second card's closing balance with the second card's admitted statements, so that card's `balance_conflict` hold is missed.
- Success criterion: **(a)** A new test in `tests/test_admission.py` feeds one refused file of two complete OFX bodies. Both are card statements with `ACCTID` `CARD-0001`. Body 1 has issuer A; body 2 has issuer B, a correction record (`CORRECTFITID`) and a closing balance that contradicts a statement already admitted for the issuer-B card source on the same day. Two card sources are configured, one per issuer. The holds recorded are exactly a `cash_correction` hold on the issuer-B identity and a `balance_conflict` hold naming the issuer-B identity and its admitted statement. No hold names the issuer-A identity. **(b)** A new test in `tests/test_ofx.py` runs `read_statements` in a Python ≤ 3.13 subprocess on the n-accounts × n-balances refused file above, with n ≥ 1,000. It asserts the scan's work grows linearly. `EodBalance.__hash__`, counted in the subprocess, is called **at most 4·(A + B)** times for A accounts and B closing balances, so at most 8,000 at n = A = B = 1,000. Unfixed 3.13 makes 1,001,000 calls; 3.14 makes 2n = 2,000. The test counts calls and does not time anything. **Interpreter choice, in this order:** if the interpreter running pytest is ≤ 3.13, use `sys.executable`, so CI's 3.11–3.13 legs always run the test. Otherwise use the first of `python3.13`, `python3.12`, `python3.11` found by `shutil.which`. Skip, with a reason naming the `python3.13` doctor row, only when none is found. On the C4 host `python3.13` is on PATH (`~/.local/bin/python3.13`; doctor row present), so a skip there is a failure of evidence, not a pass. Both tests pass with the fix, and every existing test in both files stays green, including test_admission's "an FI inside the statement establishes nothing" case (`tests/test_admission.py:749-752`).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Remove both defects at their cause in the hold scan, `_Parse` in `src/autobook/pipeline/statement_source.py`. **The fix must not change `Scanned`:** it keeps the same three fields (`:414-420`), stays a frozen value dataclass, and keeps the same `==` and `hash` results. The tuple `Refused.scanned` holds keeps each distinct entry once. With that contract held, `src/autobook/pipeline/admission.py` needs **no edits**. Edit it only if a test named here or an existing test fails without the edit, and explain that edit in build-notes. The two defects ship together because both sit in `scanned()` and its `_Parse` state. Fix (2) changes what goes into an entry's identity, and fix (1) changes how entries are de-duplicated, so neither changes the `Scanned` shape the other relies on. Make the scan's cost linear without relying on the interpreter, and keep every account, closing balance and marker it reports today. Give each statement the issuer of its own body. / out of scope: capping or truncating what the scan keeps (that drops holds: an admission-safety change, issue's alternative rejected here); the other admission rules (the balance check, overlap, periodless chains, attribution of malformed files: #172); the per-account × per-closing loop in `admission._scan` (`:452-457`), which runs only for identities that map to a source; the memory bound tests in `tests/test_ofx.py:1581-1709` (they must stay green but are not to be retuned); `noxfile.py` and the CI matrix.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: FIX
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (12 of 666 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/statement_source.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #171 fixes the cost of scanning refused OFX files for holds and assigns each scanned card to the issuer of its own top-level OFX body.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art clearance by the changed paths before sign-off. The brief records merged parser and admission history and a PR search for the scan, while the one-commit target cannot corroborate closed or rejected work across the changed paths (`brief.md:21`). |
| C2 Reproduction (red pre-fix) | PASS | With the parser change stashed, the correction went to issuer A, issuer B lost its balance-conflict hold, and CPython 3.13.17 counted 1,001,000 balance hashes against the 8,000 limit (`tests/test_admission.py:2783`, `tests/test_ofx.py:1997`). |
| C3 Change | PASS | The patch stays within refusal-scan scope and preserves the public `Scanned` value contract, so admission can consume the revised identities through its existing hold path (`src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/admission.py:426`). |
| C4 Verification (red→green) | PASS | The local bundle went from 12 failures to 666 passes with zero skips on both legs. The required cost case fell to 2,000 hashes on CPython 3.13.17 and both issuer-B holds were verified (`tests/test_ofx.py:1997`, `tests/test_admission.py:2783`, `gate-logs/C4-verify.log:287`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Restore the file-size work bound before relying on it under the staging transaction. Equal closing-balance tuples can compare the same long, separately read currency values once per balance and still do quadratic work (`src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1238`, `src/autobook/pipeline/admission.py:186`). |
| T1 Structure | PASS | The tests exercise the normal proposal and OFX reader entry points using synthetic statements, so the checks cover recorded holds and retained scan evidence (`tests/test_admission.py:2777`, `tests/test_ofx.py:1995`). |
| T2 Shape | PASS | The parser change has a threat-model update covering issuer provenance at depth and uncached balance hashes. The local diff check and the frozen scanner agree on the affected surface (`.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:172`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The Python 3.13 subprocess exercised the uncached-tuple path. Local test collection and the frozen book-image check each collected 2,939 tests, exercising import compatibility for the changed tests (`tests/test_ofx.py:1985`, `gate-logs/C4-testenv-collect.log:41`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution check defers its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the issuer-specific admission hold policy for refused multi-body files. Both hold types can stop booking for an affected account, so the scope of the hold owes human sign-off (`tests/test_admission.py:2783`, `docs/design/proposals/draft/0005-beancount-ledger.md:597`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the refusal behavior is fit for statement admission once the remaining cost finding is resolved. Sign-off covers the risk of missing a hold, holding a different account, or prolonging the staging transaction (`src/autobook/pipeline/admission.py:186`, `src/autobook/pipeline/admission.py:441`). |

## Independent evidence

- The patched admission tests recorded exactly the correction and balance-conflict holds for issuer B, including the case where depth pruning had dropped its OFX wrapper. The existing FI-inside-the-statement case also passed (`tests/test_admission.py:749`, `tests/test_admission.py:2783`, `tests/test_admission.py:2809`).
- In a separate CPython 3.13.17 check, two synthetic bank statements with different accounts returned all their closings. With 100, 200, 400, and 800 balances per statement and equal separately read default currency strings of matching lengths, the patched scan made 100, 200, 400, and 800 distinct-string balance comparisons. Those comparisons covered 10,000, 40,000, 160,000, and 640,000 currency characters as the input grew from 10,264 to 81,664 bytes. The base made zero such comparisons in these cases. The standard hash-count test covers the original regression with a short currency value (`src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1238`, `tests/test_ofx.py:1979`).
- Local formatting, lint, types, licences, spelling, and docs checks passed. The local full-suite run hit socket creation permission errors in the unchanged Paperless tests. The frozen CI log records 2,927 passing tests on its host and all eight nox sessions succeeding (`review-nox.log:3808`, `gate-logs/C4-ci.log:148`). Docker socket access was unavailable locally. The frozen test-environment log records collection in the built book image (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

Attacker-reachable inputs touched: the OFX statement file bytes, through `_Parse` / `scanned()` in `src/autobook/pipeline/statement_source.py`. Its body boundaries, sign-on FI (ORG/FID), account aggregates and closing balances feed the hold scan that admission runs under the store lock.

Checked against the threat model rubric:
- **Issuer provenance.** The issuer comes only from the first sign-on path (`_signs_on`, `leaf`) of each top-level body. A body without an FI gets `(None, None)`. `_count` resets the sign-on state on each new top-level element. A nested `<OFX>` or an `<OFX>` inside an element let go of past the depth limit is not a body, and the tests cover both cases. An issuer cannot cross bodies, so a refused file cannot make a second card's `cash_correction` or `balance_conflict` hold land on another issuer's identity.
- **De-duplication in `scanned()`.** Entries are keyed by identity first, then by `(identity, markers, closings-number)`. Closings are interned through `shapes`, so equal tuples share one object and the `is not` test is sound. An `Identity` key cannot collide with a tuple key. Every distinct (identity, markers, closings) triple is kept, so no hold-relevant entry is dropped. `accounts[0]` is safe because `_report` substitutes `[None]` for an empty list (`statement_source.py:1184`).
- **Cost and DoS.** Hash work per account is no longer proportional to the number of closings. Issuer text is interned through `each_issuer`, so comparison is by identity. The extra state (`signed`, `bounds`, `issuers`) grows with the number of bodies and issuer changes, which is linear in the file size. The ≤ 4(A+B) hash-count test runs in a ≤ 3.13 subprocess. It skips on 3.14 only when no older interpreter is on PATH, and the brief covers that skip.
- **Other surfaces.** No ledger write, money float, privacy path or model adapter is touched. The only effect on privacy is that the scan holds ORG/FID strings it already held. The threat-model text edit is consistent with the code.

No finding. The test coverage includes the hostile cases: repeated or alternating issuers, a sign-on nested past the depth limit, a nested OFX, and a sign-on after the statement.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art clearance by the changed paths before sign-off. The brief records merged parser and admission history and a PR search for the scan, while the one-commit target cannot corroborate closed or rejected work across the changed paths (`brief.md:21`).
- [ ] C5 Causal adequacy — Restore the file-size work bound before relying on it under the staging transaction. Equal closing-balance tuples can compare the same long, separately read currency values once per balance and still do quadratic work (`src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1238`, `src/autobook/pipeline/admission.py:186`).
- [ ] T5 Judgment — Confirm the issuer-specific admission hold policy for refused multi-body files. Both hold types can stop booking for an affected account, so the scope of the hold owes human sign-off (`tests/test_admission.py:2783`, `docs/design/proposals/draft/0005-beancount-ledger.md:597`).
- [ ] Validation — fitness-to-purpose — Decide whether the refusal behavior is fit for statement admission once the remaining cost finding is resolved. Sign-off covers the risk of missing a hold, holding a different account, or prolonging the staging transaction (`src/autobook/pipeline/admission.py:186`, `src/autobook/pipeline/admission.py:441`).
- [ ] **One missing `</FI>` in body 1 still gives a later body's card issuer A.** The fix does not cause this; it is unchanged from before the fix. Repro, after `b.HEADER`:
- [ ] Scope risk: the brief names two defects, which is two logical fixes in one bundle. They are the hash cost and the per-body issuer. Both sit in `_Parse.scanned()`. Issue #171 lists them as items 1 and 2. They share no root cause, and the second needs a change to `_Parse` state: `self.issuer` is set once at `statement_source.py:1094-1096`. The brief also lets `admission._scan`, `_scan_covered` and `_attributed` change "only as far as required", which is open-ended. Consider whether the issuer fix could change the `Scanned` shape in a way the cost fix then has to follow. Also say what bounds the consumer edits, for example "no edits unless a test forces them".
- [ ] The root-cause framing of (1) is correct for 3.13 (`scanned()` at `:1143-1145` builds a `Scanned` key per account, and each key hashes the shared `closings` tuple). But the brief gives no design for "linear without relying on the interpreter". Possible designs: intern the closings tuple, hold its hash in a wrapper, or key by an entry id. The invariant "keep every account, closing balance and marker" is checkable only through the new tests. Check that Do's fix does not change `Scanned` equality or hash semantics that `Refused.scanned` consumers rely on.
- [ ] Criterion (b) is only verifiable if `python3.13` is present, and the brief admits a skip is not evidence. The brief puts the proof burden on C4 legs that "must show (b) ran". That depends on the host and is not a deterministic gate. It also runs `python3.13 -I` with the worktree's `src` on `sys.path`, and the test must locate the interpreter itself (`~/.local/bin/python3.13` exists here). I could not confirm that CI's 3.11–3.13 matrix, or the C4 sandbox, can find the interpreter. If it is absent, the criterion silently degrades to unverifiable. Consider requiring that the test hard-fail, not skip, when `AUTOBOOK_REQUIRE_PY313` is set, or state exactly where the skip is tolerated. A call-count assertion ("small constant times n") needs a concrete bound, such as ≤ 4·(A+B), fixed in the brief. Otherwise Do and the reviewer will argue over the threshold.
- [ ] Criterion (a) is very elaborate: two card sources, an admitted statement for issuer B on the same day, a `CORRECTFITID` record and a conflicting balance. It is feasible but fragile. The brief should confirm that the existing `_scan` really yields a `balance_conflict` hold once the identity is right. It needs an admitted statement whose closing is compared, and `_scan` only runs the per-account × per-closing loop "for identities that map to a source" (`:452-457`). The brief calls that loop out of scope, so a mismatch there would stall Do.
- [ ] Ignored-context / fix-direction risk: the existing case at `tests/test_admission.py:749-752` ("an FI inside the statement establishes nothing") means the per-body issuer must still come from the sign-on only. The brief mentions the case but not the mechanism that scopes the issuer to a body. A body boundary is needed, and what counts as one in malformed nesting is exactly the overlap with #172. The "Conflicts with: 172" declaration plus a wave-ordering note leaves a real merge conflict risk in `admission.py` and `statement_source.py`. Make sure the scheduler actually enforces the wave split.
- [ ] T5 Judgment — Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142`
- [ ] T5 Judgment — Confirm prior art by affected path in merged history and closed or rejected work. The brief records searches for the production paths, and the single-commit snapshot leaves the changed tests and threat model unverified. `brief.md:21`
- [ ] **When a body after the first nests past the depth limit, its cards still lose their own issuer.** This breaks invariant (2) and the threat-model sentence the patch adds (`.oss-scanner/threat_model.md:138-140`: "each statement from the first sign-on of the top-level `OFX` it stands in").

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Restore the file-size work bound before relying on it under the staging transaction. Equal closing-balance tuples can compare the same long, separately read currency values once per balance and still do quadratic work (`src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1238`, `src/autobook/pipeline/admission.py:186`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
