# Result — issue 42 / rules-file-and-precedence

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: A user-owned TOML rules file with a strict loader, and a deterministic rule engine that classifies one row through the full precedence order (creditor-ID → document-keyed (an empty seat) → ambiguity flag (forces `?`) → memo pattern → kNN → LLM (an empty seat)). Its result says the proposed account or split postings, the `method`, the `rule_id`, and whether the row **may be pre-marked**. Split templates sum exactly or fail the row. A conflict report shows, over historical rows, where two rules or two tiers disagree. `kind: trade` rules parse and resolve to their settlement source's active clearing account.
- Success criterion: On synthetic rules files, corpora and coa contracts, `tests/test_rules.py` shows all of the following:
  - (1) **A flagged merchant is never pre-marked.** With `ambiguity_flags = ["PAYPAL"]`, a row whose token is `PAYPAL .VENDORX` is not pre-markable. This holds when a memo-pattern rule matches it, when only an accepting kNN result would decide it, and when both do; the proposed account may still be shown. A tier-1 creditor-ID rule matching the same row **does** decide it and may pre-mark it (a tier above the flag).
  - (2) **Precedence.** Where a tier-1 and a tier-4 rule both match one row with different targets, tier 1 decides (`method = rule`, its `rule_id`). Where only a tier-4 rule and an accepting kNN result exist, the rule decides. Where no rule matches, an accepting kNN result decides with `method = knn` and no `rule_id`. A rejecting kNN result with no rule yields a queued row with no `method`. **Within one tier, only the matching rules of the highest `priority` present count**: if they disagree on the target, the row is queued and the result names their rule ids, never a memo; lower-priority matches are ignored. A case with two tier-4 rules at the default priority and different targets queues, exactly as `mining.apply_candidates` does (`mining.py:409-413`); a case where the same two rules differ in priority is decided by the higher one.
  - (3) **Splits.** A split template whose fixed postings plus remainder sum to the line's amount yields every posting in integer cents, the source posting first with the ledger sign. A template with only fixed postings that do not sum to the line's amount **fails the row** (queued, reason names the rule id). So does one whose fixed postings exceed the amount (negative remainder). A split template on a kNN or LLM result is impossible by construction.
  - (4) **Cross-tier conflict report.** Over a synthetic corpus, a row matched by a creditor-ID rule targeting A and by a memo-pattern rule targeting B is reported as a conflict between the two rule ids, with counts. The report contains no memo, token, creditor ID or amount.
  - (5) **`auto: false`** proposes but never pre-marks. So does a rule whose id is in the engine's optional **not-`auto` input**, a set of rule ids the caller wants treated as `auto: false` whatever the file says. That input is what #179's staleness feeds, and an empty set changes nothing. A rule whose target is not open on the row's date, or whose currency the account's `open` does not allow, queues the row. So does a rule (or kNN result) whose destination is the row's own source account (0005 §12).
  - (6) **Strict loading.** (`rule_pattern` below means #186's module on the folded base.) Each of these refuses the whole file with an error naming the rule's position and id (`rule[3] (id "rewe")`) and the field, never the pattern text or a creditor ID: an unknown key; a duplicate `id`; `cents` written as a float (`1250.0`) or a string; both `target` and `splits`, or neither (outside `kind = "trade"`); two `remainder` postings; an unknown `created-by`; a `kind = "trade"` rule without `source`, with a `target`, or with a creditor-ID match; a `match` pattern that #186's module refuses (the module's reason is included); a TOML syntax error (the message gives the line tomllib reports).
  - (7) **Trade rules.** A `kind = "trade"` rule matching a line of its source resolves to the active clearing account given for that source, with `method = rule`. With no active clearing account for the source, the line is still recognised as a trade line and queued, never classified by another tier. A trade line that a creditor-ID rule or another memo-pattern rule also matches, with a target other than the clearing account, is queued. **A trade line whose token carries an ambiguity flag is queued** (a flag cannot decide an account; it forces `?`, which for a trade line means queued). A matching kNN result never changes a trade line's result. All of this follows 0005 §6 *trade recognition* (`0005-beancount-ledger.md:836-842`). Ch.6 §6.3 `06-runtime-view.md:232-233` says the trade screens decide instead. Its `:256-257` says 0005 governs where they differ, so 0005's wording is used.
  - (8) **Mined-rule fields load.** A rule written in the test as literal TOML text, with `created-by = "mined"`, `mined_cutoff` (a TOML local date) and `held_out = { coverage = …, correct = … }`, loads with those values. A `held_out` count written as a float, or a `mined_cutoff` written as a string, is refused under (6). **No TOML writer is built here.** `tomllib` only reads, and rendering the text #179 appends is #179's job.
  - (9) **The file is private.** A rules file of mode `0644`, one that is not a regular file (a directory, a FIFO), or one owned by another user (an injected owner lookup) is refused before it is parsed. The message names the path's role ("the rules file") and the reason, never any of its content. A `0600` regular file of the user loads.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The rules-file format and its strict loader; the rule engine for tiers 1, 3 and 4 inside the full precedence cascade that also takes a kNN result; split templates; the `kind: trade` variant's schema and resolution; and the cross-tier conflict report as a library function. / out of scope: wiring the cascade into `autobook propose` (disposition, batch gate and staging writes arrive with their own steps; `disposition.py` and `batch_gate.py` stay stubs); document-keyed rules (tier 2, D4 deferred per #182). The seat exists, but a document-keyed `match` key is refused as unknown. Also out of scope: the LLM tail (tier 6, step 8); the trade screens and claims of 0005 §18.1 beyond recognition and resolution (S1, order 7, #127); `autobook rules cluster|test|accept` commands; the candidate file and `trial mine` (#179); rule packs; any change to the kNN index or its thresholds.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (168 of 221 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/classifier.py src/autobook/pipeline/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #42’s private TOML rules file and classifier cascade, including exact splits, trade recognition, and historical conflict reporting on the folded #186 base.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The rules, priority and abstention policies have observable acceptance cases, and the two unbuilt tiers are expressly excluded. The trade-priority interpretation is called out in C5 (brief.md:18–36, docs/design/proposals/draft/0005-beancount-ledger.md:823–845). |
| C2 Reproduction (red pre-fix) | PASS | With the changed tests retained and production restored from the folded base, 168 of 221 tests failed and 53 passed, so the baseline does not provide the new rules behavior. No setup or collection failure was counted as red (tests/test_rules.py:48, gate-logs/C4-verify.log:6907–6909). |
| C3 Change | PASS | The new interface stays at the classifier boundary. It can propose or queue without touching proposal wiring, ledger writes, kNN thresholds, or the deferred tiers (src/autobook/pipeline/classifier.py:15–16, src/autobook/pipeline/rules.py:609–657). |
| C4 Verification (red→green) | PASS | The independent run matched the frozen result, 168 failed before and all 221 passed after. The full host gate passed 2,134 tests and the image collected 2,154. The reviewer sandbox could not repeat the socket-dependent or container checks (gate-logs/C4-verify.log:10–16 and :6907–6909, gate-logs/C4-ci.log:94–107, gate-logs/C4-testenv-collect.log:40–42). |
| C5 Causal adequacy | NEEDS-HUMAN | Decide whether criterion (7) requires a conflicting trade-row match to queue even when a higher-priority ordinary rule in that tier agrees with clearing. A synthetic trade row was pre-markable with both rules but queued with the conflicting rule alone. Criterion (7) says “also matches,” while criterion (2) and the governing design support counting only rules that could decide (brief.md:20 and :25, docs/design/proposals/draft/0005-beancount-ledger.md:837–845, src/autobook/pipeline/rules.py:633–642 and :791–810). |
| T1 Structure | PASS | The miner and engine share the same trusted creditor-ID extraction, and the rules engine consumes the existing kNN result without taking ownership of model queries or statement admission (src/autobook/pipeline/mining.py:193–200 and :232–243, src/autobook/pipeline/rules.py:545–564 and :618–623). |
| T2 Shape | PASS | The threat model covers the changed classifier paths, and synthetic cases exercise refusal before parse and exact integer-cent balancing without changing the ledger boundary (gate-logs/T2-threat-model.log:10, .oss-scanner/threat_model.md:379–393, tests/test_rules.py:438–480 and :1242–1274). |
| T3 Runtime | PASS | The targeted rerun exercised real private-file opens, FIFO refusal, and a leave-one-out kNN query. The slice needs no new service, tool, or runtime dependency, and makes no ledger writes (tests/test_rules.py:619–656 and :1242–1274, src/autobook/pipeline/rules.py:276–299, brief.md:36). |
| T4 Contribution | N/A | The publish artifacts are absent by design at Check. The contribution gate explicitly defers the substantive audit to its required publish rerun (gate-logs/T4-contribution.log:10). |
| T5 Judgment | PASS | Both carry-forward defects are covered. Real leave-one-out kNN disagreements count in the report, and replacing split-aware comparison with the prior target-only mutant failed the new split-vs-split regression (tests/test_rules.py:296–317 and :619–656). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether this library-only milestone, with the trade review policy resolved and #186 included in the publish base or bundle, is sufficient for downstream callers that will rely on pre-markability. The synthetic gate does not validate the later review-file or staging integration (brief.md:30–36, src/autobook/pipeline/rules.py:583–604). |

Review evidence

- The target was readable and matched the applied patch on the folded base. I ran the same three bundle test files against a scratch snapshot of its pre-fix commit with the patched tests retained, then against the applied target, without changing either target state. The rules path uses neither an optional-capability probe nor a fallback around a missing required capability. The new `hasattr` is a test of the public API, not a production guard (tests/test_knn.py:649–654).
- The full local suite reached 2,031 passes. Its Paperless socket cases hit sandbox permission errors, Docker access was denied, and Fava and GnuCash imports were unavailable locally. These are host limits. For those checks the recorded CI and container results are the evidence. Local docs/link/ADR checks, spelling, Ruff lint, and 52 licence-check unit tests also passed. Local Ruff 0.15.0 reported only an unchanged file for formatting, while the actual pinned Ruff 0.14.2 gate checked all 72 files cleanly (gate-logs/C4-ci.log:12–29, :94–125, gate-logs/C4-testenv-collect.log:40–42).
- Prior art was checked on the affected production paths. Classifier history is the skeleton and kNN change, with the folded base still holding the stub. The mining PR touched `mining.py` but neither `classifier.py` nor `rules.py`. The branch lookup found no `rules.py` and no #186 `rule_pattern.py` on main, as expected for this fold. The closed-PR search returned mining and documentation, with no closed-unmerged PR returned. [Classifier skeleton](https://github.com/Ralphovi/autobook/commit/23ce73fbd9550c23d0dcfa3cf5873cf46f5ef11a), [kNN change](https://github.com/Ralphovi/autobook/commit/4a94298be5709abd7acc30047f1baa25fc70675f), [mining PR files](https://github.com/Ralphovi/autobook/pull/187/files).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 42 / rules-file-and-precedence

**Bottom line:** I could not refute the fix. I tried to break the evidence, the engine and the verdict. There is no NEEDS-HUMAN finding of either tag. Two small test gaps and one zero-amount edge case are below as plain notes, not rebuild items.

## The evidence: does red→green prove anything?

- `gate-logs/C4-verify.log`: in the red leg, all 165 `tests/test_rules.py` failures are `ModuleNotFoundError`. That is because `src/autobook/pipeline/rules.py` does not exist once the production hunks are reverted. The other 3 are the edited stub-pinning tests in `test_knn.py` and `test_skeleton.py`. So the red only shows that the module is missing. It says nothing about behaviour, which is how the brief's *Falsifiability* section designed it. To check that the tests actually pin behaviour, I mutated a scratch copy of `rules.py` (the target was not touched) and ran the suite against each mutant. I used a stand-in for scikit-learn, which my sandbox lacks. With it, 164 of 165 tests pass on the unmutated code. The 165th, `test_the_report_counts_knn_from_a_real_leave_one_out_query`, needs real scikit-learn; it is green in `gate-logs/C4-ci.log`. **28 of 30 mutants were killed**, including:
  - ignoring `priority` (`rules.py:681`);
  - letting the flag hold back tier 1 (`:647`);
  - letting a flagged kNN result be pre-marked (`:655`);
  - dropping the `not_auto` set (`:689`);
  - an exclusive close date (`:714`);
  - removing the currency check (`:717-718`), the source-account check (`:705-706`) or the clearing-account check (`:707-708`);
  - the negative-remainder check (`:763`);
  - a fixed sign for "in" lines (`:766`);
  - ignoring the flag on a trade line (`:797-798`);
  - dropping creditor-ID rules from the trade conflict check (`:642`);
  - letting split rules pass the trade conflict check (`:799`);
  - the mode mask (`:287`) and the owner check (`:285`);
  - `isinstance` for `mined_cutoff` (`:387`);
  - unsorted tier pairs and an always-true kNN comparison in the report (`:887`, `:877`).

  Both findings from the last round are now covered: split-vs-split disagreement (`tests/test_rules.py:305`) and kNN conflicts in the report (`tests/test_rules.py:578`, `:619`). The tests exercise the production module (`rules_module()` imported inside the test body), not a copy.

## Notes (not NEEDS-HUMAN)

- **Untested guard: a fixed split posting of zero cents.** `src/autobook/pipeline/rules.py:474` refuses `cents < 1`. The mutant `cents < 0`, which accepts `cents = 0`, **survives all 164 runnable tests**. The current code is correct, so this is a gap in the tests, not a wrong result. A one-line case in the criterion (6) strict-loading tests would pin it.
- **Untested: which trade rule is named when two match.** `src/autobook/pipeline/rules.py:808`: the mutant `trade[-1].id` survives. When two trade rules of one source match a line, nothing pins which one goes in `rule_id`. The docstring at `:589-590` promises the first in file order. This is cosmetic and affects no money.
- **A zero-amount remainder posting.** `src/autobook/pipeline/rules.py:761-777`: a template of a fixed 1250 plus a remainder, on a line of exactly 1250, gives the postings `[source −1250, A +1250, B 0]` with `pre_markable=True` (I checked this directly). The sum is exact and every amount is explicit, so no rubric money rule is broken, and criterion (3) only fails a *negative* remainder. Two effects follow, though:
  - a `0.00` posting gets booked;
  - if account B has since been closed, the row is queued `account-not-open` for an account that would receive nothing.

  Both are safe outcomes: a queue, or an exact zero. I am noting this, not refuting with it.

## Attacks that failed

- **Trade line vs. a lower-priority rule.** `src/autobook/pipeline/rules.py:634-643`: rule `hi` (priority 5) targets the clearing account and rule `lo` (priority 0) targets `Expenses:A`. The line is booked to clearing and `lo` is ignored. Criterion (7) does not mention priority. But 0005 §6 (`docs/design/proposals/draft/0005-beancount-ledger.md:838-840`) queues only for a rule "that would decide it otherwise", and a shadowed rule would not. So the behaviour is consistent with the design and is not a refutation.
- **Flag edge cases.** Tier 1 decides a flagged row (`rules.py:646-647`). A flagged row decided by a memo rule or by kNN is never pre-marked (`:650`, `:655`); I confirmed the kNN case directly. A flagged trade line is queued (`:797-798`). I found no route to a pre-marked flagged row below tier 1.
- **Leaking personal data.**
  - A pattern refusal names only the rule's position, id and field (I got `rule[1] (id "r"): match.pattern: does not start with ^`).
  - A TOML error gives only the line number.
  - The `repr` of `Classification` holds no account or amount.
  - A creditor ID cannot match `_SHOWN_KEY` (`:158`), so it is never quoted as an unknown key. A user-typed lower-case key name is echoed, which is the same style as `config.py`.
- **Not-a-regular-file inputs.** A FIFO with no writer, a directory or a character device is refused through `fstat` on the open descriptor (`rules.py:280-284`). The check and the read use the same descriptor, so the file cannot be swapped between them.

## The verdict

`check-gates.json` claims C4-verify proves "red without the fix, green with it". That is literally true, but the red is an import failure only. The mutation run above is what backs the claim that the tests pin behaviour, and it does back it. I found no `check-gates.json` claim that is unwarranted.

Attempted to refute: the red→green evidence, the flag and pre-mark gating, precedence and priority, split sums and signs, trade resolution and conflicts, the account checks, strict loading, the privacy refusal and the conflict report. I could not.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review — issue 42, rules file and precedence

Attacker-reachable inputs this diff touches: **counterparty memo text**, which reaches the new engine as the normalised token and as the creditor ID that `row_from_memo` extracts (threat model, *Where untrusted input enters*, item 1), and the **kNN result** passed into the cascade. The rules file itself is trusted (the user's own file in `$XDG_CONFIG_HOME`); only its privacy check and its error texts were reviewed.

Rated on the scale in `.oss-scanner/threat_model.md`. One finding.

## Finding

- NEEDS-HUMAN [human] — **Medium** — `src/autobook/pipeline/rules.py:563` and `:646-647`, through `src/autobook/pipeline/mining.py:164-190`. **Counterparty text can forge the creditor ID, and a forged ID decides the row at tier 1: pre-markable, above the ambiguity flag.**
  - **Input and who controls it:** the raw memo, written by anyone who pays or bills the user.
  - **What goes wrong:** the extractor trusts a single `CRED+` that stands before any `SVWZ+`/`ABWA+`/`ABWE+` tag. That holds only if the bank writes every field before the purpose text. It fails in two cases:
    - the memo has no purpose tag at all (an export whose memo is just the purpose text);
    - the `CRED+` text sits inside an `EREF+` or `MREF+` value, which the payer or creditor chooses. `tests/test_mining.py:640` accepts a `CRED+` glued to an `EREF+` value on purpose, so position cannot tell the two apart.
  - **Why this patch makes it worse:** until now the extractor fed only the backtest's counts. Here it becomes the key of the one tier allowed to pre-mark a flagged merchant. A creditor-ID rule with no `sign` (the documented default, as in the `versicherung-bundle` example at `rules.py:30-36`) also fires on an incoming payment (`rules.py:668`).
  - **Reproducer (synthetic), run against the target source:** a rules file with `ambiguity_flags = ["PAYPAL"]` and one rule `match = { creditor_id = "DE98ZZZ09999999999" }`, `target = "Ausgaben:Strom"`; each memo below goes through `row_from_memo` with `sign="in"`, `amount_cents=1`.

    | Memo | Creditor ID | Flagged | Result |
    |---|---|---|---|
    | `EREF+CRED+DE98ZZZ09999999999 SVWZ+ DANKE` | trusted | no | `method=rule`, `pre_markable=True` |
    | `EREF+X MREF+CRED+DE98ZZZ09999999999 SVWZ+ DANKE` | trusted | no | `method=rule`, `pre_markable=True` |
    | `RECHNUNG 123 CRED+DE98ZZZ09999999999` | trusted | no | `method=rule`, `pre_markable=True` |
    | `PAYPAL VENDORX CRED+DE98ZZZ09999999999` | trusted | yes | `method=rule`, `pre_markable=True` |
    | `paypal vendorx cred+de98zzz0⏎9999999999` (lower case, wrapped) | trusted | yes | `method=rule`, `pre_markable=True` |
    | `ABSCHLAG SVWZ+ RECHNUNG CRED+DE98ZZZ09999999999` (the tested case) | none | no | queued `no-match` |

  - **Limits of the forgery:** a memo that already carries the bank's own `CRED+` cannot be redirected; a second `CRED+` only removes the ID. So it works on lines with no bank-written creditor ID: incoming transfers, and any source whose memos are not SEPA-tagged.
  - **Why Medium, not High:** the nearest class on the scale is "an ambiguity-flagged merchant is pre-marked `a` by a decision below the flag". Nothing is written without the saved review file, and no command calls the engine yet (`.oss-scanner/threat_model.md:381`).
  - **Test coverage:** `tests/test_rules.py:385-407` covers only the purpose-tag smuggle, the one case the extractor already refuses.
  - **Why `[human]`:** the brief required the engine to reuse this extractor unchanged (brief, *Creditor ID extraction*), and the threat model records the assumption for the backtest (`.oss-scanner/threat_model.md:343-349`). The new text at `:387-389` extends it to the engine without naming these two cases. Closing it changes a trust rule, and the choice is a design one:
    - believe `CRED+` only on sources whose memo format is declared SEPA-tagged, and require a purpose tag after it;
    - limit creditor-ID rules to `sign = "out"` lines;
    - stop a creditor-ID rule from overriding the flag when the ID's provenance is weak;
    - or accept the risk, and say so in *Known gaps* before a command wires the engine in.

## Checked, no finding

- **Flag gating** (`rules.py:637-657`, `:754`): a flagged token is never pre-markable through a memo rule, kNN or both; a flagged trade line is queued (`:797-798`). Tests cover each case (`tests/test_rules.py:180-224`, `:1090-1096`).
- **kNN result** (`rules.py:651-655`): used only when accepted and carrying an account. That account must be in the live chart of accounts, open on the date, allow the currency, and be neither the source nor a clearing account. It has no field a split could arrive in.
- **Destinations** (`rules.py:698-719`, `:745-748`): every split posting is checked, not only the first. An account missing from the chart of accounts queues the row, so an unvalidated `target` string in the file cannot reach a proposal.
- **Money** (`rules.py:474`, `:539`, `:758-777`): `cents` and `amount_cents` are accepted only as exact `int` (a float, a string and a boolean are refused). The split sums to zero by construction or the row is queued. A remainder of zero yields a 0-cent posting; that is tested as intended (`tests/test_rules.py:434`) and moves no balance.
- **Trade lines** (`rules.py:780-811`): a clearing account is reached only through a trade rule; a conflict, a flag or a missing clearing account queues the line; kNN is never asked. `pre_markable=True` on an unconflicted trade line leaves the settlement-evidence screen of proposal 0005 §18.1 to #127, as the brief scopes it.
- **Private file** (`rules.py:276-299`): type, owner and mode are checked with `fstat` on the same descriptor the content is read from, so there is no check-then-open race. A FIFO does not block. A symbolic link is followed and its target must pass the same checks, as the staging check does (`src/autobook/staging.py:306-312`).
- **Error texts and `repr`** (`rules.py:302-313`, `:506-510`): 669 malformed rules files (wrong types in every key, 5,000-deep nesting, oversized integers, a BOM, a NUL byte) each raised `RulesError` only, with nothing chained and no pattern, creditor ID or account in the message. An unknown key is quoted only when it is lower-case letters, `_` and `-`, the same convention as `src/autobook/config.py:30-34`; a private word typed as a key would be shown. `RulePattern`, `Rule`, `Row` and `Classification` show no pattern, token, account or amount in `repr`.
- **Pattern cost:** every pattern compiles through the rule-pattern module's step bound (`src/autobook/pipeline/rule_pattern.py:196-217`), so matching is linear in token length. Not this diff's code.
- **Flag matching is prefix-anchored** (`rule_pattern.py:220-240`): a token that does not start with the flag word is not flagged. That is the rule-pattern module's semantics from #186, unchanged here, so not raised.

How the reproducers ran: the system interpreters lack `scikit-learn`, so they ran with the harness instance's interpreter against `$PDCA_TARGET/src` (import path confirmed), with bytecode writing off; nothing was written to the target.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Decide whether criterion (7) requires a conflicting trade-row match to queue even when a higher-priority ordinary rule in that tier agrees with clearing. A synthetic trade row was pre-markable with both rules but queued with the conflicting rule alone. Criterion (7) says “also matches,” while criterion (2) and the governing design support counting only rules that could decide (brief.md:20 and :25, docs/design/proposals/draft/0005-beancount-ledger.md:837–845, src/autobook/pipeline/rules.py:633–642 and :791–810).
- [x] Validation — fitness-to-purpose — Decide whether this library-only milestone, with the trade review policy resolved and #186 included in the publish base or bundle, is sufficient for downstream callers that will rely on pre-markability. The synthetic gate does not validate the later review-file or staging integration (brief.md:30–36, src/autobook/pipeline/rules.py:583–604).
- [x] **Medium** — `src/autobook/pipeline/rules.py:563` and `:646-647`, through `src/autobook/pipeline/mining.py:164-190`. **Counterparty text can forge the creditor ID, and a forged ID decides the row at tier 1: pre-markable, above the ambiguity flag.**
- [ ] **The prerequisite is not merged, but the brief says it is.** Brief :40 reads "#186's `src/autobook/pipeline/rule_pattern.py` (merged in wave 1). Every `match.pattern` and every flag goes through it." `dependency-state.json` lists `"186": {"exists": true, "state": "PLANNED"}`. There is no `rule_pattern.py` on the target (Glob over `src/autobook/**/*.py` finds none, and Grep for `rule_pattern` across `src/` and `tests/` finds nothing). Until #186 lands, Do cannot "cite path:line on `main`" for the pattern module (brief :37). Criterion (6)'s "a `match` pattern that #186's module refuses (the module's reason is included)" cannot be written, and the module's API (its compile and flag functions and how they report errors) is unknown. Today, flag matching is `mining.Exclusions.carries_flag` (`mining.py:262-282`), not #186's. The brief should either say Do waits for #186 to merge and rebases on it, or say what to do if #186's API differs. As written it states a fact that is false on main.
- [ ] **Criterion (8) needs a TOML writer, which the stdlib lacks. That is a second deliverable the brief does not admit.** Brief :12-13 justifies TOML with "`tomllib` is in the standard library, so the gate needs no new dependency". But (8) requires "serialising and reloading it is byte-stable". `tomllib` only reads. Meeting (8) means either a hand-written TOML serialiser for the rule schema (inline tables, `splits` arrays, local dates, `held_out`, escaping of regex backslashes as in `"^REWE(?!\\w)"`), or a dependency such as `tomli-w` with a licence row. The second would contradict the decision recorded with the human. The writer is also arguably #179's job ("This is what #179's accept appends", brief :26 and :31). Either scope the writer here explicitly, with its own criteria for escaping and ordering, or move (8) to "loads with these fields" and leave serialisation to #179.
- [ ] **Existing tests pin the stub this bundle replaces, and the brief does not mention them.** `tests/test_knn.py:652-654` (`test_the_cascade_entry_point_is_still_the_stub`) asserts that `classifier.classify()` raises `NotImplementedError`. `tests/test_knn.py:636-644` pins `classifier.__all__` to an exact set. `tests/test_skeleton.py:22-34,60-71` requires every pipeline module not listed in `IMPLEMENTED` to export exactly one callable that raises `NotImplementedError`. A new `pipeline/rules.py` with a real API fails `:67` unless it is added to `IMPLEMENTED`. Brief :110 says "`classify` gains the cascade, or a new function replaces the stub; … Do picks one and keeps `__all__` truthful", but it names only `tests/test_rules.py` as the test file (:36). Three edits to existing test files are part of this change. The brief should name them, so that Check does not read them as a drive-by and Do does not "fix" the gate some other way.
- [ ] **Criterion (2) contradicts the brief's own "conflict rule MUST stay the same".** Brief :39 says the engine generalises `mining.apply_candidates` and "the conflict rule (disagreeing tier-4 matches) MUST stay the same". On main, any disagreement among matching tier-4 patterns leaves the row undecided (`mining.py:411-413`). Criterion (2) says "Within one tier, the higher `priority` wins" and only an *equal*-priority disagreement queues. So two tier-4 rules with different targets and different priorities decide in the engine, while the miner abstains. The difference may be intended, since mined rules all have the default priority, but the brief must say which rule governs. Otherwise a reviewer can fail the patch against :39 while it passes (2).
- [ ] **Criterion (7)'s flag case cannot be falsified as worded.** It says the line is queued "when a trade rule and another rule or an ambiguity flag both match one line and the other would decide differently". A flag never "decides" an account. It only forces `?` (0005 §6 `docs/design/proposals/draft/0005-beancount-ledger.md:832`, :861-862). 0005 :838-840 reads "a creditor-ID rule, another memo-pattern rule or an ambiguity flag that would decide it otherwise queues it". Does a flagged trade line always queue, or never? The criterion should state the flag case outright: for example, "a trade line whose token carries a flag is queued". Note also that ch.6 `06-runtime-view.md:232-233` says a trade line is "decided by the trade screens … not by this cascade; stop", while (7) gives it `method = rule`. 0005 governs per ch.6 :256-257, but the brief should cite that it chose 0005's wording.
- [ ] **The design specifies behaviour with no criterion.** Brief :54 says the loader "refuses a file that is not a regular file of the user", mirroring `staging.py:306-312` (`st_uid` and mode `& 0o077`). It also sets a default path under `$XDG_CONFIG_HOME/autobook/rules.toml`. Neither appears in criteria (1)-(8). The privacy refusal is a user-visible failure mode for a file holding personal data (AGENTS.md *User rules are personal data*). Either add a red→green criterion (a 0644 file is refused, a symlink or non-regular file is refused, and the message holds no content) or drop the check from this slice. As it stands, Check cannot hold Do to it.
- [ ] **A falsifiability citation does not resolve in the target.** Brief :27 cites `engine/scripts/run-verify.sh:7-9` and `:22-24`, but no `run-verify*` exists anywhere in the target checkout (Glob). It presumably lives in the PDCA instance repo. Worth saying so, so that "Do must cite path:line on `main`" (:37) is not applied to it. The posture itself (import inside test bodies, not in fixtures) is sound.
- [ ] C1 Spec — Confirm the affected-path search covered merged and closed or rejected work — the brief records a classifier/rules/mining search, but the supplied target has only a synthetic base commit and no upstream refs or PR records to verify full coverage (brief.md:46).
- [ ] C5 Causal adequacy — Decide whether the structural trade check must honor every conflicting match under criterion (7) or only the highest-priority matches under criterion (2) — a lower-priority fee rule currently disappears behind a clearing-account rule in the same tier, letting the trade pre-mark instead of queue (brief.md:20, brief.md:25, src/autobook/pipeline/rules.py:630, src/autobook/pipeline/rules.py:795).
- [x] `src/autobook/pipeline/rules.py:757-773` (pinned by `tests/test_rules.py:410`, id "nothing left over"): when the fixed postings use up the whole line, the `remainder` posting is booked as **0 cents**, and the row stays `pre_markable=True`. Probe: a 4000-cent debit with `{A fixed 4000, B remainder}` gives `[(Giro, -4000), (A, 4000), (B, 0)]`, pre-markable. In practice this is the insurer dropping one part of a bundle: the template no longer fits the line, yet a zero-amount posting to `Hausrat` is pre-marked `a` instead of reaching a human. Proposal 0005 §6.1 (`0005-beancount-ledger.md:994-996`) and the brief only require an exact sum, which holds, so this is not a defect against the spec. The choice needs a human: keep a zero remainder, drop it, or queue the row (`split-mismatch`)? The same path lets a 0-cent line with a remainder-only template produce two 0-cent postings, pre-marked.
- [x] **Medium: counterparty text can supply the creditor ID on a memo with no purpose tag, and tier 1 then pre-marks a flagged row.** `src/autobook/pipeline/rules.py:559` (decided at `rules.py:642-643`; the extractor is `src/autobook/pipeline/mining.py:181-183`, made public at `mining.py:193-200`).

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
- Iteration delta (if iterating): - Zero remainder: when a split's fixed postings use up the whole line and the remainder would be 0 cents, queue the row as `split-mismatch` instead of booking a 0-cent posting (something may have changed, e.g. the insurer dropped part of a bundle). Same for a remainder-only template on a 0-cent line. Update the "nothing left over" case in tests/test_rules.py to expect the queue. - Keep everything else as built. In particular the trade-line priority behaviour is accepted: only the highest-priority matching rules of each tier are checked against the clearing account — that is what priority is for. - The forged creditor-ID finding (security, Medium) is accepted as a risk and goes to a follow-up issue; it is not rebuild work. Fitness-to-purpose (library-only milestone) is accepted. - Optional: add the two tests the adversary found missing — a fixed split posting of 0 cents is refused at load, and the first trade rule in file order is named when two match.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
