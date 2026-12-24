# Result — issue 183 / sepa-profile-for-separated-fields

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: On an account mapped to `sepa`, a word that ends in a tag's letters and is followed by `+` is read as that tag: `SVWZ+ARABIC+ KAFFEE` → `ARA` (reproduced on 272265e). `BIC+` is found inside `ARABIC+`, and the rest of the value is dropped as a BIC. The match without a boundary is deliberate, because some exports glue their fields (`src/autobook/pipeline/profiles/sepa.toml:9-10`). But a user whose export separates its fields has no package profile that says so, and pays for a format they do not have. ch.5 records this as an open limit (`docs/design/architecture/05-building-block-view.md:703-710`).
- Success criterion: In `tests/test_normaliser.py`, with an account mapped to a new package profile `sepa-separated`:
  - (1) `SVWZ+ARABIC+ KAFFEE` → `ARABIC+ KAFFEE`. For every tag of the full set, a value word that ends in that tag's letters and is followed by `+` survives whole, after a kept tag.
  - (2) On memos whose fields are separated, it gives the same token as `sepa`: the `spaced`, `reversed`, `lower-case` and `one-tag-per-line` memos of `test_no_sepa_tag_and_no_dropped_value_survives` (`:202-211`), and the three split-tag matrices (`:227-287`: four line breaks, four split positions, every tag).
  - (3) A tag right after punctuation is still a tag: `SVWZ+BEISPIELMARKT/IBAN+DE00ZZZ00000000000000` leaves no part of the IBAN value.
  - (4) **An account mapped to it by mistake leaks no IBAN-shaped value of a glued `IBAN+` or `DEBT+`.** When the value of such a tag starts like an IBAN (two letters, then two digits), the tag and its whole value are removed, up to the next tag of the full set, glued or not, or the end, as `sepa` does. Spaces and line breaks may stand between the `+` and the value and anywhere inside the value; line breaks may split the tag. The tag that ends the value is then handled by its own role. Each of these gives the same token as `sepa`; `M` stands for `SVWZ+BEISPIELMARKT`, and the token is `BEISPIELMARKT` unless stated:
    - one tag: `M` + `IBAN+DE00ZZZ00000000000000`; `M` + `DEBT+DE77ZZZ00000004711`.
    - adjacent tags: `M` + `DEBT+DE77ZZZ00000004711IBAN+DE00ZZZ00000000000000`, and the two in the other order; `M` + `IBAN+DE00ZZZ00000000000000BIC+ZZZZDEFFXXX`; `M` + `IBAN+DE00ZZZ00000000000000SVWZ+MUSTER` → `BEISPIELMARKT MUSTER`.
    - wrapped or spaced (`\n` is a line break): `M` + `IBAN+\nDE00ZZZ00000000000000`, `IBAN+DE\n00ZZZ00000000000000`, `IBAN+ DE00ZZZ00000000000000`, `IBAN+DE00ZZZ0000\nABCD000000`, `IB\nAN+DE00ZZZ00000000000000`.
  - (5) `sepa` is unchanged. Every existing test stays green and unedited, including `[glued]` and `EREF+NOTPROVIDEDSVWZ+BEISPIELMARKT` → `BEISPIELMARKT`. A new pin records `sepa`'s remaining behaviour: `SVWZ+ARABIC+ KAFFEE` → `ARA`.
  - (6) An account with no mapping still uses `default`; the package maps no account.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Ship one more package profile, `src/autobook/pipeline/profiles/sepa-separated.toml`, that extends `default`, handles the same tag set with the same drop and keep roles as `sepa`, and finds a tag only where no letter or digit stands right before it, plus the protection of (4). A tag may still be split by line breaks. Production changes are limited to that new file and to a comment in `sepa.toml` pointing at it; `normaliser.py`, `NORMALISER_VERSION`, `default.toml` and `sepa.toml`'s patterns do not change. Docs, ch.5 *Normaliser* (`05-building-block-view.md:659-714`): three package profiles, when to choose which, and the rewritten limit at `:703-710`. The limit no longer says the problem is open. It says what stays: `sepa` still reads `ARABIC+` as a tag; under `sepa-separated` a glued field is not split, so its merchant can be lost (`EREF+NOTPROVIDEDSVWZ+BEISPIELMARKT` → empty) and a glued value stays in the token unless it follows `IBAN+` or `DEBT+` and starts like an IBAN, so a malformed account number can stay; a word that ends in `IBAN` or `DEBT`, followed by `+` and text that starts like an IBAN, is read as the tag; and under both, a word broken across lines right before a tag's letters (`ARA`, line break, `BIC+`) is still read as the tag. / out of scope: changing `sepa` or which profile any account uses; detecting glued fields from the memo or from the producer string; the miner's creditor-ID extractor, which finds tags the way `sepa` does whatever the profile (`src/autobook/pipeline/mining.py:113-149`, ch.5 `:1562-1565`); space-split tags (#190); near-duplicate words (#270).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (117 of 473 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #183, which adds an opt-in SEPA profile that preserves merchant text such as `ARABIC+` in exports with separated fields and strips IBAN-shaped values from glued `IBAN+` or `DEBT+` fields.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The account mapping gives the user control over field boundaries, with measurable criteria for merchant preservation, wrapped redaction and legacy routing. `brief.md:14` `docs/design/architecture/05-building-block-view.md:702` |
| C2 Reproduction (red pre-fix) | PASS | I reproduced `ARA` for `SVWZ+ARABIC+ KAFFEE` and 117 missing-profile failures with the production hunks stashed. The two legacy controls passed. `tests/test_normaliser.py:361` `tests/test_normaliser.py:367` `gate-logs/C4-verify.log:7319` |
| C3 Change | PASS | The opt-in profile loads through the existing account configuration and lets users select the format per export. The verified patch scope is profile data, architecture guidance and normaliser tests. `src/autobook/pipeline/normaliser.py:120` `src/autobook/pipeline/profiles/sepa.toml:6` `tests/test_normaliser.py:379` |
| C4 Verification (red→green) | PASS | The independent run went from 117 failures to 473 passes. Frozen logs show 3,144 full-suite passes, successful CI sessions and 3,156 container-collected tests. `gate-logs/C4-verify.log:7321` `gate-logs/C4-ci.log:116` `gate-logs/C4-ci.log:146` `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The account selects the field boundary that prevents the tag-suffix misread. Reintroducing legacy boundaries or weakening the IBAN-shaped field rule made the corresponding behavior tests fail. `src/autobook/pipeline/profiles/sepa-separated.toml:24` `src/autobook/pipeline/profiles/sepa-separated.toml:47` `tests/test_normaliser.py:395` `tests/test_normaliser.py:497` |
| T1 Structure | PASS | The existing TOML profile mechanism carries the format distinction and shares the default cleanup rules, keeping the per-account behavior within the normaliser's established configuration boundary. `src/autobook/pipeline/normaliser.py:128` `src/autobook/pipeline/profiles/sepa-separated.toml:15` |
| T2 Shape | PASS | Synthetic tests exercise tag boundaries, wrapped values, and the role of the next field, including privacy-sensitive drops. The configured threat-model path scan passed and the independent patch secret scan found no leaks. `tests/test_normaliser.py:453` `tests/test_normaliser.py:506` `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The patched loader preserved tokens and profile routing for 12 legacy account/memo pairs, and the opt-in account retained `ARABIC+ KAFFEE`. The package addition changed the global version as designed. `src/autobook/pipeline/normaliser.py:105` `src/autobook/pipeline/normaliser.py:350` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm whether the prior-art search covers all affected paths, including the architecture chapter and normaliser tests — the brief records merged and closed work for `profiles/` and `normaliser.py`, while the supplied target contains a single snapshot commit. `brief.md:36` `docs/design/architecture/05-building-block-view.md:691` `tests/test_normaliser.py:367` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the intended exports separate their fields and accept the documented wrong-mapping limits after a backtest with the new global version — synthetic cases establish rule behavior while sign-off depends on the user's actual exports and classification results. `docs/design/architecture/05-building-block-view.md:702` `docs/design/architecture/05-building-block-view.md:722` `docs/design/architecture/05-building-block-view.md:783` |

### Verification details

- The red leg ran with the production hunks stashed and the added tests present. Stash pop restored the patch, and a reverse apply check confirmed that the supplied diff matched the restored tree.
- The legacy-pattern substitution failed all 45 suffix-preservation cases. Removing the IBAN-shaped field rule failed all 14 targeted redaction cases. Limiting it to one unbroken alphanumeric run failed 10 of those 14, including adjacent fields and whitespace after the plus. `tests/test_normaliser.py:393` `tests/test_normaliser.py:477`
- The local Nox run passed spelling and documentation. Dependency installation was unavailable for formatting, lint, type, test and licence sessions. Docker socket access was denied. The corresponding frozen logs record successful host sessions and collection. Those host results support C4. `gate-logs/C4-ci.log:146` `gate-logs/C4-testenv-collect.log:41`

### Fitness-to-purpose sign-off

Inspect representative original memos locally for the accounts that would opt in. Check that the exporter places a separator before tags, and compare the retained merchant text and redacted fields with the synthetic behavior exercised at Check. Use the existing `sepa` mapping for accounts whose exports glue tags or whose format is unknown. Then run the rolling-origin backtest with the installed patched build, the intended account mapping, the local corpus and chart of accounts, and the existing thresholds. Review coverage and precision against the prior report and record whether they are acceptable for the new version. `docs/design/architecture/05-building-block-view.md:702` `docs/design/architecture/05-building-block-view.md:783` `src/autobook/pipeline/trial.py:881`

```bash
autobook trial backtest --corpus "$CORPUS_JSON" --coa "$COA_JSON" \
  --normaliser-dir "$NORMALISER_DIR" --out "$REPORT_JSON" \
  --max-distance "$MAX_DISTANCE" --min-margin "$MIN_MARGIN"
```

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 183, sepa-profile-for-separated-fields

**Verdict: could not refute.** I tried to break the evidence, the boundary rule, the IBAN rule and the docs. No finding needs a human or a rebuild. All runs used a copy of `$PDCA_TARGET` in my scratch directory.

## Refutation attempts that failed

- **Red→green, reproduced.** `tests/test_normaliser.py` gives 473 passed with the patch, and 117 failed / 356 passed with `src/autobook/pipeline/profiles/sepa-separated.toml` removed. That matches `gate-logs/C4-verify.log`. The tests go through the production `normaliser.load` and `normalise`, with no mocks or copied patterns (`tests/test_normaliser.py:379`).
- **"Red only because the file is missing."** True of the C4 red leg: every failure there is "not a profile". So I mutated the patterns instead, and the tests do catch the behaviour:
  - `sepa.toml`'s patterns in the new file: 51 fail, 45 of them criterion (1).
  - Rule 1 (`sepa-separated.toml:24`) removed: 21 fail, including all 14 cases at `tests/test_normaliser.py:497`.
  - Rule 1 limited to one unbroken run of letters and digits: 17 fail, including every adjacent case and every break-or-space-after-`+` case the brief names.
  - Boundary removed from the dropped tag, from the lookahead, or from the kept tag: 34, 16 and 12 fail, so each of the three places is covered.
  - Boundary made ASCII-only: 15 fail. Boundary replaced by `\b`: 1 fails (the `_` case).
- **Fuzzing against `sepa`.** On 40,000 random separated memos (1 to 8 tags; space, line break, `/` or `; ` between fields; some tags split by a break) the two profiles gave the same token every time. The same fields glued after a kept value left no `DE00` or `DE77` start of an IBAN-shaped value in any token.
- **Slow patterns.** Inputs of 100,000 to 200,000 characters (repeated `IBAN+DE00`, long runs of breaks or spaces) finished in 0.03 s or less, like `sepa`.
- **Scope.** The patch leaves `normaliser.py`, `default.toml` and `sepa.toml`'s patterns alone; `sepa.toml` gains only a comment (`src/autobook/pipeline/profiles/sepa.toml:6-7`).

## Observations, no action requested

- `src/autobook/pipeline/profiles/sepa-separated.toml:29`: on a wrongly mapped account, a **well-formed** IBAN also stays if anything but white space stands between the `+` and the value. `SVWZ+BEISPIELMARKTIBAN+/DE00ZZZ00000000000000` gives `BEISPIELMARKTIBAN+/DE00ZZZ00000000000000`; `sepa` gives `BEISPIELMARKT`. `:`, a zero-width space and `DE-00…` do the same. Criterion (4) allows only spaces and line breaks there, and the limit at `docs/design/architecture/05-building-block-view.md:722-726` covers it ("starts like an IBAN"). But its example, "so a malformed account number can stay", and the brief's sign-off note both read narrower than the real leftover. Worth knowing when accepting that risk.
- `src/autobook/pipeline/profiles/sepa-separated.toml:50`: a decomposed accent counts as a boundary, because a combining mark is not a letter to the pattern. `SVWZ+CAFÉBIC+ KAFFEE` keeps the whole word when `É` is one character, but gives `CAFÉ` when it is `E` plus U+0301. The result is the same as `sepa`'s, so nothing gets worse, and I have no evidence that a bank export sends such text.

## Gate verdicts

- I found no unwarranted claim in `check-gates.json`. The C4-verify row proves only that the profile was missing before the fix; the mutations above supply the rest. I did not re-run `nox -s gate`; its log (`gate-logs/C4-ci.log`) shows format, lint and types passing and 3144 tests passed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable input touched: the OFX memo text (counterparty-controlled), read by the new `sepa-separated` normaliser profile, whose token is what later reaches rules, kNN and (not yet built) the model adapter.

No finding that needs the builder or a human. The observations below are Low and need no action for this diff.

- **Low (needs a mapping the user got wrong), `src/autobook/pipeline/profiles/sepa-separated.toml:29`.** The counterparty controls the account number, and the export's format decides what surrounds it. On an account mapped to `sepa-separated` whose export glues fields, a well-formed synthetic IBAN stays whole in the token if anything but white space sits between `+` and its start, or inside its first four characters. `SVWZ+BEISPIELMARKTIBAN+:DE00ZZZ00000000000000`, the same with `IBAN+/`, with a zero-width space after `+`, or with `DE-00…` all keep the value; `sepa` removes it for each. This is inside the brief's criterion (4) (IBAN-shaped values only) and the limit written at `docs/design/architecture/05-building-block-view.md:722-725`. That text's example, "a malformed account number", is a little narrower than the behaviour, because a valid IBAN with a stray separator stays too. I have no evidence that any export writes these forms.
- **Low (token quality), `src/autobook/pipeline/profiles/sepa-separated.toml:50,59,74`.** A combining mark is neither a letter nor a digit, so a decomposed (NFD) word still reads as a tag: `SVWZ+CAFE` + U+0301 + `BIC+ KAFFEE` gives `CAFÉ`. That is the same truncation `sepa` produces, it leaks nothing, and the row falls through to review. The tests cover only the precomposed `MÜ`.

What I checked, by running the patched normaliser on synthetic memos:
- **Resource use:** 80,000-character adversarial memos (repeated `IBAN+` prefixes, long space and line-break runs, partial tags) each took under 15 ms, in line with `sepa`. I saw no sign of super-linear backtracking.
- **IBAN removal:** `IBAN+` after a space, `_`, a no-break space or a glued dropped tag leaves no IBAN. A glued kept tag after the IBAN is still handled by its own role.
- **Counterparty-typed tag text:** `ARAIBAN+ ZZ12` in the purpose text shortens the token, as `sepa` does and as the patch documents.
- **Opt-in:** the package maps no account to the new profile, and `sepa`'s patterns are unchanged.
- **Tests:** they cover the attacker-reachable cases (glued and wrapped IBAN and DEBT values, split tags, punctuation before a tag), not only the friendly path.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm whether the prior-art search covers all affected paths, including the architecture chapter and normaliser tests — the brief records merged and closed work for `profiles/` and `normaliser.py`, while the supplied target contains a single snapshot commit. `brief.md:36` `docs/design/architecture/05-building-block-view.md:691` `tests/test_normaliser.py:367`
- [x] Validation — fitness-to-purpose — Confirm the intended exports separate their fields and accept the documented wrong-mapping limits after a backtest with the new global version — synthetic cases establish rule behavior while sign-off depends on the user's actual exports and classification results. `docs/design/architecture/05-building-block-view.md:702` `docs/design/architecture/05-building-block-view.md:722` `docs/design/architecture/05-building-block-view.md:783`
- [x] **Criterion (4) can pass while a full IBAN leaks between two glued tags.** A mistaken mapping is exactly the glued case, and `DEBT+…IBAN+…` sit next to each other there. "Letters and digits" (brief :18) runs into the next tag's letters: `SVWZ+BEISPIELMARKTDEBT+DE77ZZZ00000004711IBAN+DE00ZZZ00000000000000` gives `BEISPIELMARKT +DE00ZZZ00000000000000`. `sepa` gives `BEISPIELMARKT`. The value match eats `…4711IBAN`, so the second tag is no longer found. The two examples in (4) each have a single tag at the end of the memo, so neither catches this. Revise (4) so the shape-matched value stops before any following tag of the full set, and add this adjacent-tags memo (and `IBAN+…` followed by a glued `BIC+`/`SVWZ+`) to the required tests.
- [x] **The headline of (4), "leaks no account number", is false as specified.** The rule only covers a value "directly after the `+`" with an unbroken IBAN shape. Glued exports are the ones that wrap at a fixed width (`sepa.toml:12-14`: a line break may stand before the `+`, and lines are joined with a break). With the prototype under `sepa-separated`, while `sepa` gives `BEISPIELMARKT` for all of these:
- [x] **The falsifiability claim "each new test runs and fails" (brief :21) is wrong for two of the required tests.** (5)'s new pin (`sepa`: `SVWZ+ARABIC+ KAFFEE` → `ARA`) passes on 272265e; I confirmed that output. (6), an unmapped account using `default`, also holds on base and is already covered by `test_an_unmapped_account_uses_the_default_profile`. With the production hunks reverted, both stay green unless they also map an account to `sepa-separated`. Say which tests are expected red and mark (5) and (6) as pins that stay green, so C4-verify and Do don't treat them as a failed red or contort them to make them red.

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
- Follow-up (sign-off 183): docs(normaliser) — sepa-separated limit text at ch.5 :722-726 understates a wrong-mapping leak: a valid IBAN after a non-space separator (`IBAN+/DE00…`) also stays, not only a malformed one.
- Follow-up (sign-off 183): normaliser — treat combining marks (NFD) as part of a word in the sepa-separated tag boundary (`sepa-separated.toml:50,59,74`); same as `sepa` today, no leak.
