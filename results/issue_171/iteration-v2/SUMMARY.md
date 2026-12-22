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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (7 of 661 failed), green with it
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

Review issue #171’s OFX refusal scan for linear work and correct card issuer attribution across top-level bodies.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The exact holds, hash-call ceiling, and top-level sign-on boundary give observable criteria for the two defects. `brief.md:8`, `brief.md:10` |
| C2 Reproduction (red pre-fix) | PASS | With the parser change stashed, CPython 3.13 reproduced the wrong issuer hold, missing balance-conflict hold, and 1,001,000 balance hashes. `tests/test_admission.py:2783`, `tests/test_ofx.py:1940` |
| C3 Change | PASS | The production edits stay within the OFX reader, where the hold entries originate, and the admission tests use synthetic statements. `src/autobook/pipeline/statement_source.py:1165`, `tests/test_admission.py:2765` |
| C4 Verification (red→green) | PASS | The planned regressions ran without skips on genuine CPython 3.13.17. The two-file rerun went from 7 failed of 661 to 661 passed after restoring the parser change. `tests/test_admission.py:2783`, `tests/test_ofx.py:1940`, `gate-logs/C4-verify.log:186` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve readable issuer evidence through depth pruning and account for issuer comparison in the linear-work bound. The second-body admission check missed a balance-conflict hold, and the issuer comparison can still do work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:1393`, `src/autobook/pipeline/admission.py:445` |
| T1 Structure | PASS | Callers retain the same frozen `Scanned` value contract and receive distinct hold entries in encounter order. `src/autobook/pipeline/statement_source.py:413`, `src/autobook/pipeline/statement_source.py:1181`, `src/autobook/pipeline/statement_source.py:1210` |
| T2 Shape | PASS | The required threat-model update is present and covers both issuer provenance and the source of the balance-hashing cost. `.oss-scanner/threat_model.md:137`, `.oss-scanner/threat_model.md:171`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | FAIL | Comparing issuer text for every account in a shared entry makes the scan’s work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:1204`, `src/autobook/pipeline/statement_source.py:1393` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected path in merged history and closed or rejected work. The brief records searches for the production paths, and the single-commit snapshot leaves the changed tests and threat model unverified. `brief.md:21` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide at sign-off whether refused statements provide enough evidence to hold the correct card account across malformed-body boundaries. An unscoped correction hold leaves the admitted balance conflict unrecorded. `brief.md:26`, `src/autobook/pipeline/admission.py:441` |

### Implementation findings

- **Depth pruning can discard a readable issuer in a later body.** The same malformed body produced both issuer-specific holds in position one. After an empty top-level OFX body, it produced only a correction hold whose card identity had null issuer fields. Both calls refused the file. The parser marks later-body sign-on levels idle, so pruning can discard `SONRS` before its direct `FI` is read. The issuer needs to survive that pruning while the account, balance, and marker recovery covered by the existing deep-body cases is preserved. `src/autobook/pipeline/statement_source.py:935`, `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:975`, `tests/test_ofx.py:1855`
- **Issuer equality still repeats across accounts.** Instrumenting only issuer-text equality during the scan counted 3 comparisons with 3 accounts and 7 with 7 accounts in two bodies sharing the same statement data. Each comparison can traverse the same issuer prefix, even though the sign-on specifies each issuer once. Establish issuer equivalence outside the account loop to keep that path proportional to input size. `src/autobook/pipeline/statement_source.py:1202`, `src/autobook/pipeline/statement_source.py:1205`, `src/autobook/pipeline/statement_source.py:1393`

### Gate evidence

The target matched the bundle, and the patch was restored after the rerun. The independent hash count was 2,000 at 1,000 accounts and balances and 4,000 at 2,000. Docs, typos, and 19 import-boundary tests passed locally. Local collection found 2,934 tests with the optional Fava module skipped. Docker access was unavailable in the reviewer sandbox. The frozen container log records 2,934 collected, and the full nox log records 2,922 tests passed and success for the format, lint, type, licence, spelling, and docs sessions. `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 171 (refusal-scan-cost-and-card-issuers)

Lines are cited on the patched target at `$PDCA_TARGET` (`target/`). Probes ran in this cwd with
`python3.13 -I -B` and `python3.11 -I -B`, with `target/src` on `sys.path` (`probe.py`, `probe2.py`).

## Evidence: attempted to refute it, and could not

- `gate-logs/C4-verify.log` shows all seven new tests red with the production hunks reverted, and green with them in place.
  - Criterion (b), `tests/test_ofx.py:1915-1940`, really **ran**: it was not skipped. Its red leg fails on `1001000 hashes … for 1000 + 1000`, which is the brief's n²+n for unfixed 3.13. The 3.14 venv found `python3.13` with `which`.
  - My own run on the fixed tree gives **2000** calls on both 3.13 and 3.11. The bound is 8000. All 1000 entries are kept, each with all 1000 closings.
  - The subprocess imports the production module from the worktree, not a copy. It counts `EodBalance.__hash__` through `read_statements`, so the production path is what it measures.
  - Criterion (a), `tests/test_admission.py:2758-2787`, failed red with the pre-fix merge onto issuer A. That is the defect, not an incidental failure. Its "no issuer-A hold" assertion is meaningful, because pre-fix the hold landed on issuer A.
- I tried to break the de-duplication in `scanned()` (`src/autobook/pipeline/statement_source.py:1165-1210`) and could not:
  - Two `Scanned` values compare equal exactly when they have the same identity, the same markers and the same `shapes` number. The closings tuple is the first equal tuple, from the `setdefault` at `:1202`, so the `is` check at `:1185` is sound.
  - Output order is still insertion order.
  - `Scanned` is unchanged (`:414-420`), and `admission.py` is not edited.
- I tried to make the scan quadratic another way and could not:
  - I tried alternating issuers across bodies that repeat one shared entry, and many statements that share one closings tuple.
  - Each re-read of an entry costs O(accounts + closings) of that body's own text, so the cost stays linear in the file.
  - `admission._scan` and `_scan_covered` never hash a `Scanned` (`admission.py:441-457`, `:501`).
- I tried to break the issuer fix in shallow files and could not.
  - On 3.11, A+B, A+B+A, A+A+B and B+A+B+A all give the right issuer per body.
  - The iteration-1 nested-`OFX` escape is closed: `top` is only set when `not hidden`, at `:911-915`.

## Refutation that landed

- NEEDS-HUMAN [human] — **When a body after the first nests past the depth limit, its cards still lose their own issuer.** This breaks invariant (2) and the threat-model sentence the patch adds (`.oss-scanner/threat_model.md:138-140`: "each statement from the first sign-on of the top-level `OFX` it stands in").
  - **Cause.** `src/autobook/pipeline/statement_source.py:943-947` (`signon = here.path > 0 and self.tops == 1`) makes the sign-on path of bodies 2+ (`OFX`, `SONRS`, `FI`) levels that the scan does not read. `_let_go` (`:950-963`) then lets go of those levels first.
  - **Concrete case.** `deep = <OFX>` + 39×`<CCSTMTRS>` + `<CCACCTFROM><ACCTID>CARD-0001</CCACCTFROM>` + 39×`</CCSTMTRS>` + `sign_on("ISSUER B","2222")` + `</OFX>`.
    - `HEADER + deep` (the first body) scans the card as `("ISSUER B","2222")`.
    - `b.ofx(CARD, org="ISSUER A", fid="1111") + deep` (the second body) scans it as `(None, None)`.
  - **Second variant.** Put the statements inside the second body's `FI`, after `<ORG>`. The card is then scanned as `("ISSUER B", None)`, and the `FID` is lost.
  - **Effect.** Each identity maps to no configured card source (`admission.py:463-471`). A `balance_conflict` against issuer B's admitted statement is missed, and the `cash_correction` hold sits on an identity that is in no source.
  - **Not a regression.** Before the fix this card got issuer A, which is worse. The fix still leaves the corner it targets incomplete.
  - **Why it needs a human.** This is the deliberate trade-off that resolved the iteration-1 "bodies 2+ drop closings past the depth limit" finding. If bodies 2+ read their sign-on levels again, `_let_go` changes and closings drop again. A human must choose:
    - accept "issuer best-effort past the depth limit in bodies 2+", and narrow the threat-model sentence to match, or
    - require a let-go policy that keeps both the issuer and the scanned values.

## Gate claims

- `check-gates.json`: C4-ci ran only the `test-3.14` session (`gate-logs/C4-ci.log:31-37`).
  - The new issuer and depth tests have not run in-process on 3.11–3.13. The other interpreters here have no pytest, so I could not run them.
  - My 3.11 probes of the same issuer cases agree with the tests.
  - The brief already delegates this to the CI matrix as extra evidence, so this is not a refutation.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory review — security-review — NOT COMPLETED

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip.

- NEEDS-HUMAN — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve readable issuer evidence through depth pruning and account for issuer comparison in the linear-work bound. The second-body admission check missed a balance-conflict hold, and the issuer comparison can still do work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:1393`, `src/autobook/pipeline/admission.py:445`
- [ ] T5 Judgment — Confirm prior art by affected path in merged history and closed or rejected work. The brief records searches for the production paths, and the single-commit snapshot leaves the changed tests and threat model unverified. `brief.md:21`
- [ ] Validation — fitness-to-purpose — Decide at sign-off whether refused statements provide enough evidence to hold the correct card account across malformed-body boundaries. An unscoped correction hold leaves the admitted balance conflict unrecorded. `brief.md:26`, `src/autobook/pipeline/admission.py:441`
- [ ] **When a body after the first nests past the depth limit, its cards still lose their own issuer.** This breaks invariant (2) and the threat-model sentence the patch adds (`.oss-scanner/threat_model.md:138-140`: "each statement from the first sign-on of the top-level `OFX` it stands in").
- [ ] leaf produced no usable verdict (needs a human) — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.
- [ ] Scope risk: the brief names two defects, which is two logical fixes in one bundle. They are the hash cost and the per-body issuer. Both sit in `_Parse.scanned()`. Issue #171 lists them as items 1 and 2. They share no root cause, and the second needs a change to `_Parse` state: `self.issuer` is set once at `statement_source.py:1094-1096`. The brief also lets `admission._scan`, `_scan_covered` and `_attributed` change "only as far as required", which is open-ended. Consider whether the issuer fix could change the `Scanned` shape in a way the cost fix then has to follow. Also say what bounds the consumer edits, for example "no edits unless a test forces them".
- [ ] The root-cause framing of (1) is correct for 3.13 (`scanned()` at `:1143-1145` builds a `Scanned` key per account, and each key hashes the shared `closings` tuple). But the brief gives no design for "linear without relying on the interpreter". Possible designs: intern the closings tuple, hold its hash in a wrapper, or key by an entry id. The invariant "keep every account, closing balance and marker" is checkable only through the new tests. Check that Do's fix does not change `Scanned` equality or hash semantics that `Refused.scanned` consumers rely on.
- [ ] Criterion (b) is only verifiable if `python3.13` is present, and the brief admits a skip is not evidence. The brief puts the proof burden on C4 legs that "must show (b) ran". That depends on the host and is not a deterministic gate. It also runs `python3.13 -I` with the worktree's `src` on `sys.path`, and the test must locate the interpreter itself (`~/.local/bin/python3.13` exists here). I could not confirm that CI's 3.11–3.13 matrix, or the C4 sandbox, can find the interpreter. If it is absent, the criterion silently degrades to unverifiable. Consider requiring that the test hard-fail, not skip, when `AUTOBOOK_REQUIRE_PY313` is set, or state exactly where the skip is tolerated. A call-count assertion ("small constant times n") needs a concrete bound, such as ≤ 4·(A+B), fixed in the brief. Otherwise Do and the reviewer will argue over the threshold.
- [ ] Criterion (a) is very elaborate: two card sources, an admitted statement for issuer B on the same day, a `CORRECTFITID` record and a conflicting balance. It is feasible but fragile. The brief should confirm that the existing `_scan` really yields a `balance_conflict` hold once the identity is right. It needs an admitted statement whose closing is compared, and `_scan` only runs the per-account × per-closing loop "for identities that map to a source" (`:452-457`). The brief calls that loop out of scope, so a mismatch there would stall Do.
- [ ] Ignored-context / fix-direction risk: the existing case at `tests/test_admission.py:749-752` ("an FI inside the statement establishes nothing") means the per-body issuer must still come from the sign-on only. The brief mentions the case but not the mechanism that scopes the issuer to a body. A body boundary is needed, and what counts as one in malformed nesting is exactly the overlap with #172. The "Conflicts with: 172" declaration plus a wave-ordering note leaves a real merge conflict risk in `admission.py` and `statement_source.py`. Make sure the scheduler actually enforces the wave split.
- [ ] T5 Judgment — Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142`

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve readable issuer evidence through depth pruning and account for issuer comparison in the linear-work bound. The second-body admission check missed a balance-conflict hold, and the issuer comparison can still do work proportional to account count times common-prefix length. `src/autobook/pipeline/statement_source.py:946`, `src/autobook/pipeline/statement_source.py:1393`, `src/autobook/pipeline/admission.py:445`. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
