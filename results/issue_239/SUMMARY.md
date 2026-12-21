# Result — issue 239 / reader-existing-core

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: Criteria A1–A10 below (with A3b, A9b and A9c) all hold. They are
  proven through the reader's public API by tests that build synthetic ledgers in `tmp_path`.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (86 of 86 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/identity.py src/autobook/book/reader.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review the version 1 `existing` contract, which exposes ledger IDs, exact-match candidates, and transfer-screen occurrences from one clean ledger load.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for the new test, living architecture, and threat-model paths before sign-off. The brief records merged and closed/rejected work for the three source paths, and the supplied target has one synthetic commit (`brief.md:96`). |
| C2 Reproduction (red pre-fix) | PASS | With the test file retained and the production patch stashed, all 86 cases collected and failed in their bodies on missing contract or reader APIs (`tests/ledger/test_existing.py:89`, `tests/ledger/test_existing.py:105`, `gate-logs/C4-verify.log:4528`). |
| C3 Change | PASS | The patch delivers the agreed reader-only slice and documents the authorized refusal for an unbooked plugin cost, with matcher and settlement behavior left to their assigned cycles (`src/autobook/book/reader.py:220`, `docs/design/architecture/05-building-block-view.md:160`, `docs/design/architecture/05-building-block-view.md:187`). |
| C4 Verification (red→green) | PASS | The independent stash rerun went from 86 failed to 86 passed. Frozen evidence records all eight nox sessions succeeding and the test image collecting 2,490 tests (`gate-logs/C4-verify.log:4529`, `gate-logs/C4-ci.log:133`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep a clean plugin load available to matching and screening when its exact net fits the bound. Adding same-magnitude postings in input order raises `Inexact` before their opposites cancel, even when the final net is one cent (`src/autobook/book/reader.py:849`, `src/autobook/book/reader.py:873`, `src/autobook/book/reader.py:908`). |
| T1 Structure | PASS | The import-boundary test passed independently, and matching consumes the retained load through a Beancount-independent contract, preserving the ledger boundary (`tests/test_import_boundary.py:46`, `src/autobook/contracts.py:43`, `src/autobook/book/reader.py:301`). |
| T2 Shape | PASS | The wire schema and threat model describe the new in-process flow of ledger text. The local touch check and docs checks passed, and the frozen threat-model gate confirms the security-relevant paths (`docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The one-load scenario and extreme-exponent resource cases passed against Beancount 3.2.3. The test exercises both exact success and a bounded exception for a net that genuinely exceeds the precision limit (`tests/ledger/test_existing.py:747`, `tests/ledger/test_existing.py:770`, `tests/ledger/test_existing.py:904`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The gate deferred as designed and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a regression that permutes cancelling postings and asserts the same exact one-cent candidate and screen occurrence. The current cancellation cases pass while a valid ordering of the same postings can abort both requests (`tests/ledger/test_existing.py:673`, `tests/ledger/test_existing.py:737`, `src/autobook/book/reader.py:855`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether version 1 gives issue #36 enough matching evidence when a plugin can cause a whole-request refusal for an unbooked cost or a movement beyond the precision bound (`docs/design/architecture/05-building-block-view.md:160`, `docs/design/architecture/05-building-block-view.md:170`). |

For C5 and T5, the public API probe used the synthetic plugin helper in `tests/ledger/test_existing.py:363`. The plugin posted `A, B, -A, -B, -0.01` EUR to Girokonto, with the opposite of each posting next in Lebensmittel. `A` was the 100-digit integer consisting of nines and `B` was `9E+99`. The load returned no errors and Girokonto’s exact net was `-0.01 EUR`. A `-1` cent search and a debit screen each raised `decimal.Inexact`. In the order `A, -A, B, -B, -0.01`, the same search and screen returned one result each.

The independent Python 3.13 run passed 240 reader, identity, export, contract, and import-boundary tests. Docs lint, docs links, the ADR index, spelling, and the licence checker’s unit tests also passed. The full nox wrapper and test-image collection were adjudicated from the frozen logs. This sandbox denied Docker access, and the frozen image log shows collection only.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: reader-existing-core (iteration 5)

**Method.** I ran the target tree against the instance's nox venv interpreter (Beancount 3.2.3, `PYTHONPATH=$PDCA_TARGET/src`). `tests/ledger/test_existing.py` gave 86 passed, the same as `gate-logs/C4-verify.log`. The C4 red leg (86 of 86 failed) fails on `AttributeError` because the API is missing, as the brief's Falsifiability section intends. So the red leg alone shows only that the API exists. To test whether the suite pins behaviour, I ran mutants against a scratch copy, and I wrote plugin probes in the scratch cwd.

## Findings

- NEEDS-HUMAN [impl] — The architecture doc and the docstring promise more than the code does. See `docs/design/architecture/05-building-block-view.md:171` ("A zero, and numbers that cancel out, add nothing, at any exponent") and `src/autobook/book/reader.py:842-845` / `:767`. `_exact_sum` pairs numbers only when they have the same `adjusted()` exponent (`reader.py:853-855`). Numbers that cancel across exponents are still added at full scale.
  - **Failing case (reproduced):** a plugin adds a balanced transaction in the March window. Its `Aktiva:Girokonto` postings are `-3.00`, `1E-200`, `-5E-201` and `-5E-201`, which net to exactly `-3.00`. The ledger also holds a hand-written `-10.00` entry. `reading.existing(ExistingRequest((search(-1000),), ()))` raises `decimal.Inexact` at `reader.py:860`. The entry that breaks it is not a candidate, but its net in the searched account has to be computed to rule it out.
  - Under the round-4 ruling an error here is allowed ("a clean error or exact result, never MemoryError"), so the behaviour is acceptable. The sentence is not: #36 and child-2 will build on it.
  - **Fix:** limit the wording to "numbers of the same magnitude that cancel". Alternatively, list a cancellation across magnitudes among the cases that fail the request.

- Advisory, not worth a round on its own: the summation order the docstring specifies ("from the largest magnitude down", `reader.py:845`, `:857`) is not pinned by any test. Changing `sorted(by_magnitude, reverse=True)` to `sorted(by_magnitude)` leaves all 86 tests green; I re-ran this with no bytecode cache.
  - **Concrete case (reproduced):** a plugin entry with Girokonto postings `1E+120`, `-` followed by 120 nines, and `-1.01`, plus `Ausgaben:Lebensmittel 0.01`. Production finds it as a candidate for `search(-1)`. The ascending mutant raises `Inexact`.
  - If the doc fix above goes back to Do anyway, add this entry to `test_a_sum_far_beyond_any_context_is_exact` (`tests/ledger/test_existing.py:673`).

## Refutations I tried that did not hold

- **Round-4 ruling item 1 (plugin currency or account as loaded).** Covered by `test_a_plugin_currency_outside_the_window_hides_no_match` and `test_a_candidate_carries_plugin_currencies_as_loaded`. The request stays strict (`contracts.py` `_currency` is still used by `ExistingSearch`/`ScreenWindow`). I could not refute this.
- **Item 2 (bounded context).** `_SUM_CONTEXT` has `prec=100` and traps Inexact and Rounded (`reader.py:769-778`). Dropping the Inexact/Rounded traps is caught by the suite. `0E-10000000000` and `0E-999999999999999999` next to cash return exactly, with no MemoryError. I could not refute this, apart from the doc overclaim above.
- **Item 3 (CostSpec).** It is refused deliberately with a `TypeError` that has the reader's own message (`reader.py` `_existing_posting`), and the refusal is documented in ch.5 §5.1. An entry the contract would not carry refuses nothing; both directions are tested. I could not refute this.
- **Mutants the suite catches:** a strict lower date bound on the search, a strict upper date bound on the screen, removing the pad filter, removing the zero-partial skip in `_exact_sum`, and removing `moved == 0` from the screen (`reader.py:909`). An early run said the last one survived. That result came from a stale bytecode cache; with the cache cleared, `test_only_a_non_zero_posting_moves_an_account` kills it.
- **A plugin `Cost` with `date=None` on an ID-carrying entry.** The load is clean, but `existing()` raises `ContractError` from `ExistingCost` (`contracts.py` `_plain_date`). I am not raising this: Beancount types `Cost.date` as a required `datetime.date` ("There should always be a valid date", `beancount/core/position.py:38-39`). That differs from the flag and narration case the round-3 ruling covered, where Beancount's types allow `None`.
- **`identity.encode` writes null for a missing flag or narration without bumping `ENCODING`** (`src/autobook/book/identity.py:81`, `:83`). Every entry that has both fields encodes byte-for-byte as before, and such entries were refused until now. So no hash that was ever recorded can change. I could not refute this.
- **Parse cross-checks.** Non-empty `errors` is now refused. A claim key that is an ID must be listed in `ids` with the same entry. Undecodable decimal text raises `ContractError`. All three hold as written.
- **T2.** The threat-model sentence now names `existing` and says it carries payee and narration in process (`.oss-scanner/threat_model.md:462-465`). It is accurate.

Overall I could not refute the fix's behaviour against the brief or the round-4 rulings. The one defect is that the living doc overstates the cancellation guarantee.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: reader-existing-core

**Attacker-reachable inputs this diff touches: none.** The patch adds a read-only `existing` contract, built from the reader's one clean load (`src/autobook/book/reader.py:220-265`), and its JSON parse and serialise code (`src/autobook/contracts.py`). The threat model trusts the input: ledger files once the load guards pass, and plugins named by the main file (*Where untrusted input enters*, item 4; "Trusted" list, lines 570-578). No command calls the new code yet. A grep of `src/` finds no caller of `Reading.existing`, `parse_existing` or `serialise_existing` outside `contracts.py`. `export` does not print the contract either (`05-building-block-view.md`, the export hunk). So no OFX text, review file, paperless data or model output reaches it.

## What I checked (no finding)

- **Counterparty text arriving through the ledger.** In future, entries Autobook creates will carry narration that came from OFX memos, and `existing` passes payee and narration to the pipeline (`contracts.py:353-380`). Three things could go wrong, and none does:
  - **Forging an identity.** The content hash delimits every field. The patch adds null for a missing flag or narration (`identity.py:78-83`), and JSON `null` and `""` encode differently, so no text can make one entry look like another. Entries that already have both fields hash exactly as before, so leaving `ENCODING` unchanged is safe.
  - **Spoofing an Autobook ID.** An ID counts as Autobook's only when it is a `str` that `fullmatch`es `PROPOSAL_ID` (`reader.py:822-824`, `contracts.py:111`). Directives other than transactions are skipped (`reader.py:788-799`).
  - **Leaking to a log.** `ExistingEntry` keeps payee and narration in `repr`, but `CorpusRow` already does the same with `raw_memo` (`contracts.py:166-175`). Neither `reader.py` nor `contracts.py` logs anything. The values stay in process, which matches the threat model's updated reader paragraph (`.oss-scanner/threat_model.md:462-465`). Nothing reaches the model adapter, which is still a stub.
- **Money.** No float appears anywhere:
  - Search amounts are `int` only, non-zero and within ±2^63 (`contracts.py:670-675`).
  - The target amount is built from digits and exponent (`decimal_cents`).
  - Net movements are summed under a fixed, trapping 100-digit context (`reader.py:768-778`, `_exact_sum` at `:838-858`): a sum that would need more digits raises an error and is never rounded.
  - Comparing against the target is exact.
- **Double-booking and the match predicate** (*Ledger leads*, *Double-booking*):
  - Candidates are matched on account **and** currency, with inclusive dates (`reader.py:861-870`).
  - They are claim-blind and never chosen between, as the brief specifies.
  - The pipeline applies claims, and that part is out of scope here.
  - Pad entries are excluded only by an exact `(filename, lineno)` match with a `pad` directive in the same load (`reader.py:796-799`).
  - The contract is refused on any load error (`reader.py:231-232`), and parse refuses a non-empty `errors` (round-1 finding, now fixed).
- **Resource exhaustion and crashes.** The only sizes involved come from the trusted ledger or the pipeline's own request. A huge-exponent zero no longer reaches the sum (`reader.py:847-851`). On the wire path, decimal text Decimal cannot represent raises `ContractError`, under a fixed context (`contracts.py:678-690`).
- **Ledger writes and the boundary.** Nothing is written and no process is started. `beancount` is imported only under `src/autobook/book/`. The C4-ci gate (which includes `test_import_boundary`) is green.
- **Test fixtures.** `tests/ledger/test_existing.py` builds synthetic ledgers in `tmp_path`. I saw no real memo, IBAN or transaction.
- **Patch's own test and the attacker path.** This patch has no attacker-reachable path, so there is no hostile case for the test to cover. The hostile cases belong to the consumer of this contract (#36, the matcher), which adds counterparty-derived requests.

## Findings

None. This diff touches no input that the threat model counts as untrusted, and I found nothing in it that breaks a *What must hold* property.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior art for the new test, living architecture, and threat-model paths before sign-off. The brief records merged and closed/rejected work for the three source paths, and the supplied target has one synthetic commit (`brief.md:96`).
- [x] C5 Causal adequacy — Keep a clean plugin load available to matching and screening when its exact net fits the bound. Adding same-magnitude postings in input order raises `Inexact` before their opposites cancel, even when the final net is one cent (`src/autobook/book/reader.py:849`, `src/autobook/book/reader.py:873`, `src/autobook/book/reader.py:908`).
- [x] T5 Judgment — Add a regression that permutes cancelling postings and asserts the same exact one-cent candidate and screen occurrence. The current cancellation cases pass while a valid ordering of the same postings can abort both requests (`tests/ledger/test_existing.py:673`, `tests/ledger/test_existing.py:737`, `src/autobook/book/reader.py:855`).
- [x] Validation — fitness-to-purpose — Decide whether version 1 gives issue #36 enough matching evidence when a plugin can cause a whole-request refusal for an unbooked cost or a movement beyond the precision bound (`docs/design/architecture/05-building-block-view.md:160`, `docs/design/architecture/05-building-block-view.md:170`).
- [x] The architecture doc and the docstring promise more than the code does. See `docs/design/architecture/05-building-block-view.md:171` ("A zero, and numbers that cancel out, add nothing, at any exponent") and `src/autobook/book/reader.py:842-845` / `:767`. `_exact_sum` pairs numbers only when they have the same `adjusted()` exponent (`reader.py:853-855`). Numbers that cancel across exponents are still added at full scale.
- [x] **Do cannot start, and the dependency that blocks it is not declared.** The brief says "On current main, C4-verify cannot run any test … Pytest exits 4 with 0 tests run … This harness fix must land before Do." The target confirms the premise: `pyproject.toml:158-161` has `--strict-markers` and declares only `live_paperless`, with no `applier`. But the same brief says "this child has no open prerequisite and runs in wave 0." It has no `Depends on` / `Stacks on` id for the harness fix, no issue number, and no owner beyond "human-owned". `engine/scripts/run-verify.sh` is not in the target, so this fix lands in another repo. As written, the bundle is either blocked with nothing tracking the blocker or "wave 0" is false. Name the harness issue/bundle as an explicit prerequisite, or say what Do should do if the gate is still broken.
- [x] **The tracker record is missing, so the problem statement and the "Settled at Plan (human, 2026-12-15)" block cannot be checked against the thread.** There is no `notes.json` or `sources/` in the inputs. The brief rests on facts only the thread or the parent bundle can confirm: "#26 is closed", three rejected attempts in `results/issue_35/iteration-v1..v3`, "the `*`/`!` eligibility allowlist they used is rejected", and the human-settled eligibility and number rules. I could not confirm or refute any of these. Either the driver failed to stage the inputs, or the brief relies on context the bundle does not carry. A human should confirm the Settled block before Do treats it as binding.
- [x] **The type of "net movement per account and currency" in a candidate is not defined, and it conflicts with Settled 2.** Settled 2 says "A cash amount is integer cents … Units, cost and price are exact decimal text." The contract says each candidate carries "its net movement per account and currency", meaning every account the entry touches, not just the searched one. That includes non-cash legs: a security leg of 1.5 shares, or a sub-cent FX leg. If the field is cents, those entries cannot be represented, and the reader would either drop a valid candidate (which breaks the invariant "every transaction a person wrote … is visible") or fail. If it is decimal text, the parse check "net movement in the searched account equals the search amount" compares text with an int. No criterion covers a candidate with a non-cash or sub-cent second leg. Pin the type and add a criterion for it.
- [x] **The success criterion leaves parts of the invariant and Settled 1 untested.**
- [x] **"Eligible entry" is used for `ids`/`screen` but defined only for transactions.** Settled 1 defines eligibility over transactions (pad position match versus flag). Yet `ids` lists "every eligible entry whose `autobook-id` metadata is a string matching …", and `screen` says "every eligible entry carrying a valid `autobook-id`". Nothing says whether an `autobook-id` on a non-transaction directive (`open`, `balance`, `custom`, `note`) is listed, ignored, or counted in the "ledger-wide count". This changes A5/A9 counts and the parse rule "every screen occurrence's ID appears in `ids`, with the same count". The bookmark slice (#238, `custom "autobook-reconciled"`, `tests/ledger/test_custom_bookmark.py:1-15`) makes `custom` directives in the owned file a realistic case. State "transactions only" (or the opposite) explicitly.
- [x] **Net-movement arithmetic is not required to be exact.** The reader's own rule is "copy_negate and comparison are exact; arithmetic would round to the context" (`reader.py:667`), and loads run under a 28-digit context (`reader.py:253-262`). The brief requires summing postings per account and currency ("net movement", A3's −100 + 20), but it does not require exact summation. Settled 2 ("never rounded") covers units, cost and price text, not the sum. A sum near the A7 bound with many decimal places could round silently. Add "summed exactly (integer cents or exact Decimal context)" to the scope.
- [x] **The threat-model citation is off and the scope covers two docs.** The brief cites `.oss-scanner/threat_model.md:451-452`, but the reader paragraph is `:451-457`, and it currently says the reader "emits the chart of accounts and the corpus". The brief also names `docs/design/architecture/14-threat-model.md` as a second file to change. Neither change is behavioural, but two doc files plus docstrings in two modules is review surface outside the "one logical fix". Confirm both doc edits are wanted in this child rather than in #36 (the first consumer).
- [x] size backstop — this slice is behaving oversized: patch is 103 KB (threshold 100 KB); 4 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C1 Spec — Confirm prior art by path for the two changed documentation files and the new test before sign-off. The brief records searches for the three source modules and three rejected attempts, and the supplied base commit has no history to corroborate coverage of the remaining paths (`brief.md:96`).
- [x] C1 Spec — Confirm prior-art coverage for the changed architecture, threat model and test paths before freezing the wire format. The brief records merged and closed/rejected work for the three source paths and summarizes the rejected parent attempts. The single-commit target cannot settle the remaining path checks (`brief.md:96`, `docs/design/architecture/05-building-block-view.md:120`, `.oss-scanner/threat_model.md:464`, `tests/ledger/test_existing.py:147`).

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
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_239): fix the doc/docstring overclaim in ch.5 §5.1 and `_exact_sum` — cancellation is only guaranteed for same-magnitude numbers; pin the largest-first summation order with a test.
- Follow-up (issue_239): `_exact_sum` order sensitivity — same-magnitude postings added in input order can raise `Inexact` before opposites cancel (C5/T5); make it order-independent and add a permutation regression.
- Follow-up (issue_239): decide for #36 whether whole-request refusal (unbooked plugin cost / net beyond precision bound) is acceptable matching evidence for `existing` v1.
- Follow-up (issue_239): size backstop tripped (103 KB, 5 attempts) — review slicing of the issue-35 split for future children.
