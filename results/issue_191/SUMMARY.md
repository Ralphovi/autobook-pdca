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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (11 of 229 failed), green with it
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

Issue #191 tightens creditor-ID parsing, requires six bookings of the exact tier-4 seed token, and documents the existing memo trust rule.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that Plan permits new tier-4 candidates after ID refusal — six synthetic rows produced zero candidates on base and one six-row tier-4 candidate with the patch, so the brief's “never less” abstention claim needs qualification. `brief.md:8`, `src/autobook/pipeline/mining.py:519` |
| C2 Reproduction (red pre-fix) | PASS | With the new tests in place and the two production files stashed, 11 of 229 tests failed on assertions covering Unicode conversion, German ID length, rules-file acceptance, and the undersized seed. `tests/test_mining.py:628`, `tests/test_mining.py:746`, `tests/test_mining.py:782`, `tests/test_rules.py:931` |
| C3 Change | PASS | The patch covers the agreed parser and seed cases, the rules-file diagnostic and the living docs. All existing test bodies are preserved, and both documented memo trust cases still pass. `src/autobook/pipeline/mining.py:196`, `src/autobook/pipeline/mining.py:537`, `src/autobook/pipeline/rules.py:439`, `tests/test_mining.py:723` |
| C4 Verification (red→green) | PASS | The independent rerun moved from 11 assertion failures to 229 passes. The related suite passed all 803 tests. Frozen evidence records all eight nox sessions passing and the container collecting 3,179 tests. `tests/test_mining.py:621`, `gate-logs/C4-verify.log:306`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The fixes act on the two causes directly, preserving the original character provenance and requiring evidence from the named seed itself. Targeted mutations independently failed the new kNN, own-row agreement, six-row boundary, and German-only tests. `src/autobook/pipeline/mining.py:194`, `src/autobook/pipeline/mining.py:220`, `src/autobook/pipeline/mining.py:537`, `tests/test_mining.py:599`, `tests/test_mining.py:611`, `tests/test_mining.py:632`, `tests/test_mining.py:807` |
| T1 Structure | PASS | Extraction and rules-file validation share the same identifier predicate, and production classification uses the same extractor as mining, so the two consumers agree on which IDs can match. `src/autobook/pipeline/mining.py:196`, `src/autobook/pipeline/mining.py:257`, `src/autobook/pipeline/rules.py:439`, `src/autobook/pipeline/rules.py:584` |
| T2 Shape | PASS | The report retains its refusal categories, the invalid rule diagnostic names the field without quoting its value, and the threat model describes the residual production matching risk. Confirmed both required paths changed. `src/autobook/pipeline/trial.py:612`, `tests/test_rules.py:933`, `.oss-scanner/threat_model.md:396`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The backtest reports malformed IDs without aborting the run, and the valid seed still reports all 11 matching rows. The reported counts remain usable for tracking refusals and candidate support. `tests/test_mining.py:637`, `tests/test_mining.py:749` |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate performs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Decide whether to carry the documented payer-controlled memo risk forward into rule pre-marking, and close the prior-art search for the remaining changed paths before sign-off. The brief records merged and closed work for the miner and its tests only, and the review target has a single synthetic base commit. `.oss-scanner/threat_model.md:394`, `brief.md:38`, `brief.md:46` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the held-out coverage and precision on local booking history and the loading behavior of existing rules are acceptable — synthetic tests establish the boundaries, and a legacy German ID of the wrong length can cause the whole rules file to be refused. `src/autobook/pipeline/trial.py:597`, `src/autobook/pipeline/rules.py:439`, `brief.md:43` |

### Evidence for sign-off

- For the Plan decision, I mined six bookings of the same synthetic merchant and account with one German ID followed by distinct untagged numbers. The base accepted each longer value as a distinct ID and mined zero candidates. The patch refused those IDs and mined one tier-4 candidate with six rows. This exercises the documented fallback. `docs/design/architecture/05-building-block-view.md:1615`, `src/autobook/pipeline/mining.py:519`
- The local Python 3.13 run collected 3,179 tests, with the Fava module skipped because Fava was unavailable. Docker socket access was denied locally, so the image collection verdict uses the frozen output. Docs and spelling passed locally. Cached Ruff 0.17.7 formatted all four Python files and reported the same pre-existing lint diagnostic on base and patch. The frozen gate records a clean run with pinned Ruff 0.14.2. Gitleaks found no leaks in the patch. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/C4-ci.log:14`, `gate-logs/C4-ci.log:21`, `src/autobook/pipeline/rules.py:807`
- For prior art, the brief cites merged PRs #187, #200, #202, #201 and #223 plus the #42 and #179 slices. The unconfirmed merged and closed/rejected search paths are `src/autobook/pipeline/rules.py`, `tests/test_rules.py`, `docs/design/architecture/05-building-block-view.md` and `.oss-scanner/threat_model.md`. `brief.md:38`
- For validation, run `autobook trial backtest --corpus "$CORPUS" --coa "$COA" --out "$REPORT" --max-distance "$DISTANCE" --min-margin "$MARGIN"` on base and patched installs with the same private corpus, settings and separate output paths. Compare `methods.rule.coverage`, `methods.rule.precision`, and `creditor_id_refused.malformed`. On the patched install, run `python -c 'from autobook.pipeline.rules import load; load()'` with the user's usual configuration to check the active rules file. `src/autobook/pipeline/trial.py:597`, `src/autobook/pipeline/trial.py:612`, `src/autobook/pipeline/trial.py:889`, `src/autobook/pipeline/rules.py:265`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 191

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no
NEEDS-HUMAN findings. I ran everything in a scratch copy of `$PDCA_TARGET` with a fresh
environment (Python 3.14, `beancount`, `scikit-learn`, `pytest`). I did not re-run the full
`nox` gate; for that I rely on `gate-logs/C4-ci.log`.

## Attempts that failed to refute

- **Red→green evidence, reproduced.** With `mining.py` and `rules.py` put back to the pre-fix
  commit, 11 of 229 tests fail; with the patch, 229 pass. That matches the C4-verify row. The
  11 are the cases for items 3, 4 and 5, as the brief predicts, and they fail on assertions
  about the production functions. No existing test line was removed or edited.
- **Round 1 finding, seed minimum: closed.** Changing `src/autobook/pipeline/mining.py:537` to
  `< 5` now fails `tests/test_mining.py:621`, through the new case at `:631` (five `ZETA` rows
  and one `ZETA MARKT`). `<= MIN_ROWS` fails 11 tests.
- **Round 1 finding, German IDs only: closed.** Dropping the `DE` condition at
  `src/autobook/pipeline/mining.py:220` now fails all three cases of
  `tests/test_mining.py:807`. Loosening `==` to `<=` or `>=` fails too.
- **Items 1a and 1b, by mutation.** Dropping `result.accepted`
  (`src/autobook/pipeline/mining.py:548`) fails only `tests/test_mining.py:599`. Dropping the
  "own rows agree" check fails only `tests/test_mining.py:611`. Each new test pins its own gate.
- **Non-ASCII position mapping** (`src/autobook/pipeline/mining.py:194-196`). The flag list
  assumes that upper-casing character by character equals upper-casing the whole memo. I checked
  every code point between two ASCII letters and found no exception. Six mutants (no flags, raw
  indexing, raw slicing, and flags over too wide a range in three ways) each fail at least one
  test.
- **Extractor fuzzing.** 400,000 generated memos mixed tags, `ß`, `ſ`, `ı`, ligatures, no-break
  spaces, tabs and split tags. Every accepted ID was ASCII, passed `is_creditor_id`, had 18
  characters if German, and appeared as such in the memo's own ASCII text. Every memo with a
  `CRED+` tag but no ID had a reason.
- **"Can never supply one"** (`docs/design/architecture/05-building-block-view.md:1619-1622`).
  A `CRED+` after `SVWZ+` gives `after_purpose`, and a second one after the bank's gives
  `multiple`. I found no counterexample to the new wording.

## Observations, no action requested

- `src/autobook/pipeline/mining.py:548`: condition (iii), that the query's candidate is the
  seed's destination, is still unpinned; removing it leaves all 229 tests green. The brief puts
  this test out of scope.
- `.oss-scanner/threat_model.md:396-398` says a payer can pick which creditor-ID rule matches.
  Read with `:532-533`, that choice also passes the ambiguity flag, because only a creditor-ID
  rule may pre-mark a flagged token. Nothing calls the engine from a command yet, and the brief
  leaves changing the trust rule to its own issue. That issue should name this consequence.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: OFX memo text (`raw_memo`, written by the counterparty or payer), read by the creditor-ID extractor and the tier-4 token miner. The user's rules file `match.creditor_id` is also validated more strictly.

**No new security finding from this diff.** No NEEDS-HUMAN items. Each change to the reader or miner makes it abstain more often.

Checked:

- **Non-ASCII refusal** (`src/autobook/pipeline/mining.py:188-197`): the per-character `foreign` flags keep the upper-cased positions aligned with the raw memo, including where `ß` or a ligature expands. I ran a seeded fuzz of 400,000 random memos built from `CRED+`, `SVWZ+`, `EREF+`, expanding and ASCII-folding characters and line breaks. In the 1,810 accepted results, no ID used a non-ASCII character and no `DE` ID had a length other than 18. This ran with scikit-learn stubbed out, since it is not installed here; the reader does not use it.
- **German length rule** (`mining.py:212-219`, `src/autobook/pipeline/rules.py:439-443`): the miner, the rule engine and the rules loader share one predicate. The new refusal message quotes no value. A rules file holding a `DE` ID of another length now refuses the whole file, which fails closed and was confirmed at Plan.
- **Seed minimum** (`mining.py:537-548`): the pattern group contains the seed's own rows, so removing the old `len(group) < MIN_ROWS` check loosens nothing. The kNN gates and the agreement check are unchanged.
- **Tests**: they cover the hostile cases (Unicode folding, trailing text, one own row and five own rows below the seed minimum, non-`DE` lengths). C4-verify records red without the fix (11 of 229 failed) and green with it. I did not re-run the test suite.

Notes, not findings against this patch:

- Low, documentation only, `.oss-scanner/threat_model.md:391-398`: the text says who can remove or supply an ID, but not that untagged text after a bank-written `CRED+` can also alter one. `CRED+AT00ZZZ00000000001 RECHNUNG 4711` still yields `AT00ZZZ00000000001RECHNUNG4711`, and a 17-character `DE` ID followed by `X` still yields 18 characters. The behaviour predates the patch and is recorded as a known limit in chapter 5 and in the tests.
- `mining.py:181-184`: a payer can still supply a creditor ID through `EREF+` or untagged text where the bank wrote no `CRED+`, and so pick a matching tier-1 rule. The patch does not widen this; it now states it correctly. The brief leaves closing it to a separate issue.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm that Plan permits new tier-4 candidates after ID refusal — six synthetic rows produced zero candidates on base and one six-row tier-4 candidate with the patch, so the brief's “never less” abstention claim needs qualification. `brief.md:8`, `src/autobook/pipeline/mining.py:519`
- [x] T5 Judgment — Decide whether to carry the documented payer-controlled memo risk forward into rule pre-marking, and close the prior-art search for the remaining changed paths before sign-off. The brief records merged and closed work for the miner and its tests only, and the review target has a single synthetic base commit. `.oss-scanner/threat_model.md:394`, `brief.md:38`, `brief.md:46`
- [x] Validation — fitness-to-purpose — Decide whether the held-out coverage and precision on local booking history and the loading behavior of existing rules are acceptable — synthetic tests establish the boundaries, and a legacy German ID of the wrong length can cause the whole rules file to be refused. `src/autobook/pipeline/trial.py:597`, `src/autobook/pipeline/rules.py:439`, `brief.md:43`
- [x] **Criterion (2) asks for a sentence that is still false.** It wants all three texts to say "text in the *purpose field* cannot substitute an ID". The rule does not know where the purpose field is. It only knows whether an `SVWZ+`, `ABWA+` or `ABWE+` tag stands before `CRED+` (`src/autobook/pipeline/mining.py:179-181`). Purpose text with no recognised tag in front is trusted: `_read_creditor_id("UEBERWEISUNG CRED+DE00ZZZ00000000001")` returns the ID (run on a scratch copy). `raw_memo` is whatever the ledger narration holds (`src/autobook/book/reader.py:837`), and ch.5 already says a tag split by a space is not recognised. The issue's thread proposed the "purpose field" wording, but the brief should not copy it unchecked. Suggested wording: "text after an `SVWZ+`, `ABWA+` or `ABWE+` tag cannot substitute an ID; any other text can, including `EREF+` and untagged text".
- [x] **The invariant promises more than criterion (4) and the scope deliver.** The invariant says an ID is accepted "only when the memo holds exactly that ID" and is never built "out of other characters or neighbouring text". The planned fix breaks this in two cases:
- [x] **The doc and message list misses the rules-file side of item 4.** The notes say item 4 tightens the rules file, so a German ID of another length now refuses the whole file at load. But the Scope lists only ch.5 `:1562-1582` and `:1911-1912` plus the threat model, limits production edits to `mining.py`, and says `rules.py` needs none. Two places would then be incomplete:
- [x] C1 Spec — Confirm prior art on the rules and documentation paths before sign-off to catch duplicate work or a prior rejection. The acceptance criteria are testable, and Plan records a merged and closed PR search by path for the two mining files. The supplied target has a single synthetic base commit (`brief.md:18`, `brief.md:38`, `src/autobook/pipeline/rules.py:439`, `tests/test_rules.py:926`, `docs/design/architecture/05-building-block-view.md:1610`, `.oss-scanner/threat_model.md:389`).
- [x] T5 Judgment — Decide whether the stricter seed minimum has an acceptable held-out coverage and precision trade-off on attended real-history evidence. The synthetic cases establish the six-booking boundary, while the prior R1 figures were measured before it was enforced per token (`src/autobook/pipeline/mining.py:537`, `tests/test_mining.py:621`, `brief.md:44`).
- [x] `src/autobook/pipeline/rules.py:441`: the brief's sign-off note says a rules file with a German ID of another length is refused and "the message says why". No command shows that message. `autobook rules accept` replaces it with "the rules file is not valid (RulesError); nothing was changed" (`src/autobook/pipeline/rule_accept.py:774`), and `trial mine` with a similar fixed text (`src/autobook/pipeline/trial.py:1440`). Reproduced through `cli.main` for `rules accept`; read in the source for `trial mine`. **Concrete case:** the old miner turns 7 rows of `STROM CRED+DE00ZZZ00000000001 RECHNUNG` into a tier-1 candidate `DE00ZZZ00000000001RECHNUNG`, and the old loader accepts a rule with that ID. After this patch that rule makes the whole file refuse, with no hint of which rule or why. Hiding the text is deliberate (ch.5, `docs/design/architecture/05-building-block-view.md:1810`), so the choice is the human's: accept it, mention it in the release notes or PR text, or open an issue for a safe hint such as the rule's position.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 3 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_191): mining — pin tier-4 condition (iii), seed destination is the query's candidate, with a test (`mining.py:548`)
- Follow-up (issue_191): threat model — note the known limits of the creditor-ID length check (non-DE trailing text glued in; short DE ID + text reaching 18)
- Follow-up (issue_191): rules — refuse creditor IDs supplied via EREF+ / untagged text; name the ambiguity-flag consequence (`threat_model.md:396-398`)
- Follow-up (issue_191): rules accept / trial mine — safe hint (e.g. rule position) for which rule made the rules file invalid (`rule_accept.py:774`, `trial.py:1440`)
