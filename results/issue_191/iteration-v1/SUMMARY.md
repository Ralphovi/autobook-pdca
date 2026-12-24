# Result — issue 191 / mining-creditor-id-and-seed-edges

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Five follow-ups from #178, all in rule mining (`src/autobook/pipeline/mining.py`), checked on 272265e.
  - (1) Two tier-4 gates are untested. Removing the kNN gate (`result.accepted`, `:531`) or check (ii), the token's own rows agree (`:520-522`), leaves all 636 mining, backtest, linkage and rules tests green.
  - (2) The text claims more than the trust rule does. The docstring (`:170-172`), ch.5 (`docs/design/architecture/05-building-block-view.md:1569-1570`) and `.oss-scanner/threat_model.md:380-382` say counterparty text cannot substitute a creditor ID. But `EREF+CRED+DE00ZZZ00000000001 SVWZ+ GUTSCHRIFT` is accepted, and so is purpose text with no recognised tag in front, `UEBERWEISUNG CRED+DE00ZZZ00000000001`: the rule distrusts only a `CRED+` after `SVWZ+`, `ABWA+` or `ABWE+` (`:179-181`).
  - (3) `_read_creditor_id` upper-cases the memo first (`:174`), so a non-ASCII value turns into a different, valid ID: `CRED+DE00Zß00000000001` → `DE00ZSS00000000001`, and `ſ` → `S`, `ı` → `I`.
  - (4) Untagged text after the ID is glued into it: `CRED+DE00ZZZ00000000001 RECHNUNG 4711` → `DE00ZZZ00000000001RECHNUNG4711`. That splits one creditor's rows into groups of one, and `creditor_id_refused` does not count it.
  - (5) The six-row minimum is applied to the pattern group, not to the seed (`:525-527`). 1 × `ZETA`, 3 × `ZETA MARKT` and 2 × `ZETA BACKEREI` on one account mine `^ZETA(?!\w)`, which then decides a merchant never seen, `ZETA APOTHEKE`.
- Success criterion: In `tests/test_mining.py`, on synthetic data:
  - (1a) 6 × `ZETA MARKT` → account A and 10 × `ZETA MARKTS` → account B in one partition mine nothing.
  - (1b) 1 × `ZETA` → B in January 2021 and 12 × `ZETA` → A in January 2025, cutoff 2025-03-01, mine nothing.
  - (2) `EREF+CRED+DE00ZZZ00000000001 SVWZ+ GUTSCHRIFT` and `UEBERWEISUNG CRED+DE00ZZZ00000000001` yield that ID, pinned by a test whose comment says it is a known limit of the trust rule. The three texts say what the rule checks, and do not speak of the "purpose field", which the rule cannot see: text after an `SVWZ+`, `ABWA+` or `ABWE+` tag can at most remove a row's ID, never supply one; where the bank wrote no `CRED+`, any other text can supply one, including the value of `EREF+` and text with no tag in front.
  - (3) A `CRED+` value with a non-ASCII character yields no ID and counts as `malformed`: `ß`, `ſ` and `ı`, each placed so that upper-casing would give a valid ID. Non-ASCII text outside the value changes nothing: `STRAßE CRED+DE00ZZZ00000000001 SVWZ+ CAFÉ` still yields the ID. A lower-case ASCII ID is still accepted. The backtest report counts the refusal under `creditor_id_refused.malformed`.
  - (4) A value that starts with `DE` and is not exactly 18 characters once line breaks and spaces are removed yields no ID and counts as `malformed`: `CRED+DE00ZZZ00000000001 RECHNUNG 4711`, `… MAX MUSTERMANN`, `… 4711`, and a 17-character ID. The same ID split by line breaks and spaces is still accepted (`tests/test_mining.py:643-647`). `is_creditor_id` agrees with the extractor on every one of these values. In `tests/test_rules.py`, a rules file whose `match.creditor_id` is a 17-character `DE` ID is refused at load, and the message says that a German ID has 18 characters, without quoting the value.
  - (5) The rows of Defect (5) mine nothing. With six `ZETA` rows of its own beside them, `^ZETA(?!\w)` is mined, and `rows` still counts the whole pattern group (11).
  - (6) Every existing test stays green and unedited.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Items 1 to 5 as stated in the criterion. Production code changes only in `mining.py`, plus the text of one message in `src/autobook/pipeline/rules.py:440-443`: "(upper case, no spaces)" would no longer tell a user why a 17-character German ID is refused. Check the value for non-ASCII characters as the memo gave it, before any upper-casing. Two traps: `"ß".upper()` is longer than `ß`, so an index into the upper-cased memo is not an index into the raw one; and `re.IGNORECASE` on text matches `ſ` for `S`. Docs: ch.5 `:1562-1582` (the wording of (2), the two new refusals under `malformed`, the seed's own minimum), `:1911-1912`, and the rules file's `match` key at `:1076` (a German ID has exactly 18 characters); `.oss-scanner/threat_model.md:378-384`, which must also say that the rule engine now reads IDs with this extractor, so a payer who controls `EREF+` or untagged text on an incoming payment can pick which creditor-ID rule matches. *Known limits of (4)*, to document in ch.5: only German IDs have their length checked, so text after another country's ID is still glued in (`CRED+AT00ZZZ00000000001 RECHNUNG 4711`); and a German ID that is too short is still accepted when the text after it brings it to 18 characters (`CRED+DE00ZZZ0000000001 X` → `DE00ZZZ0000000001X`). / out of scope: refusing a `CRED+` inside `EREF+` or any other change to the trust rule; ID lengths of other countries and check digits; the values of `MIN_ROWS` and `MIN_AGREEMENT`; the kNN gates; a test for condition (iii), that the query's candidate is the seed's destination, which is also untested but not in the issue; the normaliser; editing proposal 0004, which is accepted and immutable.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (11 of 225 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/rules.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #191 to reject malformed creditor IDs, require six exact-token bookings for tier-4 seeds, and verify and document the existing mining and trust rules.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art on the rules and documentation paths before sign-off to catch duplicate work or a prior rejection. The acceptance criteria are testable, and Plan records a merged and closed PR search by path for the two mining files. The supplied target has a single synthetic base commit (`brief.md:18`, `brief.md:38`, `src/autobook/pipeline/rules.py:439`, `tests/test_rules.py:926`, `docs/design/architecture/05-building-block-view.md:1610`, `.oss-scanner/threat_model.md:389`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the added tests present, 11 assertions reproduced the overbroad seed, Unicode conversion, German ID length, and rules-file acceptance defects (`tests/test_mining.py:628`, `tests/test_mining.py:743`, `tests/test_mining.py:779`, `tests/test_rules.py:926`, `review-red.log:280`, `gate-logs/C4-verify.log:306`). |
| C3 Change | PASS | The patch stays within the approved mining, rules-file diagnostic, synthetic test, and documentation scope. Existing tests are untouched, and the six exact-token bookings still produce an 11-row pattern group (`src/autobook/pipeline/rules.py:439`, `tests/test_mining.py:621`, `tests/test_mining.py:634`, `brief.md:33`). |
| C4 Verification (red→green) | PASS | Restoring the identical patch turned 11 failures into 225 passes locally. The frozen host gate passed all eight sessions and collected 3,175 tests in the book image (`review-red.log:291`, `review-green.log:5`, `gate-logs/C4-verify.log:308`, `gate-logs/C4-ci.log:117`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The rejected IDs are traced to the original memo characters and the same shape check used when loading rules. The seed threshold uses exact-token evidence, and removing either existing tier-4 check independently produced the candidate its regression test is meant to prevent (`src/autobook/pipeline/mining.py:189`, `src/autobook/pipeline/mining.py:212`, `src/autobook/pipeline/mining.py:537`, `tests/test_mining.py:605`, `tests/test_mining.py:617`). |
| T1 Structure | PASS | Mining, live rules, and backtest reporting agree on ID acceptance through the shared extractor, and rules-file validation uses the same canonical ID check (`src/autobook/pipeline/mining.py:257`, `src/autobook/pipeline/rules.py:439`, `src/autobook/pipeline/rules.py:584`, `src/autobook/pipeline/trial.py:574`). |
| T2 Shape | PASS | Existing consumers receive the same ID and refusal shapes, with a value-free loader diagnostic and an explicit threat-model account of the retained trust limits. The frozen scanner confirms both relevant files changed (`src/autobook/pipeline/mining.py:157`, `tests/test_rules.py:926`, `.oss-scanner/threat_model.md:389`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The additional character pass and storage are linear in memo length and confined to memos that reach value validation. Undersampled seeds exit before pattern compilation and the kNN query (`src/autobook/pipeline/mining.py:181`, `src/autobook/pipeline/mining.py:189`, `src/autobook/pipeline/mining.py:537`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate recorded the deferral and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether the stricter seed minimum has an acceptable held-out coverage and precision trade-off on attended real-history evidence. The synthetic cases establish the six-booking boundary, while the prior R1 figures were measured before it was enforced per token (`src/autobook/pipeline/mining.py:537`, `tests/test_mining.py:621`, `brief.md:44`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm deployed rules files can tolerate the stricter German ID check before rollout. One previously accepted invalid ID now makes the entire file fail to load. The synthetic loader test verifies the refusal and the diagnostic (`src/autobook/pipeline/rules.py:439`, `tests/test_rules.py:926`, `brief.md:45`). |

The independent red leg used a Git stash of the two production files. After the green leg, the target diff matched `patch.diff` byte for byte. The two in-memory mutations yielded a 10-row candidate without the kNN acceptance check and a 13-row candidate at 0.9869 agreement without the exact-token destination agreement check. A synthetic backtest containing the four German length examples counted four `malformed` refusals (`tests/test_mining.py:605`, `tests/test_mining.py:617`, `tests/test_mining.py:779`, `src/autobook/pipeline/trial.py:574`).

Local formatting, lint, types, licences, spelling, and docs passed. The local full-suite attempt passed 3,045 tests, with 118 Paperless outcomes caused by the sandbox denying creation of loopback sockets. Docker socket access was also denied. Local collection imported the suite and found 3,178 tests. The frozen host logs supply the successful full-suite and book-image evidence (`review-nox.log:142`, `review-nox.log:4478`, `review-licences.log:10`, `gate-logs/C4-ci.log:117`, `gate-logs/C4-testenv-collect.log:41`).

For attended backtest sign-off, run the command below once on the pre-fix revision and once on the patched revision, using the same private corpus, chart of accounts, gate settings, and normaliser configuration. Set `REPORT` to a distinct output path for each run. Compare coverage and precision under `methods.rule.strata` and the change in `creditor_id_refused.malformed` (`AGENTS.md:63`, `src/autobook/pipeline/trial.py:597`, `src/autobook/pipeline/trial.py:889`).

```sh
autobook trial backtest --corpus "$CORPUS" --coa "$COA" --out "$REPORT" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN"
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 191

I could not refute the behaviour of the fix. The red→green proof holds and runs the production functions. Two tests leave part of the new behaviour unpinned, and one claim in the brief does not hold on the command line.

- NEEDS-HUMAN [impl] — `tests/test_mining.py:621`: the new six-row seed minimum (`src/autobook/pipeline/mining.py:537`) is not pinned at six from below. The test tries a seed with 1 own row (refused) and one with 6 (mined), nothing between. I changed `len(by_token[token]) < MIN_ROWS` to `< 5`, and then to `< 2`: all 225 tests in `test_mining.py` and `test_rules.py` stay green both times. **Failing case under the `< 5` mutant:** 5 × `ZETA` + 1 × `ZETA MARKT` on one account mines `^ZETA(?!\w)` with 6 rows, which is the defect of item 5; the patch as written correctly mines nothing. `mixed_partition(5)` does not catch it, because there the whole group has 5 rows and `_verdict` refuses it. Fix: assert that 5 own rows plus 1 longer name mine nothing.
- NEEDS-HUMAN [impl] — `tests/test_mining.py:779`: no test pins that the 18-character rule is for German IDs only (`src/autobook/pipeline/mining.py:220`). Removing `not value.startswith("DE") or`, so that every country needs 18 characters, also leaves all 225 tests green. **Failing case under that mutant:** a 19-character Dutch-style ID, `NL00ZZZ000000000001`, would be refused in memos, and in the rules file would refuse the whole file. Fix: assert that a non-`DE` ID of another length is accepted by `read_creditor_id` and `is_creditor_id`. The documented limit `CRED+AT00ZZZ00000000001 RECHNUNG 4711` would serve too.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rules.py:441`: the brief's sign-off note says a rules file with a German ID of another length is refused and "the message says why". No command shows that message. `autobook rules accept` replaces it with "the rules file is not valid (RulesError); nothing was changed" (`src/autobook/pipeline/rule_accept.py:774`), and `trial mine` with a similar fixed text (`src/autobook/pipeline/trial.py:1440`). Reproduced through `cli.main` for `rules accept`; read in the source for `trial mine`. **Concrete case:** the old miner turns 7 rows of `STROM CRED+DE00ZZZ00000000001 RECHNUNG` into a tier-1 candidate `DE00ZZZ00000000001RECHNUNG`, and the old loader accepts a rule with that ID. After this patch that rule makes the whole file refuse, with no hint of which rule or why. Hiding the text is deliberate (ch.5, `docs/design/architecture/05-building-block-view.md:1810`), so the choice is the human's: accept it, mention it in the release notes or PR text, or open an issue for a safe hint such as the rule's position.

## Attempted, could not refute

- **Red→green.** `gate-logs/C4-verify.log` shows 11 of 225 failing without the fix, on real assertions with the defective values, not on import errors. I re-ran the two test files with the fix in a fresh environment: 225 passed. I did not re-run the full gate; its result is taken from `gate-logs/C4-ci.log`.
- **(1a) and (1b) by mutation.** Dropping `result.accepted` fails only the kNN-gate test, and dropping the own-rows-agree check fails only the disagreement test. Both tests do what the brief asks.
- **Non-ASCII handling (`src/autobook/pipeline/mining.py:194`).** 400,000 random memos with `ß`, `ſ`, `ı`, `ŉ`, `ΐ`, `İ`, line breaks and split tags: every accepted ID was ASCII, passed `is_creditor_id` and stood in the memo's own ASCII characters. The flags always lined up with the upper-cased memo. Removing the check, applying it to the whole memo, or indexing by raw position each fails a test.
- **German length.** Changing `==` to `<=` or to `>=` each fails a test.
- **Saved candidate files.** A line with a glued German ID saved before the upgrade no longer makes a valid rule, so by the code `rules accept` refuses it with its line number before writing (`src/autobook/pipeline/rule_accept.py:387`). Read, not run.
- **Wording of (2).** The mining docstrings, ch.5 and `.oss-scanner/threat_model.md` match what the code does, and none still says "purpose field".

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: statement memo text (`raw_memo`, counterparty-written), read by the creditor-ID extractor for mining and the rule engine; the `match.creditor_id` check also applies to the user's rules file and to lines of a candidate file handed back.

**No security finding.** No NEEDS-HUMAN items. The patch only makes the extractor and the miner abstain more.

What I checked:

- **Non-ASCII refusal** (`src/autobook/pipeline/mining.py:166-198`): I enumerated all non-ASCII characters whose `upper()` is pure ASCII (`ß`, `ı`, `ſ`, and the `ﬀ` to `ﬆ` ligatures). The per-character `foreign` flags stay aligned with the upper-cased memo. A tag formed by `ſ` can end a value or count as a purpose tag, but it cannot put a non-ASCII character into an accepted ID. A 2,000,000-character `ß` memo took about 0.26 s, so there is no disproportionate cost. I ran these probes with `sklearn` and its dependencies stubbed, as they are not installed here. For the test suite I rely on `gate-logs/C4-ci.log` and `C4-verify.log`.
- **The threat model's new claim** (`.oss-scanner/threat_model.md:389-400`): "text after `SVWZ+`/`ABWA+`/`ABWE+` never supplies an ID" holds in the code and in my probes, including with a line break inside the tag.
- **German length check against a candidate file mined before this patch** (`src/autobook/pipeline/rule_accept.py:387`, in `_plan`): an accepted line with a glued `DE` ID fails `rules.loads` before anything is written, so it cannot leave an unloadable rules file. An existing rules file holding such an ID is refused whole, with no value quoted. That is fail-closed, and the brief records it as confirmed by the human.
- **Tier-4 seed minimum** (`src/autobook/pipeline/mining.py:537`): each token is judged on its own, so the change can only remove candidates. It does not revise broad rules already accepted into a rules file.
- **Tests:** the hostile cases are covered (non-ASCII values, shifted positions, glued text, a 17-character rules-file ID), not only the friendly path.

Note, not a finding against this diff: a payer who controls `EREF+` or untagged text can still supply a creditor ID where the bank wrote none, and so pick a matching creditor-ID rule. This predates the patch, is out of the brief's scope, and is now stated in the threat model and pinned by a test. The brief says closing it needs its own issue. I saw no issue number for it in the brief or the patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art on the rules and documentation paths before sign-off to catch duplicate work or a prior rejection. The acceptance criteria are testable, and Plan records a merged and closed PR search by path for the two mining files. The supplied target has a single synthetic base commit (`brief.md:18`, `brief.md:38`, `src/autobook/pipeline/rules.py:439`, `tests/test_rules.py:926`, `docs/design/architecture/05-building-block-view.md:1610`, `.oss-scanner/threat_model.md:389`).
- [ ] T5 Judgment — Decide whether the stricter seed minimum has an acceptable held-out coverage and precision trade-off on attended real-history evidence. The synthetic cases establish the six-booking boundary, while the prior R1 figures were measured before it was enforced per token (`src/autobook/pipeline/mining.py:537`, `tests/test_mining.py:621`, `brief.md:44`).
- [ ] Validation — fitness-to-purpose — Confirm deployed rules files can tolerate the stricter German ID check before rollout. One previously accepted invalid ID now makes the entire file fail to load. The synthetic loader test verifies the refusal and the diagnostic (`src/autobook/pipeline/rules.py:439`, `tests/test_rules.py:926`, `brief.md:45`).
- [ ] `tests/test_mining.py:621`: the new six-row seed minimum (`src/autobook/pipeline/mining.py:537`) is not pinned at six from below. The test tries a seed with 1 own row (refused) and one with 6 (mined), nothing between. I changed `len(by_token[token]) < MIN_ROWS` to `< 5`, and then to `< 2`: all 225 tests in `test_mining.py` and `test_rules.py` stay green both times. **Failing case under the `< 5` mutant:** 5 × `ZETA` + 1 × `ZETA MARKT` on one account mines `^ZETA(?!\w)` with 6 rows, which is the defect of item 5; the patch as written correctly mines nothing. `mixed_partition(5)` does not catch it, because there the whole group has 5 rows and `_verdict` refuses it. Fix: assert that 5 own rows plus 1 longer name mine nothing.
- [ ] `tests/test_mining.py:779`: no test pins that the 18-character rule is for German IDs only (`src/autobook/pipeline/mining.py:220`). Removing `not value.startswith("DE") or`, so that every country needs 18 characters, also leaves all 225 tests green. **Failing case under that mutant:** a 19-character Dutch-style ID, `NL00ZZZ000000000001`, would be refused in memos, and in the rules file would refuse the whole file. Fix: assert that a non-`DE` ID of another length is accepted by `read_creditor_id` and `is_creditor_id`. The documented limit `CRED+AT00ZZZ00000000001 RECHNUNG 4711` would serve too.
- [ ] `src/autobook/pipeline/rules.py:441`: the brief's sign-off note says a rules file with a German ID of another length is refused and "the message says why". No command shows that message. `autobook rules accept` replaces it with "the rules file is not valid (RulesError); nothing was changed" (`src/autobook/pipeline/rule_accept.py:774`), and `trial mine` with a similar fixed text (`src/autobook/pipeline/trial.py:1440`). Reproduced through `cli.main` for `rules accept`; read in the source for `trial mine`. **Concrete case:** the old miner turns 7 rows of `STROM CRED+DE00ZZZ00000000001 RECHNUNG` into a tier-1 candidate `DE00ZZZ00000000001RECHNUNG`, and the old loader accepts a rule with that ID. After this patch that rule makes the whole file refuse, with no hint of which rule or why. Hiding the text is deliberate (ch.5, `docs/design/architecture/05-building-block-view.md:1810`), so the choice is the human's: accept it, mention it in the release notes or PR text, or open an issue for a safe hint such as the rule's position.
- [ ] **Criterion (2) asks for a sentence that is still false.** It wants all three texts to say "text in the *purpose field* cannot substitute an ID". The rule does not know where the purpose field is. It only knows whether an `SVWZ+`, `ABWA+` or `ABWE+` tag stands before `CRED+` (`src/autobook/pipeline/mining.py:179-181`). Purpose text with no recognised tag in front is trusted: `_read_creditor_id("UEBERWEISUNG CRED+DE00ZZZ00000000001")` returns the ID (run on a scratch copy). `raw_memo` is whatever the ledger narration holds (`src/autobook/book/reader.py:837`), and ch.5 already says a tag split by a space is not recognised. The issue's thread proposed the "purpose field" wording, but the brief should not copy it unchecked. Suggested wording: "text after an `SVWZ+`, `ABWA+` or `ABWE+` tag cannot substitute an ID; any other text can, including `EREF+` and untagged text".
- [ ] **The invariant promises more than criterion (4) and the scope deliver.** The invariant says an ID is accepted "only when the memo holds exactly that ID" and is never built "out of other characters or neighbouring text". The planned fix breaks this in two cases:
- [ ] **The doc and message list misses the rules-file side of item 4.** The notes say item 4 tightens the rules file, so a German ID of another length now refuses the whole file at load. But the Scope lists only ch.5 `:1562-1582` and `:1911-1912` plus the threat model, limits production edits to `mining.py`, and says `rules.py` needs none. Two places would then be incomplete:

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — `tests/test_mining.py:621`: the new six-row seed minimum (`src/autobook/pipeline/mining.py:537`) is not pinned at six from below. The test tries a seed with 1 own row (refused) and one with 6 (mined), nothing between. I changed `len(by_token[token]) < MIN_ROWS` to `< 5`, and then to `< 2`: all 225 tests in `test_mining.py` and `test_rules.py` stay green both times. **Failing case under the `< 5` mutant:** 5 × `ZETA` + 1 × `ZETA MARKT` on one account mines `^ZETA(?!\w)` with 6 rows, which is the defect of item 5; the patch as written correctly mines nothing. `mixed_partition(5)` does not catch it, because there the whole group has 5 rows and `_verdict` refuses it. Fix: assert that 5 own rows plus 1 longer name mine nothing.; `tests/test_mining.py:779`: no test pins that the 18-character rule is for German IDs only (`src/autobook/pipeline/mining.py:220`). Removing `not value.startswith("DE") or`, so that every country needs 18 characters, also leaves all 225 tests green. **Failing case under that mutant:** a 19-character Dutch-style ID, `NL00ZZZ000000000001`, would be refused in memos, and in the rules file would refuse the whole file. Fix: assert that a non-`DE` ID of another length is accepted by `read_creditor_id` and `is_creditor_id`. The documented limit `CRED+AT00ZZZ00000000001 RECHNUNG 4711` would serve too.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
