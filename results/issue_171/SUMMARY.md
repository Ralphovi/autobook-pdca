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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (7 of 662 failed), green with it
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

# Advisory review — NOT COMPLETED

The reviewer did not produce a verdict table (reviewer leaf failed: Command '['systemd-run', '--user', '--scope', '--quiet', '--collect', '--property', 'MemoryMax=16G', '--property', 'MemorySwapMax=0', '--property', 'ManagedOOMMemoryPressure=kill', '--', 'codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-c', 'model_reasoning_effort=high', '--json']' returned non-zero exit status 1.).

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip. See `check-review.error.log` in this bundle for the captured error.

- NEEDS-HUMAN — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.

### Advisory — adversary

# Adversarial review: issue 171 (refusal-scan-cost-and-card-issuers), iteration 4

**Verdict: I could not refute the fix.** I tried the evidence, the issuer fix, the cost fix and the reviewer's claims. Every attempt is listed below. No NEEDS-HUMAN [impl] finding came out of it. The admission-safety sign-off item the brief already flags as §6 by design still stands.

## The evidence

- **The red→green proof holds, and it ran on the production path.** `gate-logs/C4-verify.log`:
  - The red leg ran with the production hunks reverted. 7 of 662 failed.
  - Criterion (b), `tests/test_ofx.py:1866-1891`, failed in a python3.13 subprocess with `1001000 hashes of a closing balance`. That is exactly n²+n at n = 1,000, as the brief predicts.
  - The green leg shows 662 passed and 0 skipped, so (b) ran and was not skipped.
  - The subprocess imports `statement_source` from `Path(_source().__file__).parents[2]` (`tests/test_ofx.py:1872`). That is the same `src` the reverted or patched worktree holds, not a copy.
  - Criterion (a), `tests/test_admission.py:1646-1672`, goes through `world.propose`, so through admission → `read_statements` → `_scan`.
  - The interpreter order in `tests/test_ofx.py:1853-1861` matches the brief: `sys.executable` if it is ≤ 3.13, else which 3.13/3.12/3.11, else skip.
- **Attempted: could (a) pass for the wrong reason?** A wrong fix that gave every body the *last* issuer would still pass (a): body 1 under B matches the admitted −30.00, so it raises no extra hold. That wrong fix is caught by `tests/test_ofx.py:1590` (`_issuers(_body(A)+_body(B)) == [A, B]`) together with the unsigned-body cases at `:1592-1596`. The pair discriminates, so this is not a finding.
- **Observation, not blocking: (b) does not pin that closings are kept.** At `tests/test_ofx.py:1888-1890`, (b) asserts `entries == n` and the hash/eq bounds, but not that each entry still carries its n closing balances. A mutant that dropped closings from the scan would pass (b). That is exactly the "bought by dropping balances" route the brief's invariant forbids. The actual fix does not drop them: my differential runs (below) show scan output identical to the pre-fix code, and `tests/test_ofx.py:1959` (`len(held.closings) == balances`) partly covers this. It is noted as a possible hardening (`assert all(len(s.closings) == n ...)` in the subprocess script), not routed for a rebuild.

## The fix (`src/autobook/pipeline/statement_source.py`)

- **Attempted: single-body behaviour drifting from the pre-fix scan.** I ran the pre-fix module (`git show HEAD:…`) and the patched one side by side on 17,000 generated single-body files: random nesting of statements, accounts, balances, records, sign-on levels and `CORRECTFITID`, with 30-45 levels of `STMTRS`/`X` to drive `_let_go` (`:1030-1046`). That included 2,000 targeted sign-on/`FI` shapes with depth junk inside `FI`. The `Refused.scanned` output was identical in every case, in content and in order.
- **Attempted: an issuer crossing bodies.** I built 8,000 random 2-4-body files (on 3.14, plus 1,000 on python3.13). They mixed card and bank statements, an `FI` placed before or after the statements or missing, depth junk inside `FI`, and statements nested 30-42 deep. The oracle was each body scanned alone by the *pre-fix* code, then the results merged. The new multi-body scan matched it in every case. I found no case where `_signs_on` (`:917-927`), the `names[-1] == signon_at` test in `leaf` (`:944-951`) or the `bounds`/`issuers` run lookup in `scanned` (`:1293-1300`) mis-attributes an issuer.
- **Attempted: a shared entry read again under another issuer (`scanned`, `:1301-1312`).** The case was [E(A), E(B), E(A)] across bodies. The "kept, to be read again" branch only looks at `entries[slot+1]`, so the same object at non-adjacent slots would find its `accounts` list already popped. The only thing that can create such a gap is a re-report via `_count_marker` (`:821-836`) of a middle slot. That middle slot is nested in, and in the same body as, the later slot, and its re-report has the same accounts and closings with `markers=True`. Even if it happened, it would only drop a `markers=False` twin of an entry that is still reported, so no hold is lost. I could not build an input that reaches it: a marker after the inner statement closes lands in a let-go level with a statement open around it, and so counts as `loose` (`:814-815`). Not a finding.
- **Attempted: the `_count_marker` early return (`:828-829`) losing an account or balance read after the first marker.** `_let_go` (`:1036-1046`) only lets go of a statement once every level kept above it belongs to an inner statement, and anything opened under a let-go statement gets `found=None` (`:982`). So nothing more is collected for it. The differential fuzz with deep `STMTRS` chains agrees. Not a finding.
- **Attempted: super-linear cost on 3.11, 3.12 and 3.13.** I counted `EodBalance.__hash__`/`__eq__` calls and timed sizes from 2k to 32k on the following inputs:
  - the brief's n×n file;
  - √n bodies alternating issuer, each holding an identical card statement with √n accounts and √n balances (shared entries read again);
  - √n identical card statements with √n accounts each;
  - bodies with 2,000-character common-prefix ORGs;
  - n repeats of a 200-character ACCTID.

  Every one grew linearly. For example, the n×n file had 32,000 hashes and 0 eq calls at n = 32k, in 0.46 s on 3.13. Shapes are numbered by SipHash of their bytes, so amounts that hash alike do not cluster (`number_of`, `:1257-1267`).
- **Attempted: an `array('q')` overflow in `number_of`.** Amounts are bounded to int64 by `_cents` (`_CENTS_MIN/_MAX`, `:203-204`), and `hash()` fits in a `q`. Not a finding.

## The verdict

- **Claim checked: "admission.py needs no edits" and "Scanned unchanged".** Both hold: the diff does not touch `admission.py`, and `Scanned` is unchanged. The `T2-threat-model` claim (`.oss-scanner/threat_model.md:138-141,172-181`) describes the as-built behaviour. Its caveat about a fixed `PYTHONHASHSEED` is the same known residual the file already records for tag names. It is not new debt the patch hides.
- **Nothing I could fault in the reviewer's pass.** C4-ci (2923 passed), C4-verify (red 7 → green 662, with (b) not skipped), and testenv-collect all show real evidence. T4 is deferred until publish, as it should be.

Attempted to refute: the red→green evidence, whether (a) and (b) discriminate, single-body equivalence, cross-body issuer leakage, shared-entry re-reads, the marker short-circuit, linear cost on 3.11 to 3.13, and int64 packing. I could not refute any of them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: the refused statement file's bytes (OFX bodies, sign-on FI ORG/FID, ACCTID, LEDGERBAL, correction markers, nesting depth), read by `_Parse` in `statement_source.py` under the store write transaction (`admission.py:181-205`). The threat model counts this as untrusted input.

Checked against the threat model's "what must hold" items for issuer provenance, bounded scan cost and "never another body's issuer":

- Issuer provenance: the patch sets `signon`/`signed` per top-level body and resets them in the top-level-count path. `_body_ended` then records the issuer by run. A body with no FI gets `(None, None)`. A nested `<OFX>` takes the enclosing body's issuer. The new tests cover the later-body issuer read past the depth limit and the hidden-in-`<X>` case. I found no way for an issuer to cross bodies.
- Merging: `add()` keys an entry by identity, markers and the balance-shape number. `number_of` resolves hash collisions by comparing the balance tuples and probing to the next number, and returns the first-read tuple object. The `kept.closings is closings` shortcut is therefore sound, and two different shapes are never merged. A crafted collision costs at most one balance-by-balance comparison per equal-number pair. The adversarial test covers amounts that hash alike (modulo 2**61-1).
- Cost: the long-currency and long-issuer `_text` interning is bounded by file size. The "first marker only" re-report removes a per-marker cost. The ≤3.13 subprocess test counts `__hash__` and `__eq__` calls with `-I`, uses synthetic data, and does not time anything.
- Hold completeness: nothing is truncated, so no `balance_conflict` or `cash_correction` hold is dropped. The new admission test asserts the holds name only the issuer-B identity.
- Privacy, ledger writes, money and the boundary: no float, ledger write or model path is touched. The test data is synthetic.

No finding. Two residual notes, neither a finding:
- The scan's complexity is now much higher: `scanned()`, `_body_ended`, `_signs_on` and the interning, in a security-critical admission path. The tests are thorough but are example-based. A differential or fuzz check of the new scan against the old one's set of entries (modulo issuer attribution) would add assurance.
- The `PYTHONHASHSEED`-fixed collision caveat is documented in the threat model update. That is a documented known limitation, not new.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] leaf produced no usable verdict (needs a human) — re-run the Check reviewer; this bundle has no advisory review and must not be accepted until one exists.
- [x] item by design. No external dependency was missing: `python3.13` was
- [x] Scope risk: the brief names two defects, which is two logical fixes in one bundle. They are the hash cost and the per-body issuer. Both sit in `_Parse.scanned()`. Issue #171 lists them as items 1 and 2. They share no root cause, and the second needs a change to `_Parse` state: `self.issuer` is set once at `statement_source.py:1094-1096`. The brief also lets `admission._scan`, `_scan_covered` and `_attributed` change "only as far as required", which is open-ended. Consider whether the issuer fix could change the `Scanned` shape in a way the cost fix then has to follow. Also say what bounds the consumer edits, for example "no edits unless a test forces them".
- [x] The root-cause framing of (1) is correct for 3.13 (`scanned()` at `:1143-1145` builds a `Scanned` key per account, and each key hashes the shared `closings` tuple). But the brief gives no design for "linear without relying on the interpreter". Possible designs: intern the closings tuple, hold its hash in a wrapper, or key by an entry id. The invariant "keep every account, closing balance and marker" is checkable only through the new tests. Check that Do's fix does not change `Scanned` equality or hash semantics that `Refused.scanned` consumers rely on.
- [x] Criterion (b) is only verifiable if `python3.13` is present, and the brief admits a skip is not evidence. The brief puts the proof burden on C4 legs that "must show (b) ran". That depends on the host and is not a deterministic gate. It also runs `python3.13 -I` with the worktree's `src` on `sys.path`, and the test must locate the interpreter itself (`~/.local/bin/python3.13` exists here). I could not confirm that CI's 3.11–3.13 matrix, or the C4 sandbox, can find the interpreter. If it is absent, the criterion silently degrades to unverifiable. Consider requiring that the test hard-fail, not skip, when `AUTOBOOK_REQUIRE_PY313` is set, or state exactly where the skip is tolerated. A call-count assertion ("small constant times n") needs a concrete bound, such as ≤ 4·(A+B), fixed in the brief. Otherwise Do and the reviewer will argue over the threshold.
- [x] Criterion (a) is very elaborate: two card sources, an admitted statement for issuer B on the same day, a `CORRECTFITID` record and a conflicting balance. It is feasible but fragile. The brief should confirm that the existing `_scan` really yields a `balance_conflict` hold once the identity is right. It needs an admitted statement whose closing is compared, and `_scan` only runs the per-account × per-closing loop "for identities that map to a source" (`:452-457`). The brief calls that loop out of scope, so a mismatch there would stall Do.
- [x] Ignored-context / fix-direction risk: the existing case at `tests/test_admission.py:749-752` ("an FI inside the statement establishes nothing") means the per-body issuer must still come from the sign-on only. The brief mentions the case but not the mechanism that scopes the issuer to a body. A body boundary is needed, and what counts as one in malformed nesting is exactly the overlap with #172. The "Conflicts with: 172" declaration plus a wave-ordering note leaves a real merge conflict risk in `admission.py` and `statement_source.py`. Make sure the scheduler actually enforces the wave split.
- [x] T5 Judgment — Confirm prior-art coverage for the changed paths — the brief records the production-path search of merged and closed work, and the disposable checkout only exposes the synthetic base commit. `brief.md:21`, `src/autobook/pipeline/statement_source.py:1142`
- [x] T5 Judgment — Confirm prior art by affected path in merged history and closed or rejected work. The brief records searches for the production paths, and the single-commit snapshot leaves the changed tests and threat model unverified. `brief.md:21`
- [x] **When a body after the first nests past the depth limit, its cards still lose their own issuer.** This breaks invariant (2) and the threat-model sentence the patch adds (`.oss-scanner/threat_model.md:138-140`: "each statement from the first sign-on of the top-level `OFX` it stands in").
- [x] C1 Spec — Confirm prior-art clearance by the changed paths before sign-off. The brief records merged parser and admission history and a PR search for the scan, while the one-commit target cannot corroborate closed or rejected work across the changed paths (`brief.md:21`).
- [x] T5 Judgment — Confirm the issuer-specific admission hold policy for refused multi-body files. Both hold types can stop booking for an affected account, so the scope of the hold owes human sign-off (`tests/test_admission.py:2783`, `docs/design/proposals/draft/0005-beancount-ledger.md:597`).
- [x] **One missing `</FI>` in body 1 still gives a later body's card issuer A.** The fix does not cause this; it is unchanged from before the fix. Repro, after `b.HEADER`:

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Check reviewer leaf fails when Codex has approval prompts enabled (infra, not substantive); set `approval_policy="never"` for the reviewer leaf so the failure isn't counted as a substantive needs-a-human problem.
- Missing `</FI>` in body 1 lets a later body's card take the first body's issuer (pre-existing, malformed-file attribution) — follow up in #172.
