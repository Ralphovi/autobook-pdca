# Result — issue 240 / reader-existing-trade-evidence

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: Criteria B1–B6 below all hold. They are proven through the
  reader's public API by tests that build synthetic ledgers in `tmp_path`.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (148 of 148 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/reader.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Extend Autobook’s `existing` ledger contract so cash matching can identify trade evidence and settlement screens can see every eligible movement in their window.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 and the settled zero-posting rule give B1–B6 a concrete test oracle for both trade classification and settlement completeness. `docs/design/proposals/draft/0005-beancount-ledger.md:305`, `docs/design/proposals/draft/0005-beancount-ledger.md:3521`, `brief.md:115`, `brief.md:167` |
| C2 Reproduction (red pre-fix) | PASS | With the test files in place and the production hunks stashed, all 148 tests ran and failed in their bodies because the prior API lacks the required request fields or settlement window type. `tests/ledger/test_existing.py:106`, `tests/ledger/test_existing_evidence.py:91`, `gate-logs/C4-verify.log:7508` |
| C3 Change | PASS | The six changed paths cover the reader, wire contract, tests and required documentation. The constructor search found only test callers, and the prerequisite’s caller uses the new inputs explicitly. `src/autobook/book/reader.py:222`, `src/autobook/contracts.py:305`, `tests/ledger/test_existing.py:106`, `docs/design/architecture/05-building-block-view.md:120` |
| C4 Verification (red→green) | PASS | Restoring the production hunks turned all 148 failures into passes. The frozen host gate passed 2,540 tests, and the frozen book image collected 2,552 tests. The reviewer sandbox limits are recorded below. `gate-logs/C4-verify.log:7509`, `gate-logs/C4-ci.log:105`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | Cash matching gets trade evidence from the loaded postings and commodity declarations, and settlement evidence includes genuine movements even when their net is zero. The public-API tests exercise the rule branches and a real generated pad. `src/autobook/book/reader.py:892`, `src/autobook/book/reader.py:932`, `tests/ledger/test_existing_evidence.py:263`, `tests/ledger/test_existing_evidence.py:509` |
| T1 Structure | PASS | Ledger interpretation stays in the reader, with one projection for candidate and settlement entries. The import-boundary scanner passed all 19 checks. `src/autobook/book/reader.py:946`, `tests/test_import_boundary.py:46` |
| T2 Shape | PASS | Both sections round-trip with the same strict boolean and decimal-text checks, and settlement entries retain content-based identity. The threat model accounts for the added in-process payee and narration flow. `src/autobook/contracts.py:546`, `src/autobook/contracts.py:1071`, `.oss-scanner/threat_model.md:464`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | A public-API probe with ledger reload disabled and decimal precision set to one preserved a sub-cent USD movement and a cancelling EUR entry through JSON. `src/autobook/book/reader.py:222`, `src/autobook/book/reader.py:848`, `src/autobook/book/reader.py:959` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The deferred gate performs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the changed test and documentation paths, and record #238’s ordering edge when it is briefed — both slices bump the same contract version. `brief.md:54`, `brief.md:106` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that #127 can use this evidence to protect trade entries from cash matching and surface settlement conflicts before approval — verification for this slice ends at the reader contract. `docs/design/proposals/draft/0005-beancount-ledger.md:3540`, `docs/design/proposals/draft/0005-beancount-ledger.md:3552`, `brief.md:91` |

- The local Python 3.14 nox run passed format, lint, types, licences, spelling and docs. Its suite passed 2,440 tests. The remaining 100 outcomes came from the sandbox denying loopback socket creation in Paperless tests, which a direct socket probe reproduced. Local host collection succeeded for all 2,555 tests. Docker access was unavailable locally, so the image collection verdict uses the frozen gate log. `tests/test_paperless.py:115`, `tests/test_paperless.py:780`, `gate-logs/C4-ci.log:105`, `gate-logs/C4-testenv-collect.log:42`
- The brief records path searches for `reader.py` and `contracts.py`, names four merged changes and reports zero open or closed-unmerged PRs touching those paths. It also records rejected parent rounds. The supplied Git history contains only the synthetic base commit, so the bundle cannot establish merged and closed/rejected coverage for the two test files, the architecture page and the threat model. `brief.md:106`
- The first docs run used the test suite’s default temporary directory. The later nox run set `TMPDIR` inside the review workspace and repeated the docs checks.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue_240 (reader-existing-trade-evidence)

Toolchain: I set up a scratch venv (beancount 3.2.3, pytest) in the leaf cwd and re-ran the evidence against `$PDCA_TARGET`. **Green reproduced:** `tests/ledger/test_existing.py` + `tests/ledger/test_existing_evidence.py` gave 148 passed. **Red reproduced:** on a copy with `src/` reverted to the pre-fix base, all 148 failed. The verdict below is therefore not provisional.

## Refutation attempts

- **Red leg proves the API changed, not the behaviour. Attempted; could not refute the evidence.** Every red failure in the reverted copy is a signature-level error before any assertion runs. In `test_existing_evidence.py` (62 tests) that is 23× `TypeError: ExistingRequest.__init__() got an unexpected keyword argument 'clearing_accounts'`, 35× `AttributeError: … no attribute 'SettlementWindow'`, plus regex mismatches on the same causes. The `check-gates.json` C4-verify row ("red without the fix (148 of 148 failed)") therefore does not show by itself that any B-criterion assertion tells right from wrong. The brief anticipated this ("every test fails in its body"). To close the gap I ran seven mutants of `_TradeRules`/`_settlement` (`src/autobook/book/reader.py:893-905`, `:941`) against the green test file. Each one was killed:
  - dropped the `moves` filter: 5 failed;
  - no subtraction of securities from known currencies (`:885`): 1 failed;
  - "either currency known" in place of "both": 3 failed;
  - no cost branch: 1 failed;
  - no securities branch: 3 failed;
  - `>= 4` in place of `>= 3`: 1 failed;
  - settlement filtered on the net sum in place of "any non-zero posting": 1 failed.

  The green-side assertions do pin every branch of B1–B4 and B6, and they go through the production path (`reader.read` → `Reading.existing`), not a re-implementation.
- **Fix edge, posting count vs. account count (`src/autobook/book/reader.py:893-897`). Not a defect.** `Giro −50 / Giro −50 / Lebensmittel +100` (two accounts, three moving postings, one in a settlement account) is flagged `True` (probe). That follows the literal "three or more postings that move something" in the brief and §18.1, and it errs toward more checked (§11.3). I note it but don't raise it.
- **Fix edge, sub-account of a clearing account (`src/autobook/book/reader.py:900`). Not a defect.** A posting to `Aktiva:Broker:Clearing:Sub` with `clearing_accounts=(Aktiva:Broker:Clearing,)` is not flagged (probe). Proposal 0005 `:305` and the brief name configured accounts, and in Beancount a posting to a child account does not move its parent. Exact match is the defensible reading, so I don't raise it.
- NEEDS-HUMAN [human] — **Request consistency, a settlement window whose account is not in `settlement_accounts` (`src/autobook/contracts.py:322-326`, `src/autobook/book/reader.py:880-886`).** `ExistingRequest(…, settlement_accounts=(), settlement_windows=(SettlementWindow(Giro, …),))` is accepted. Probe: the window's three-posting `Girokonto −100 / Lebensmittel 95 / Gebuehren 5` entry comes back with `trade_evidence=False`, because branch 2 only sees the separate `settlement_accounts` list. The brief makes the four inputs required precisely so that "an omitted … settlement list would silently flag fewer trades". This mismatch gets around that guard. The fix is cheap: refuse a window whose account is not listed. The brief does not ask for it, though, and #36 (the first caller) will build both inputs from the same configuration. Whether the contract should enforce it is a scope call, not a builder slip.
- **Failure surface widened, an unbooked-cost (plugin `CostSpec`) entry anywhere in a settlement window (`src/autobook/book/reader.py:951-957` via `_existing_posting`). Attempted; not a refutation.** Before, such an entry failed `existing` only if it was an exact-amount candidate. Now it fails the whole request if it merely moves a settlement account in a window. This matches child-1's documented "fail rather than answer without an entry it must hold" rule (ch.5 §5.1), and the building-block doc is updated to say so (`docs/design/architecture/05-building-block-view.md`, the `CostSpec` bullet). Leaving the entry out would break the brief's second invariant. Under the rubric's *Failure granularity* class this is deliberate, not a per-row problem that halts the batch.
- **Contract (`src/autobook/contracts.py:498`, `:688-691`, `:540-560`). Attempted; could not refute.**
  - `_flag` uses `type(value) is bool`, so `1`, `0`, `1.0` and `"true"` are refused (tested).
  - `SettlementResult` re-checks "dated in window" and "moves the account" at parse time, with the same non-zero rule as the reader (`ExistingEntry.moves`, `contracts.py:417-419`).
  - The claim-key-in-`ids` rule is extended to settlement entries (`contracts.py:621-633`).
  - Version 1 is refused through the constant.
  - No float reaches a `Decimal`.
  - No other `ExistingRequest` constructor exists on the base (grep of `src` and `tests`), so the brief's "update every caller" holds.
- **Reviewer rationalization check.** I don't think any claim in `check-gates.json` is unwarranted beyond the C4-verify red-leg caveat above, and the mutation probes cover that one. T2 is satisfied by a real edit to the threat-model reader paragraph naming the `settlement` section. T4 is deferred to publish, which is correct for a draft.

Summary: I tried to refute the evidence (signature-only red, mirrored implementation), the fix (posting-count, sub-account, zero legs, net-zero settlement movement, securities vs. known currencies, unbooked cost) and the contract (bool/int confusion, window checks, claim keys). None of them broke the fix. The one open item is the request-consistency question above, tagged `[human]` for scope.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — reader-existing-trade-evidence (#240)

**Attacker-reachable inputs touched: none.** The diff changes only the reader's `existing` contract (`src/autobook/book/reader.py`, `src/autobook/contracts.py`). This code reads the loaded ledger, which the threat model trusts once the load guards pass (`.oss-scanner/threat_model.md:568-571`; plugins count as the user's own configuration, item 4 at `:533-552`). It also reads an `ExistingRequest` that the pipeline builds in process. No pipeline caller exists yet: `ExistingRequest` and `parse_existing` are used only in `contracts.py`, `reader.py` and the tests. No OFX text, review file, paperless data, model output or rule pack reaches the changed lines, and nothing is written. The harm the threat model counts here is accidental: a trade leg that the flag misses could be matched by a cash line. So I checked that path for correctness.

## What I checked (no finding)

- **The flag's branches use the movement rule, so a zero posting does not count** (`src/autobook/book/reader.py:182-203` in the patch, `_TradeRules.flags`). `ExistingPosting.moves` is a `@property` (`src/autobook/contracts.py:383-387`), so `posting.moves` without a call is correct. If it were a bound method it would always be truthy and every branch would count zero legs. `Decimal(text) != 0` treats `0.00` and `-0` as not moving.
- **A security declaration wins over a known currency.** `currencies = known_currencies - securities`, where `securities` comes from `_securities` (`reader.py:673-688`), as the brief requires. A price whose currency is a declared security, or any currency the request did not list, sets the flag. When a currency is unlisted, the check errs toward checking more (§11.3).
- **Cost and price reach the flag.** `_existing_posting` (`reader.py:1011-1036`) carries `cost` and `price` without dropping either. A plugin's unbooked `CostSpec` still raises `TypeError`, which now also covers settlement entries. That is fail-closed, and the patch documents it (05-building-block-view.md hunk).
- **The settlement section's filter matches the contract's own check.** `_settlement` keeps a row when `any(numbers)` holds for the account's Beancount Decimals. `SettlementResult.__post_init__` rechecks the same thing with `entry.moves(account)` and the window dates. Pad-generated entries are already removed by `_existing_rows` (`reader.py:798-810`). Self-cancelling `+100/−100` entries are kept, which errs toward more evidence.
- **The claim-key binding is extended to settlement entries.** In `ExistingContract.__post_init__`, an `autobook-id` claim key on a settlement entry must name an entry that `ids` lists. So a hand-written entry cannot borrow an ID through the new section.
- **Parse strictness.** `trade_evidence` goes through `_flag` (`contracts.py:688-691`, `type(value) is not bool`), so `0`, `1` and `1.0` are refused. The version is bumped and only that version is accepted. `settlement` and `trade_evidence` are required keys.
- **No defaults on the request.** The four new `ExistingRequest` fields have no default, and their shape is checked (`_accounts`, `_currencies`, `_items`). Leaving a clearing or settlement list out raises an error instead of quietly flagging fewer trades.
- **Money.** Net movements still go through `_exact_sum` and `identity.number_text`. No float is introduced.
- **Privacy.** The settlement section carries ledger payee and narration to the pipeline in process. The threat-model reader paragraph now says so (`.oss-scanner/threat_model.md:463-469`, T2 gate passes). No log, export or adapter path is added.
- **Resource use.** The work is O(settlement windows × transactions), driven by a request the pipeline builds, so it is not out of proportion to any untrusted input.
- **Tests** (`tests/ledger/test_existing_evidence.py`) cover each branch on its own (active and retired clearing accounts), the zero-leg negatives, a declared security against a known currency, each of the three security markers, all settlement inclusions and exclusions, and parse refusals. C4-verify shows the tests red without the fix (148 of 148) and green with it.

No findings.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior-art coverage for the changed test and documentation paths, and record #238’s ordering edge when it is briefed — both slices bump the same contract version. `brief.md:54`, `brief.md:106`
- [x] Validation — fitness-to-purpose — Confirm that #127 can use this evidence to protect trade entries from cash matching and surface settlement conflicts before approval — verification for this slice ends at the reader contract. `docs/design/proposals/draft/0005-beancount-ledger.md:3540`, `docs/design/proposals/draft/0005-beancount-ledger.md:3552`, `brief.md:91`
- [x] **Request consistency, a settlement window whose account is not in `settlement_accounts` (`src/autobook/contracts.py:322-326`, `src/autobook/book/reader.py:880-886`).** `ExistingRequest(…, settlement_accounts=(), settlement_windows=(SettlementWindow(Giro, …),))` is accepted. Probe: the window's three-posting `Girokonto −100 / Lebensmittel 95 / Gebuehren 5` entry comes back with `trade_evidence=False`, because branch 2 only sees the separate `settlement_accounts` list. The brief makes the four inputs required precisely so that "an omitted … settlement list would silently flag fewer trades". This mismatch gets around that guard. The fix is cheap: refuse a window whose account is not listed. The brief does not ask for it, though, and #36 (the first caller) will build both inputs from the same configuration. Whether the contract should enforce it is a scope call, not a builder slip.
- [x] **The brief narrows §18.1's three-postings branch, which works against its own invariant.** Proposal `docs/design/proposals/draft/0005-beancount-ledger.md:3524-3527` says an entry is trade evidence if, "on a settlement account, it has three or more postings (… whatever its other accounts …)". That counts postings, not non-zero postings. The brief's branch 2 (`brief.md:99`) and B3's second bullet (`brief.md:126-127`) count only postings that "move something". So a two-leg settlement entry with a `0.00` third leg is left unflagged. That flags *fewer* entries than the spec text, and the brief's own invariant says "evidence screens err toward more checked, never less (§11.3)" (`brief.md:27-28`). The brief says this rule was pinned from the rejected `issue_35/iteration-v1..v3` findings (`brief.md:88-90`), but those findings are not in this bundle, so I cannot confirm them. A human should confirm that the narrowing is a ratified reading of §18.1 and not a regression toward checking less. If it is ratified, the brief should cite where.
- [x] **The settlement section uses "moves", which matches §4.4 but not §18.1's settlement screen.** §4.4 (`0005-beancount-ledger.md:305`) says "every entry in the window that moves the settlement account". §18.1 (`:3552-3555`) says "the set of entries in that account within the match window — **every** entry there". B4 excludes "an entry whose only posting there is `0.00`" (`brief.md:133`), so it takes the §4.4 reading over §18.1 without saying the two sections differ. The brief should name which section wins and why, or the reviewer at Check has no rule to judge B4 by.
- [x] **The prerequisite is not merged, and the base on main has no `existing` contract.** `dependency-state.json` shows `239` exists with state `PLANNED`, not merged. On `main` today, `reader.py:5` says "The ``existing`` contract arrives with the matcher", and `contracts.py:6` lists `existing` as not yet present. The falsifiability claim "with this child's production hunks reverted (child-1's contract present) … the version is 1" (`brief.md:17-19`) can only hold once 239 has merged to `main`. The declaration is correct. But this bundle must not be dispatched while 239 is in any state short of merged, or Do builds on a base that lacks every symbol it extends.
- [x] **A prerequisite gate fix is undeclared, and "External dependencies: none" contradicts it.** The brief says red→green evidence needs "the same human-owned `run-verify.sh:209` / `--strict-markers` fix" to have landed, "or no red→green evidence exists" (`brief.md:24-25`). That precondition appears neither in `Depends on` nor in `External dependencies` (`brief.md:75`). `engine/scripts/run-verify.sh` is not in the target checkout, so I cannot check whether the fix has landed. If it has not, every criterion B1–B6 cannot be checked at C4. It should be declared as a tracked prerequisite, with an id or commit.
- [x] **Two parts of the scope are conditional, so a reviewer cannot tell from the brief whether they are done.**
- [x] (minor) — **B6 tests only one of the three security markers.** `reader._securities` (`reader.py:591-606`) and §18.1 (`:3530`) accept `isin:`, `ofx-secid:` or `security: TRUE`. B6 (`brief.md:137-138`) and B1's branch-4 case test only `security: TRUE`. If the flag uses its own detection instead of reusing `_securities`, it could miss `isin:`-only or `ofx-secid:`-only commodities while B6 stays green. Either add a parametrised case for each marker, or make reuse of `_securities` a cited requirement. The brief currently gives it only as a "peer callsite to mirror".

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
- By / date: Eduard Ralph / 2026-12-14

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_240 follow-up: `ExistingRequest` should refuse a settlement window whose account is not in `settlement_accounts` (otherwise the 3-moving-postings trade flag is silently skipped for that window).
- issue_240 follow-up: when #238 (bookmarks) is briefed it must declare `Conflicts with: 240` or `Depends on: 240` — both bump the `existing` contract version.
