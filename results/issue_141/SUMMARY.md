# Result — issue 141 / sepa-split-tags-and-ampersand-names

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Two token defects, both observed on `origin/main` 1092d7f.
  (1) On a source account mapped to the `sepa` profile, a SEPA tag of the full set whose
  characters are split by a line break is not recognised. Such a split is the physical
  wrap of MT940 field 86 or of a producer's line joining, and the OFX parser carries it
  into the `MEMO` byte for byte (ch.5 "As built (#160)"). The tag's value is not removed,
  and the tag does not end the previous tag's value. Examples:
  `SVWZ+BEISPIELMARKT\nIBA\nN+DE00ZZZ000` → `BEISPIELMARKT IBA N+DE00ZZZ000` (the IBAN
  value is in the token, which ch.8 §8.5 forbids: "IBANs cannot be passed to [the model
  adapter]");
  `SVWZ+BEISPIELMARKT IBAN\n+DE00ZZZ000` → `BEISPIELMARKT IBAN +DE00ZZZ000`;
  `SVWZ+BEISPIELMARKT IB\r\nAN+DE00ZZZ000` → `BEISPIELMARKT IB AN+DE00ZZZ000`;
  `SV\nWZ+BEISPIELMARKT` → `SV WZ+BEISPIELMARKT`;
  `EREF+ZZZ0815 SV\nWZ+BEISPIELMARKT` → `` (empty: the dropped `EREF+` value runs past
  the unrecognised `SVWZ+` to the end, so the merchant is lost).
  (2) Under the `default` profile, which every profile extends, a merchant name made of
  digits joined by `&` is erased: `1&1 TELECOM` → `TELECOM`. The digit-run rule
  (`default.toml:44`) treats `&` as a word boundary and removes each `1`. Rule 9
  (`default.toml:50`) then removes the orphaned `&`.
- Success criterion: All of the following hold in `tests/test_normaliser.py`. Each
  new case is red on `origin/main` and green with the fix (C4-verify).
  (1) With the package `sepa` profile on a `sepa`-mapped account, line breaks can split
  any tag of the full set (`EREF+` `KREF+` `MREF+` `CRED+` `DEBT+` `COAM+` `OAMT+`
  `SVWZ+` `ABWA+` `ABWE+` `IBAN+` `BIC+` `BREF+` `RREF+` `PURP+`) at any position,
  including between the letters and the `+`. "Line breaks" means `\n`, `\r\n` or `\r`,
  one or more, with no other characters between the tag's characters. Such a memo gives
  the same token as the same memo with that tag unsplit. Concretely:
  (1a) a new parametrised test covers the whole matrix: line break
  B ∈ {`\n`, `\r\n`, `\r`, `\n\n`} × split position k ∈ {1, 2, 3, 4}. That is 16 cases.
  k is the number of the tag's letters before the break. k = 4 on a four-letter tag
  means the break is right before the `+`. For the 3-letter `BIC+`, k is clamped to 3.
  Each case builds the `_all_tags(SEPA_TAGS, " ")` memo with every tag split by B at
  k, values unsplit. It applies the assertions of
  `test_no_sepa_tag_and_no_dropped_value_survives`: no tag, no dropped value, only kept
  values are left. It also asserts that the token equals the token of the same memo
  unsplit. All 16 are red on `origin/main`, because every memo carries all 15 split
  tags.
  (1b) new rows of `test_sepa_memos_give_the_expected_token` pass:
  `SVWZ+BEISPIELMARKT\nIBA\nN+DE00ZZZ000` → `BEISPIELMARKT`;
  `SVWZ+BEISPIELMARKT IBAN\n+DE00ZZZ000` → `BEISPIELMARKT`;
  `SVWZ+BEISPIELMARKT IB\r\nAN+DE00ZZZ000` → `BEISPIELMARKT`;
  `SVWZ+BEISPIELMARKT IB\rAN+DE00ZZZ000` → `BEISPIELMARKT`;
  `SVWZ+BEISPIELMARKT IB\n\nAN+DE00ZZZ000` → `BEISPIELMARKT`;
  `EREF+ZZZ0815 SV\nWZ+BEISPIELMARKT` → `BEISPIELMARKT`.
  (1c) guards, already green today, that must stay green: a line break inside a *value*
  is still a word separator and does not end it:
  `SVWZ+BEISPIELMARKT FILIALE\nNORD` → `BEISPIELMARKT FILIALE NORD`;
  `SVWZ+BEISPIELMARKT FILIALE\r\nNORD` → `BEISPIELMARKT FILIALE NORD`.
  (2) With package profiles only (an unmapped account, so `default`), these give the
  expected token:
  `1&1 TELECOM` → `1&1 TELECOM` (red today);
  `H&M 4711` → `H&M`.
  The following are guards, already green today, and must stay green: digit runs joined
  by other punctuation are still removed. `BEISPIELMARKT *4711` → `BEISPIELMARKT`;
  `BEISPIELMARKT 0815/4711` → `BEISPIELMARKT`; `BEISPIELMARKT (4711)` → `BEISPIELMARKT`;
  `MIETE 03/2025` → `MIETE`; `BEISPIELMARKT 4711-0815` → `BEISPIELMARKT`.
  (3) Every test already in `tests/test_normaliser.py` still passes. That includes the
  glued-export cases (`EREF+NOTPROVIDEDSVWZ+BEISPIELMARKT` → `BEISPIELMARKT`, the
  `[glued]` parameter) and the synthetic-corpus test for seeds 0–2.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: (1) Make the package `sepa` profile recognise a tag of the full set split by
  line breaks, in both roles, per invariant (1). Keep finding a tag with no word boundary
  in front (glued exports, `sepa.toml:9-11`).
  (2) Make the package `default` profile keep a merchant name of digits joined by `&`
  (`1&1`), per invariant (2), while every guard in criterion (2) stays as it is.
  `Normaliser.version` must change as a consequence. A profile change does this by
  itself: the digest covers every effective pattern (`normaliser.py:350-372`).
  **Production changes are limited to `src/autobook/pipeline/profiles/sepa.toml` and
  `src/autobook/pipeline/profiles/default.toml`.** Do not change `normaliser.py` or
  `NORMALISER_VERSION`. `tests/test_normaliser.py:136` asserts
  `NORMALISER_VERSION == 1`, and criterion (3) keeps every existing test as it is. If
  the fix cannot be made in the profiles alone, stop and report it; do not edit
  existing assertions.
  Docs: update the `sepa.toml` header comments, the `default.toml` comment on the changed
  rule, and ch.5 §5.2's `default` and `sepa` bullets so they describe the new behaviour.
  In ch.5 §5.2, next to the "Known limit, on purpose" paragraph
  (`05-building-block-view.md:605-609`), record the remaining limits as **current**
  behaviour (not "on purpose"):
  (a) a tag the producer split with a space or another non-line-break character
  (`IBA N+`) is not recognised, so the producer must keep such a tag whole;
  (b) because a tag is found with no word boundary in front, a word ending in a tag's
  letters followed by `+` is read as that tag (`ARABIC+` → `ARA`). Because line breaks
  may now split a tag, the same misreading also happens across a wrapped value. A value
  line that ends in a tag's leading letters (`…IB`, `…SV`), followed by a line that
  starts with the rest of the tag and `+` (`AN+`, `WZ+`), is read as that tag and ends
  the value. This matching problem is open, tracked in Ralphovi/autobook#183 (cite it in
  the doc), and is to be solved by a different approach, not by anchoring tags;
  (c) a numeric name joined by punctuation other than `&` (`24/7`), or by `&` with
  spaces around it (`1 & 1`), is still erased. Conversely, digits joined by `&` cannot
  be told apart from a reference pair. `BEISPIELMARKT 4711&0815` → `BEISPIELMARKT` on
  `origin/main` becomes `BEISPIELMARKT 4711&0815` under every profile. Record this as
  the cost of keeping `1&1`.
  / out of scope: any code or profile change for (b), the mid-word match. Per the human
  at Plan, it will be solved differently, in Ralphovi/autobook#183. Anchoring tags to whitespace was tried at Plan
  and fails the existing `[glued]` test, so it is excluded. Also out of scope:
  unfolding/rejoining line breaks inside values (option B); removing digit runs only when
  whitespace-delimited, or any other change that lets the guard memos of criterion (2)
  into a token; numeric names other than `&`-joined ones (`24/7`); the other `default`
  rules (1–7, 9); the "only five tags are boundaries" remark in the issue (already fixed
  on main, see Prior-art); the OFX parser (`statement_source.py`), which must keep
  reading `MEMO` byte for byte; producer-side (driver / ofxstatement) changes, which are
  not in this repo; any fixture taken from the external comment on the issue.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (264 of 355 failed), green with it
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

Review of Autobook #141 — recognize SEPA tags split by line breaks and preserve unspaced ampersand-joined numeric merchant names such as `1&1`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art for the changed test and architecture paths before sign-off — the spec is falsifiable and records merged and closed/rejected searches for both profiles, but names neither of these two paths, and the disposable target has one base commit and no remote (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:227`, `docs/design/architecture/05-building-block-view.md:585`). |
| C2 Reproduction (red pre-fix) | PASS | With only the production profiles stashed, 264 tests failed as expected, including `1&1 TELECOM` losing its name and a wrapped `IBAN+` leaving its synthetic value in the token (`tests/test_normaliser.py:183`, `tests/test_normaliser.py:334`, `gate-logs/C4-verify.log:8669`). |
| C3 Change | PASS | The patch stays within the approved profile, test, and living-doc scope, so glued exports still work and the broader mid-word matching decision remains in #183 (`tests/test_normaliser.py:205`, `docs/design/architecture/05-building-block-view.md:627`, `brief.md:116`). |
| C4 Verification (red→green) | PASS | Restoring the two profiles took the same 355-test suite from 264 failures to 355 passes. Local docs and spell checks passed, and the frozen logs show 1,796 CI tests passed and 1,816 container tests collected (`gate-logs/C4-verify.log:16`, `gate-logs/C4-verify.log:8669`, `gate-logs/C4-ci.log:89`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The rules address the missed tag and digit boundary directly, with no capability guard or value unfolding. An independent 18,360-case check passed for glued fields with mixed line breaks, including retained values after dropped fields and removed references after kept fields (`src/autobook/pipeline/profiles/sepa.toml:27`, `src/autobook/pipeline/profiles/sepa.toml:51`, `src/autobook/pipeline/profiles/default.toml:46`). |
| T1 Structure | N/A | This is a package-data behavior change with no new component, dependency, or API boundary to assess (`docs/design/architecture/05-building-block-view.md:31`, `brief.md:100`). |
| T2 Shape | PASS | The two existing profile rules still use the same validated loader, the IBAN samples are synthetic, and the threat-model gate found no security-relevant path touched (`src/autobook/pipeline/normaliser.py:250`, `tests/test_normaliser.py:3`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | With the same interpreter and account mapping, the effective version changed from `1-c4a52b58f22a` to `1-4b219015ddae`, so an existing backtest does not silently qualify the new tokens (`src/autobook/pipeline/normaliser.py:350`, `docs/design/architecture/05-building-block-view.md:685`). |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution gate deferred by design and runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a negative guard for spaces inside apparent tags — all 355 tests passed with the tag gap broadened to `\s*`, which changed `SVWZ+MUSTER BIC + BAECKEREI` from `MUSTER BIC BAECKEREI` to `MUSTER` (`tests/test_normaliser.py:333`, `src/autobook/pipeline/profiles/sepa.toml:31`, `docs/design/architecture/05-building-block-view.md:623`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that keeping `1&1` is worth retaining reference pairs such as `4711&0815` under every package profile and that the wider wrapped-text ambiguity can wait for #183. Revalidate the intended local corpus before booking with the new global version (`docs/design/architecture/05-building-block-view.md:627`, `docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`). |

The local full nox run lacked offline dependencies, and Docker socket access was denied. The frozen CI log records successful formatting, lint, typing, tests, licence, spell, and docs sessions (`gate-logs/C4-ci.log:119`). It records one expected GnuCash skip and 15 deselections (`gate-logs/C4-ci.log:87`). The separate container log establishes collection, not execution of live tests (`gate-logs/C4-testenv-collect.log:41`). No external service or real data was required for the focused red→green rerun.

The patched target retains `MUSTER BIC BAECKEREI` in the space-split probe. A companion boundary check can keep `EREF+ZZZ0815 SV WZ+BEISPIELMARKT` empty while its newline-split counterpart returns `BEISPIELMARKT`. Both outcomes were checked against the patched loader (`src/autobook/pipeline/profiles/sepa.toml:37`, `tests/test_normaliser.py:339`).

For rollout, run `python -m autobook.pipeline.trial backtest --corpus CORPUS --out REPORT --max-distance DISTANCE --min-margin MARGIN --normaliser-dir CONFIG` locally with the intended corpus, configuration, and current thresholds. Compare coverage and precision for novel memos with the accepted baseline. The report contains counts and rates, not transaction text (`src/autobook/pipeline/trial.py:7`, `src/autobook/pipeline/trial.py:13`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 141 / sepa-split-tags-and-ampersand-names (iteration 3)

**Verdict: I tried to refute the fix and could not.** No NEEDS-HUMAN findings come from this pass. Every attack is listed below so the human can see what was tried.

## The evidence (red→green)

- **I re-ran the green run.** `PYTHONPATH=src pytest tests/test_normaliser.py` at `$PDCA_TARGET` gives **355 passed**. The red run in `gate-logs/C4-verify.log` gives **264 of 355 failed** with the production hunks reverted. I recounted what should fail from the diff:
  - matrix: 16
  - split kept tag after a dropped value: 4×16 = 64
  - split dropped tag after a kept value: 11×16 = 176
  - new SEPA rows: 7
  - `1&1 TELECOM`: 1

  That totals 264. The 91 passing are the 83 existing tests plus the 8 guards that are green on main (2 line-break-in-value rows and 6 `default` guards). This matches exactly, so no test is green for a hidden reason.
- **The production path is exercised.** Every new test goes through `normaliser.load(tmp_path)` with the package profiles (`src/autobook/pipeline/normaliser.py:105-117`, `:255-263`). None of them re-implements the rules.
- **Tautology check.** `tests/test_normaliser.py:231` asserts `not any(tag in split …)` before it normalises, so a `replace` that silently did nothing cannot pass. It also asserts the full drop/keep checks, not only split == whole.
- **Mutation coverage (the gaps from iterations 1–2).** Three kinds of mutation are each caught by at least one parametrised case, per tag and per split position:
  - one tag's head turned back into a contiguous match in the drop rule (`sepa.toml:27-33`), caught by `:272`;
  - the same in the kept rule (`sepa.toml:51-54`), caught by the matrix at `:231`;
  - one kept tag's split position removed from the lookahead (`sepa.toml:37-44`), caught by `:251`, with k=4 covering the break right before the `+`.

  One part of the lookahead is not tested: the split dropped-tag alternatives (`sepa.toml:37-44`). No test can see that role in the token. A dropped value that misses a split dropped tag runs on into that tag's value, which is removed anyway, so the token is the same. This is a property of the design, not a missing test.

## The fix — inputs I tried to break it with

- **`sepa.toml:27-54`, split shapes.** All of these give the intended token:
  - a break at every position, including the 3-letter `BIC`;
  - `S\nV\r\nW\rZ\n+`, mixed breaks;
  - `\r\r\r\r` before a kept tag;
  - a break right after `+` (`IBAN+\n…`);
  - glued plus split (`EREF+NOTPROVIDEDSV\nWZ+…`, `EREF+NOTPROVIDEDIB\nAN+…`);
  - a split `IBAN+` after `ABWE+`, which leaves `MUSTER GMBH`;
  - a split `CRED+` after a kept value.
- **Performance.** I tried 20 000 repetitions of `AB\n` after `SVWZ+` and of `E\nR\nE\n` after `EREF+`. Each finishes in about 0.01 s. `[\r\n]*` sits between literal letters, so there are no overlapping quantifiers and no catastrophic backtracking.
- **`(?x)` side effects.** No literal space or `#` is meant inside either pattern. `[\r\n]` are regex escapes inside a TOML literal string. Inline flags come first, and `'''(?sx)` has no leading newline. The pattern compiles under `re.IGNORECASE` (`normaliser.py:263`), and the C4-ci lint/types/docs gates are green.
- **Line breaks outside `\n`, `\r\n`, `\r`.** These are still not recognised as splits: ` `, `\x85` and `\x0b` give `BEISPIELMARKT I BAN+DE00ZZZ000`. So is a space next to the break (`IB \nAN+`), which leaves the IBAN in the token. This is outside the brief's definition of a line break and is recorded as current limit (a) (`05-building-block-view.md:623-626`). I don't count it as a refutation.
- **Wrapped-value misreads.** `SVWZ+FIRMA SUPERB\nIC+X` gives `FIRMA SUPER`. This is the wider mid-word surface the brief accepted, and it is recorded in limit (b), citing #183 (`05-building-block-view.md:627-634`). It is not a refutation.
- **`default.toml:46`, `(?<!\d&)\b\d+\b(?!&\d)`.** All of these behave as designed:
  - `1&1`, `FOO 1&1`, `12&34&56` and `100&1` are kept;
  - `H&1`, `1&A`, `&1`, `1&&1` and `1 & 1` behave as they do on main;
  - `24/7` is still erased (limit c);
  - `KARTE 1234&5678` gives `` and `REF 12&34` gives ``. Rules 2 and 3 run first, and the space they leave defeats the `\d&` lookbehind, so a card or reference number does not leak through `&`;
  - `\b` stops a match from starting inside a digit run, so the lookarounds cannot keep only part of a run.
- **Leftover punctuation (minor, not a defect).** `1&1/4711` → `1&1/` and `4711/1&1` → `/1&1`. The leftover `/` stays because rule 9 (`default.toml:52`) removes only whitespace-delimited fragments. The token is stable (the reference digits are gone), and on main this memo gave ``, which lost the name. Cosmetic only, so not a NEEDS-HUMAN item.
- **`&amp;` entity.** `statement_source.py:185-188` decodes `&amp;` before the memo reaches the normaliser, so `1&amp;1` cannot get around the `&` rule.

## The verdict — claims I checked for overreach

- **"`Normaliser.version` changes; no caller changes."** Confirmed. The digest hashes the pattern text (`normaliser.py:350-372`). No test or fixture pins a digest; the only pinned value is `NORMALISER_VERSION == 1`, which is unchanged. The cost is the backtest re-run and the `4711&0815` reference pairs that now reach tokens under every profile (`05-building-block-view.md:635-638`). Both are already flagged in the brief for confirmation at sign-off, so I don't raise them again.
- **Scope.** Only `sepa.toml`, `default.toml`, the ch.5 doc and `tests/test_normaliser.py` change. `normaliser.py`, `NORMALISER_VERSION` and the OFX parser are untouched, as the brief requires. Fixtures are synthetic (`DE00ZZZ…`, `BEISPIELMARKT`), so the rubric's *Privacy* (fixture) class is satisfied, and no new dependency is added.
- **Rubric classes touched.** I checked *Privacy* and *Abstention erosion*. The `&`-digit keep is narrowly scoped and backed by guards. The split-tag change only removes more text from the token, never less: no input I tried produced a token that keeps something main removed, apart from the accepted cases already listed above (the `&`-joined digit pairs and the wrapped-value misread). I found no new route for a raw IBAN to reach the token that main did not already have; limit (a) is a case main also leaks.

Attempted to refute: the red→green count, the production path, tautologies in the tests, one-tag/one-position mutation gaps, every split shape including mixed and doubled breaks, glued plus split, catastrophic backtracking, `(?x)` layout side effects, non-`\n` line separators, the `&` lookarounds with card and reference prefixes and entity decoding, and the version change. **Could not refute.**

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 141 / sepa-split-tags-and-ampersand-names

**Attacker-reachable inputs touched:** OFX memo text (threat model, *Where untrusted input enters* item 1: counterparty- and converter-controlled). It reaches the two package normaliser profiles this patch changes: `src/autobook/pipeline/profiles/sepa.toml:27-55` (dropped and kept tag rules) and `src/autobook/pipeline/profiles/default.toml:46` (digit-run rule 8). Nothing else is touched: no ledger write, admission, staging, adapter or paperless code. The normaliser is built but "Nothing runs the normaliser on admitted lines yet" (threat model line 63), and `model_adapter` is a stub, so a token defect cannot leave the machine today.

Rubric: `.oss-scanner/threat_model.md` (read), plus the rubric supplied with the task.

## Findings

No findings to report.

## What I checked

- **The redaction property this patch exists for: no IBAN or other dropped value in the token** (*What must hold*: nothing personal leaves the machine; ch.8 §8.5). The patch widens what counts as a tag and never narrows it, so it can only remove more text. I ran the patched profiles directly on synthetic memos, with the `re.IGNORECASE` compile the normaliser uses (`src/autobook/pipeline/normaliser.py:263`):
  - `SVWZ+X\nI\nB\nA\nN\n+DE00ZZZ000` → `X`
  - `SVWZ+X iban\n+DE00ZZZ000` → `X`
  - `ABWE+MUSTER IBA\r\rN+DE00ZZZ9 BIC+ZZZZDEFF` → `MUSTER`
  - `SVWZ+X EREF+ZZZ1\nSV\nWZ+Y IBAN+DE00ZZZ1` → `X Y`
  
  On `main` these leak the IBAN or a reference. With the patch they don't. One leak is left: `SVWZ+X IBAN \n+DE00ZZZ000` → `X IBAN +DE00ZZZ000`, where a space stands before the break. That is limit (a), which the brief puts out of scope and the patch writes into ch.5 (`docs/design/architecture/05-building-block-view.md:623-626`). The patch doesn't make it worse, so I don't raise it. The adapter allowlist (ch.8 §8.5) stays the guard for it.
- **A split kept-tag lookalike ending a dropped value early** (limit (b), widened across line breaks). For this to happen, the counterparty's own reference text must contain the tag's letters followed by `+`. If it does, only the counterparty's own reference text reaches the token, which is no worse than the glued case on `main` (`EREF+…SVWZ+`). It is tracked in Ralphovi/autobook#183 and the human ruled it out of scope, so it is settled.
- **Crash or hang reachable from a statement file (ReDoS).** The new patterns add `[\r\n]*` between tag letters, inside a lazy `.*?` plus lookahead. The repeated class `[\r\n]` and the letters are disjoint, so the pattern can't match the same text in more than one way, and backtracking stays linear. I timed adversarial memos through all the `default` and `sepa` rules (`scratch/redos.py`):
  - 20k newlines after `EREF+`
  - `(E + 200×\n)×200`
  - `E\nR\nE\n×5000`
  - `I\r\nB\r\nA\r\n×5000`
  - `IBAN+×5000`
  - `1&×20000`
  
  Each memo took 3–9 ms at 18k–45k characters, which is linear and in proportion to the input. No finding.
- **`default` rule 8, `(?<!\d&)\b\d+\b(?!&\d)`.** Digit runs joined by `&` now survive (`4711&0815`) under every profile, so the token can carry more digits. On a `sepa` account, IBAN, BIC and reference values are still dropped by rule 1 before rule 8 runs. On a `default` account, `main` never removed IBAN-shaped text anyway (ch.5 §5.2 says the guard is the adapter). The worst outcome is a poorer token, which is **Low** on the threat model's scale ("a poor normalised token that still falls through to review"). The brief records this cost as limit (c) and the patch documents it (`05-building-block-view.md:635-638`). Not raised.
- **Abstention erosion / version.** Changing the profiles changes `Normaliser.version` through the rule digest (`normaliser.py:350-372`, not edited), so old tokens can't be mixed with new ones without a version change. No threshold or tier ordering is touched.
- **Fixture privacy.** Every memo the tests add is synthetic: IBANs `DE00ZZZ…`, `BEISPIELMARKT`, `MUSTER…`, and the generic `1&1` / `H&M` shapes. No real statement text.
- **Test coverage of the attacker-reachable case.** The adversarial IBAN case is tested on the hostile path, not only the friendly one:
  - every split IBAN leak case is covered (`tests/test_normaliser.py` rows added at the `test_sepa_memos_give_the_expected_token` table);
  - each dropped tag is checked in isolation after a kept value (the new `test_a_split_dropped_tag_after_a_kept_value_drops_its_own_value`);
  - the full matrix of 4 break kinds × 4 positions is covered.
- **Gates.** C4-ci, C4-verify (red 264/355 without the fix, green with it) and C4-testenv-collect pass. T2 reports no security-relevant path touched, and I agree: the changes are profile data and docs only.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior art for the changed test and architecture paths before sign-off — the spec is falsifiable and records merged and closed/rejected searches for both profiles, but names neither of these two paths, and the disposable target has one base commit and no remote (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:227`, `docs/design/architecture/05-building-block-view.md:585`).
- [x] T5 Judgment — Add a negative guard for spaces inside apparent tags — all 355 tests passed with the tag gap broadened to `\s*`, which changed `SVWZ+MUSTER BIC + BAECKEREI` from `MUSTER BIC BAECKEREI` to `MUSTER` (`tests/test_normaliser.py:333`, `src/autobook/pipeline/profiles/sepa.toml:31`, `docs/design/architecture/05-building-block-view.md:623`).
- [x] Validation — fitness-to-purpose — Confirm that keeping `1&1` is worth retaining reference pairs such as `4711&0815` under every package profile and that the wider wrapped-text ambiguity can wait for #183. Revalidate the intended local corpus before booking with the new global version (`docs/design/architecture/05-building-block-view.md:627`, `docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`).
- [x] **The success criterion promises more than its tests check.** Criterion (1) says a split tag must be recognised "at any position, including between the letters and the `+`", for "`\n`, `\r\n` or `\r`, one or more". But the concrete checks don't cover that. (1a) is "a new parameter … split by a line break inside the tag": one parameter, one split point per tag, and in practice only `\n`. (1b) adds one `\r\n` row and nothing for a lone `\r`, a run of breaks (`IB\n\nAN+`), or a break right before the `+` on dropped tags other than `IBAN`. So C4-verify can pass on a regex that handles only a single `\n` at one position. Either narrow the criterion to what is tested, or ask for (1a) to cover every split position for each tag and every kind of line break, including `\r` and `\n\n`.
- [x] **The brief lets Do change the code, but that change would break criterion (3).** The scope says "If Do changes code instead, it must bump `NORMALISER_VERSION` per `normaliser.py:43-45`". The existing test at `tests/test_normaliser.py:136` asserts `normaliser.NORMALISER_VERSION == 1`, and criterion (3) requires every existing test to keep passing. So the code route always fails the gate unless Do also edits an existing assertion, which is review surface the brief doesn't mention. The brief's own Surfaces and Citations list only the profile files. Close the code route explicitly: limit production changes to `profiles/sepa.toml` and `profiles/default.toml`.
- [x] **Invariant (2) can't tell a name from a reference, and the issue asked for real data before a change.** The thread says about item 2: "Revisit if real data shows it." The brief changes `default`, which every account extends, and that changes `Normaliser.version` for all accounts. ch.5 `05-building-block-view.md:656-658` says that costs a backtest re-run. The brief cites no real memo as evidence. It only says the decision was made at Plan, and "Item 2b … is fixed narrowly." Separately, the rule "digits joined by `&` are part of the name" can't tell `1&1` apart from a reference or sequence pair like `4711&0815`, which would now reach the token for every account. None of the guards in criterion (2) uses `&`, so this widening is neither checked nor recorded as a limit in scope (c). Ask the human to confirm that a global version bump is acceptable with no real-data trigger, and add the `&`-joined pure-digit reference case to the recorded limits or the guards.
- [x] **Allowing line breaks inside tags widens the mid-word match the brief puts out of scope.** Tags are found "with no word boundary in front" (`sepa.toml:9-10`). Once breaks are allowed between a tag's letters, a value line ending in `…IB`, `…B` or `…SV` followed by a line starting `AN+`, `IC+` or `WZ+` will be read as a tag and will cut off the value. This is the same class of bug as 2a (#183), made worse by this change, but the brief's limit (b) only describes today's `ARABIC+` case. Nothing guards it: no test checks that an ordinary wrapped value still survives (for example `SVWZ+BEISPIELMARKT FILIALE\nNORD` → `BEISPIELMARKT FILIALE NORD`). Add a guard row like that, and mention the wider false-positive surface in limit (b).
- [x] **The PR closes #141 only if #183 exists, and I couldn't confirm it does.** The brief says #183 was "filed at Plan" so that `Fixes #141` can close #141 while item 2a stays open. Neither `notes.json` nor `sources/` shows #183, and no `dependency-state.json` was supplied. I could not confirm that the issue exists, so the human should check that Ralphovi/autobook#183 exists and covers 2a before sign-off.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C1 Spec — Confirm prior-art coverage for the changed test and design doc — the brief makes the fix falsifiable and records merged/closed searches for the profile paths, but does not show searches for those two paths and the target has no PR history (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:221`, `docs/design/architecture/05-building-block-view.md:585`).
- [x] `src/autobook/pipeline/profiles/default.toml:46` changes `default`, which every profile extends. That re-tokenises every source account, not only `sepa`-mapped ones, and per `docs/design/architecture/05-building-block-view.md:685-688` it forces a backtest re-run. No real-data trigger stands behind item 2b. The brief's Plan-review response (finding 3) says shipping 2b on the human's Plan decision "should be confirmed at sign-off". Nothing in `check-gates.json` covers it: no row is about a backtest. Please confirm at sign-off that a global token and version change is acceptable for `1&1`, given that `4711&0815` and `03&2025` now survive into tokens.
- [x] C1 Spec — Confirm prior-art coverage for the changed test and design-doc paths — the brief records the merged and closed/rejected search for the profiles, but the one-commit target has no remote or history to corroborate coverage for the supporting paths (`tests/test_normaliser.py:231`, `docs/design/architecture/05-building-block-view.md:585`).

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
- By / date: Eduard Ralph / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_141 follow-up: add a negative guard test — a SEPA tag split by a space (`BIC +`, `IBA N+`) must stay unrecognised; today a `\s*` loosening of the tag gap passes all 355 tests.
