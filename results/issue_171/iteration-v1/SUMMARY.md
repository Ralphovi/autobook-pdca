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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (6 of 657 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/statement_source.py — decide at sig
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #171 to make the refused OFX hold scan scale linearly and attribute each card’s holds to the issuer of its own top-level OFX body.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Both regressions have measurable outcomes and a defined body boundary, so an issuer mix-up and excessive scan work can be identified independently. `tests/test_admission.py:2783`, `tests/test_ofx.py:1872` |
| C2 Reproduction (red pre-fix) | PASS | Stashing the production change reproduced the wrong-issuer correction hold and missing balance-conflict hold, plus 1,001,000 balance hashes against the 8,000 limit on Python 3.13.17. `tests/test_admission.py:2783`, `tests/test_ofx.py:1872` |
| C3 Change | PASS | The patch stays within parsing and regression tests, preserving the frozen scan value contract used by admission and leaving malformed-file source attribution to #172. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/admission.py:328` |
| C4 Verification (red→green) | PASS | The independent Python 3.13.17 run moved from six expected failures to 657 passes with no skips, and the frozen C4 logs establish the pinned CI gate and container collection results. `tests/test_ofx.py:1869`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve actual nesting after depth pruning — the retained root can qualify a nested OFX for sign-on collection, so a refused card can be held under an issuer outside its body. `src/autobook/pipeline/statement_source.py:913`, `src/autobook/pipeline/statement_source.py:965`, `src/autobook/pipeline/admission.py:441` |
| T1 Structure | PASS | The scan still supplies identities, correction markers and balances through the same admission boundary, so refusal and hold recording continue through the existing transaction. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/admission.py:426` |
| T2 Shape | NEEDS-HUMAN | Decide the required threat-model update at sign-off — the as-built model describes issuer provenance and bounded malformed-file costs, both material to admission under the store lock. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:164`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The declared Python 3.13 dependency was exercised and the fixed run used 2,000 hashes while retaining all 1,000 accounts and 1,000 balances per entry. `tests/test_ofx.py:1847` |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on issuer-specific correction and balance-conflict holds for refused files with multiple bodies — a hold can pause booking for the affected card source. `src/autobook/pipeline/admission.py:441`, `tests/test_admission.py:2783` |

The isolated parser-state check observed no issuer for a nested sign-on while its enclosing element was retained. With that enclosing element still logically open and omitted from the retained stack, the same nested sign-on populated issuer slot 0. The current nested-OFX test covers an enclosing element that stays on the stack. `src/autobook/pipeline/statement_source.py:1110`, `tests/test_ofx.py:1787`

Local nox passed spelling, docs and the 52 licence-checker tests. The remaining nox sessions required dependencies absent from the review environment’s cache. Host collection found 2,930 tests with the expected Fava module skip. The frozen logs show all eight pinned nox sessions passing, 2,918 non-live tests passing and 2,930 tests collected inside the container. `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory review — security-review — NOT COMPLETED

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip.

- NEEDS-HUMAN — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve actual nesting after depth pruning — the retained root can qualify a nested OFX for sign-on collection, so a refused card can be held under an issuer outside its body. `src/autobook/pipeline/statement_source.py:913`, `src/autobook/pipeline/statement_source.py:965`, `src/autobook/pipeline/admission.py:441`
- [ ] T2 Shape — Decide the required threat-model update at sign-off — the as-built model describes issuer provenance and bounded malformed-file costs, both material to admission under the store lock. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:164`, `gate-logs/T2-threat-model.log:10`
- [ ] T5 Judgment — Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142`
- [ ] Validation — fitness-to-purpose — Sign off on issuer-specific correction and balance-conflict holds for refused files with multiple bodies — a hold can pause booking for the affected card source. `src/autobook/pipeline/admission.py:441`, `tests/test_admission.py:2783`
- [ ] **The scan now drops a closing balance, an account or a marker that it reports today, in bodies 2+ nested past the depth limit.** The cause is `src/autobook/pipeline/statement_source.py:913-918` (`first or parent.tag == _ROOT`) together with `:925` (`here.reads = … or here.path > 0`). These make every top-level `<OFX>` after the first a level the scan reads, together with its `SIGNONMSGSRSV1`/`SONRS`. Before the fix those levels were idle. That changes which level `_let_go` (`:950-963`) lets go of past `_MAX_DEPTH`. Two concrete cases, each after `b.HEADER`:
- [ ] **An `<OFX>` nested below the top level can still become a body.** The new disjunct at `statement_source.py:916` ignores `hidden`. When a non-OFX top-level element (an idle level) is let go past the depth limit, `stack[-1]` becomes the root while the element is still open. An `<OFX>` opened inside it then gets `path = 1`, and its FI is recorded via `setdefault(self.tops - 1, …)` (`:1110`) as that top-level element's issuer.
- [ ] leaf produced no usable verdict (needs a human) — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/statement_source.py — decide at sig
- [ ] Scope risk: the brief names two defects, which is two logical fixes in one bundle. They are the hash cost and the per-body issuer. Both sit in `_Parse.scanned()`. Issue #171 lists them as items 1 and 2. They share no root cause, and the second needs a change to `_Parse` state: `self.issuer` is set once at `statement_source.py:1094-1096`. The brief also lets `admission._scan`, `_scan_covered` and `_attributed` change "only as far as required", which is open-ended. Consider whether the issuer fix could change the `Scanned` shape in a way the cost fix then has to follow. Also say what bounds the consumer edits, for example "no edits unless a test forces them".
- [ ] The root-cause framing of (1) is correct for 3.13 (`scanned()` at `:1143-1145` builds a `Scanned` key per account, and each key hashes the shared `closings` tuple). But the brief gives no design for "linear without relying on the interpreter". Possible designs: intern the closings tuple, hold its hash in a wrapper, or key by an entry id. The invariant "keep every account, closing balance and marker" is checkable only through the new tests. Check that Do's fix does not change `Scanned` equality or hash semantics that `Refused.scanned` consumers rely on.
- [ ] Criterion (b) is only verifiable if `python3.13` is present, and the brief admits a skip is not evidence. The brief puts the proof burden on C4 legs that "must show (b) ran". That depends on the host and is not a deterministic gate. It also runs `python3.13 -I` with the worktree's `src` on `sys.path`, and the test must locate the interpreter itself (`~/.local/bin/python3.13` exists here). I could not confirm that CI's 3.11–3.13 matrix, or the C4 sandbox, can find the interpreter. If it is absent, the criterion silently degrades to unverifiable. Consider requiring that the test hard-fail, not skip, when `AUTOBOOK_REQUIRE_PY313` is set, or state exactly where the skip is tolerated. A call-count assertion ("small constant times n") needs a concrete bound, such as ≤ 4·(A+B), fixed in the brief. Otherwise Do and the reviewer will argue over the threshold.
- [ ] Criterion (a) is very elaborate: two card sources, an admitted statement for issuer B on the same day, a `CORRECTFITID` record and a conflicting balance. It is feasible but fragile. The brief should confirm that the existing `_scan` really yields a `balance_conflict` hold once the identity is right. It needs an admitted statement whose closing is compared, and `_scan` only runs the per-account × per-closing loop "for identities that map to a source" (`:452-457`). The brief calls that loop out of scope, so a mismatch there would stall Do.
- [ ] Ignored-context / fix-direction risk: the existing case at `tests/test_admission.py:749-752` ("an FI inside the statement establishes nothing") means the per-body issuer must still come from the sign-on only. The brief mentions the case but not the mechanism that scopes the issuer to a body. A body boundary is needed, and what counts as one in malformed nesting is exactly the overlap with #172. The "Conflicts with: 172" declaration plus a wave-ordering note leaves a real merge conflict risk in `admission.py` and `statement_source.py`. Make sure the scheduler actually enforces the wave split.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve actual nesting after depth pruning — the retained root can qualify a nested OFX for sign-on collection, so a refused card can be held under an issuer outside its body. `src/autobook/pipeline/statement_source.py:913`, `src/autobook/pipeline/statement_source.py:965`, `src/autobook/pipeline/admission.py:441`; T2 Shape — Decide the required threat-model update at sign-off — the as-built model describes issuer provenance and bounded malformed-file costs, both material to admission under the store lock. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:164`, `gate-logs/T2-threat-model.log:10`; **The scan now drops a closing balance, an account or a marker that it reports today, in bodies 2+ nested past the depth limit.** The cause is `src/autobook/pipeline/statement_source.py:913-918` (`first or parent.tag == _ROOT`) together with `:925` (`here.reads = … or here.path > 0`). These make every top-level `<OFX>` after the first a level the scan reads, together with its `SIGNONMSGSRSV1`/`SONRS`. Before the fix those levels were idle. That changes which level `_let_go` (`:950-963`) lets go of past `_MAX_DEPTH`. Two concrete cases, each after `b.HEADER`:; **An `<OFX>` nested below the top level can still become a body.** The new disjunct at `statement_source.py:916` ignores `hidden`. When a non-OFX top-level element (an idle level) is let go past the depth limit, `stack[-1]` becomes the root while the element is still open. An `<OFX>` opened inside it then gets `path = 1`, and its FI is recorded via `setdefault(self.tops - 1, …)` (`:1110`) as that top-level element's issuer.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
