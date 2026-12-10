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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (88 of 179 failed), green with it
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

Review of issue #141 — recognize SEPA tags split by line breaks and preserve digit-only ampersand names such as `1&1` without changing how wrapped values are joined.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed test and design-doc paths — the brief records the merged and closed/rejected search for the profiles, but the one-commit target has no remote or history to corroborate coverage for the supporting paths (`tests/test_normaliser.py:231`, `docs/design/architecture/05-building-block-view.md:585`). |
| C2 Reproduction (red pre-fix) | PASS | With the original package profiles and current tests, 88 of 179 cases failed on assertions, reproducing both split-tag reference leakage and `1&1 TELECOM` becoming `TELECOM` (`tests/test_normaliser.py:183`, `tests/test_normaliser.py:311`). |
| C3 Change | PASS | Production changes stay in the two authorized profiles, preserve glued-export recognition, and leave the parser and version algorithm untouched. The mid-word issue stays in #183 (`src/autobook/pipeline/profiles/sepa.toml:9`, `src/autobook/pipeline/profiles/default.toml:46`, `docs/design/architecture/05-building-block-view.md:627`). |
| C4 Verification (red→green) | PASS | The independent run went from 88 assertion failures to 179 passes, including glued and synthetic-corpus guards. Frozen CI and container logs substantiate the broader runs not reproducible on this host (`tests/test_normaliser.py:156`, `tests/test_normaliser.py:206`, `gate-logs/C4-verify.log`, `gate-logs/C4-ci.log`, `gate-logs/C4-testenv-collect.log`). |
| C5 Causal adequacy | PASS | The fix addresses the two parsing causes directly, without a capability probe or value unfolding. An independent 18,360-case sweep with isolated tags and mixed line breaks confirmed that dropped values disappear and kept values survive (`src/autobook/pipeline/profiles/sepa.toml:27`, `src/autobook/pipeline/profiles/sepa.toml:51`, `src/autobook/pipeline/profiles/default.toml:46`). |
| T1 Structure | N/A | This is a behavioral profile change within the existing loader and inheritance model, with no structural change to adjudicate (`src/autobook/pipeline/normaliser.py:134`, `src/autobook/pipeline/profiles/sepa.toml:18`). |
| T2 Shape | PASS | The change removes the reproduced wrapped IBAN value using synthetic evidence and leaves the adapter boundary unchanged. The docs accurately distinguish this fix from the remaining non-line-break and mid-word limits (`tests/test_normaliser.py:311`, `docs/design/architecture/05-building-block-view.md:615`, `gate-logs/T2-threat-model.log`). |
| T3 Runtime | PASS | A local sweep over 4–256 KiB wrapped values completed with the expected token and approximately linear scaling, with no new I/O or runtime dependency (`src/autobook/pipeline/profiles/sepa.toml:29`, `src/autobook/pipeline/normaliser.py:110`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate found the PR description absent by design and owes the substantive audit at publish (`gate-logs/T4-contribution.log`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add an isolated split dropped-tag regression after a kept value — making `KREF` contiguous in both drop-pattern positions left all 179 tests green, yet a split `KREF+` then leaked its reference into the token when no preceding dropped field could swallow it (`tests/test_normaliser.py:231`, `src/autobook/pipeline/profiles/sepa.toml:29`, `src/autobook/pipeline/profiles/sepa.toml:37`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether preserving `1&1` is worth retaining numeric reference pairs across accounts — the effective version changed, so rerun the representative local backtest before relying on old classifier results (`docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`). |

Evidence notes

- The red leg used a clean snapshot of the supplied base with the exact patched test file. The green leg ran against the supplied patched target, which matched the bundle. The effective version changed from `1-6c90150551cc` to `1-91d08a9870af` with the same interpreter and package-only configuration.
- Local docs lint, link and ADR checks, spelling, and `git diff --check` passed. The local full nox run could not install tool and build packages, and the Docker socket was inaccessible. The frozen logs show all eight nox sessions completing, including 1,620 passing tests, and the container collecting 1,640 tests. Neither host limitation is a patch defect.
- The previous `ABWE+` coverage gap is closed. Removing its split-boundary recognition failed 12 cases. For the new coverage gap, the patched token for `SVWZ+BEISPIELMARKT K\nREF+ZZZKUNDENREF4711` was `BEISPIELMARKT`, but the two-position mutation returned `BEISPIELMARKT K REF+ZZZKUNDENREF4711`. The current all-tags fixture puts `KREF+` after another dropped field (`tests/test_normaliser.py:54`).
- The documented tradeoffs reproduced locally. Both package profiles retained `4711&0815`, and the SEPA profile still misread a tag-like suffix across a wrapped value. The latter is the accepted #183 deferral (`docs/design/architecture/05-building-block-view.md:627`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 141 / sepa-split-tags-and-ampersand-names

**Verdict: I tried to refute the fix and could not.** I found no NEEDS-HUMAN finding. The notes below are informational. None of them is a defect the builder needs to fix.

## How I checked

- **The red→green evidence holds.** I re-ran `tests/test_normaliser.py` on the patched target: 179 passed. `gate-logs/C4-verify.log` shows 88 of 179 red with the production hunks reverted. I recounted those 88 from the diff:
  - 1 `default` row (`1&1 TELECOM`, `tests/test_normaliser.py:183`)
  - 16 matrix cases (`tests/test_normaliser.py:231`)
  - 64 split-kept-tag cases (`tests/test_normaliser.py:251`)
  - 7 new SEPA rows

  The two (1c) guard rows and the six guard rows under `default` stay green on main, as the brief says they should. Every test calls `normaliser.load(dir)` with the package profiles, so they run the real production path. None of them re-implements the normaliser. `gate-logs/C4-ci.log` shows the full suite green: 1620 passed.
- **Mutation testing: the tests kill the mutants that matter.** I ran each mutant against a copy of the patch in my sandbox.
  - Removing split support from the lookahead for `ABWE+` fails 12 tests. This is the iteration-1 gap, now closed. Doing the same for `CRED+` fails 24.
  - Removing `[\r\n]*` before `+` in the lookahead fails 21.
  - Replacing `[\r\n]*` with `[\r\n]?` everywhere fails 43.
  - Dropping the lookbehind `(?<!\d&)` or the lookahead `(?!&\d)` from rule 8 fails 1 test each.
- **Edge inputs give the expected token.** I fed the patched profiles these memos:
  - Mixed breaks inside one tag (`C\rR\nE\r\nD\n\n+`) and a break before the `+` on a dropped tag (`IBAN\n+DE00ZZZ1 SVWZ+MARKT` → `MARKT`): both correct.
  - `EREF+ZZZ0815\nAB\nWE+MUSTER GMBH` → `MUSTER GMBH`: correct.
  - `1&1&1` stays whole; `1 & 1 TELECOM` → `TELECOM` and `24/7 SHOP` → `SHOP`, which matches documented limit (c).
  - `4711&0815` is kept, the documented cost of keeping `1&1`.
  - `ARABIC+` → `ARA` and `NEUES\nIB\nAN+X` → `NEUES` match documented limit (b), tracked in #183.
- **No catastrophic backtracking.** A memo with 100k line breaks behind a tag's first letter normalises in about 8 ms with the new `[\r\n]*` patterns (`src/autobook/pipeline/profiles/sepa.toml:27`).
- **The `&` fix reaches production memos.** The OFX parser decodes `&amp;` to `&` (`src/autobook/pipeline/statement_source.py:186-188`), so a real `1&amp;1` memo is handled by the new rule.

## Informational notes (no action needed)

- `src/autobook/pipeline/profiles/sepa.toml:37`: three mutants survive. Each removes split support for a *dropped* tag (`IBAN+`, `BIC+` or `PURP+`) from the lookahead only, and all 179 tests still pass. This is not a gap in the tests: the mutants are equivalent. When a split dropped tag follows a dropped value, the removed span is the same whether or not the lookahead stops there. When it follows a kept value, rule 1's split-aware head catches it. No test could tell these mutants apart from the fix.
- `src/autobook/pipeline/profiles/default.toml:46`: the tests pin only one side of the rule. A broader rule 8, `(?<!&)\b\d+\b(?!&)`, also passes all 179 tests. It keeps any run next to an `&`, digit or not, so `BEISPIELMARKT 4711&` would keep `4711&`. The shipped pattern is the narrower one the brief asks for and gives `A&1` → `A&`. A guard row such as `("BEISPIELMARKT 4711&", "BEISPIELMARKT")` would pin the "a digit on the other side" half of ch.5 (`docs/design/architecture/05-building-block-view.md:593`). The brief's guard list doesn't ask for it, so this is not a defect.
- `src/autobook/pipeline/profiles/sepa.toml:27`: limit (a) is documented as current behaviour (`docs/design/architecture/05-building-block-view.md:623`) but no test pins it. If every `[\r\n]*` became `\s*`, all 179 tests would still pass. The brief records it as a limit, not a requirement, so this is not a defect.
- Other line-break characters are not handled: `\x85`, ` ` and `\v` between a tag's characters leave the tag unrecognised. For example, `SVWZ+MARKT\x85IB\x85AN+DE00ZZZ1` keeps the IBAN value in the token. This is outside the brief's definition of a line break (`\n`, `\r\n`, `\r`), which ch.5 states at `docs/design/architecture/05-building-block-view.md:602`. MT940 and OFX producers are not known to emit these characters.
- Already true on main, not caused by this patch: `1&1-0815` → `1&1-`, while `1&1 0815` → `1&1`. A punctuation fragment glued to a word survives rule 9 (`default.toml:52`), just as `BEISPIELMARKT-0815` → `BEISPIELMARKT-` today. Outside this diff's scope.

I could not challenge any claim in `check-gates.json`. The C4-verify count of 88 is reproducible from the diff, and the ch.5 text matches what the patterns actually do.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 141 / sepa-split-tags-and-ampersand-names

**Attacker-reachable inputs this diff touches:** OFX `MEMO` text (threat model, *Where untrusted input enters* item 1: counterparty text, and the converter's line joining). It reaches the two package normaliser profiles this patch changes (`src/autobook/pipeline/profiles/sepa.toml:26-55`, `src/autobook/pipeline/profiles/default.toml:41-46`). The normaliser compiles each pattern with `re.IGNORECASE` and applies it with `rule.sub(" ", text)` (`src/autobook/pipeline/normaliser.py:111`, `:263`). Today the normaliser's output reaches nothing that ships: the threat model says "Nothing runs the normaliser on admitted lines yet", and the model adapter is a stub. Every effect below is therefore an effect on the designed redaction path (ch.8 §8.5), not on a live one.

## Findings

No finding at any severity. The patch narrows an existing privacy leak and does not open a new one. Here is what I checked:

- **IBAN leak across a wrapped tag (the security-relevant change). Fixed, and the test covers the attacker case.** On `main`, `SVWZ+X\nIBA\nN+DE00ZZZ000` put the IBAN value into the token, which ch.8 §8.5 forbids. The new dropped-tag pattern and its lookahead (`sepa.toml:26-43`) accept `[\r\n]*` between any two tag characters and before the `+`. Both alternation lists still match the brief: 11 dropped tags, and all 15 tags as boundaries. The new rows at `tests/test_normaliser.py` (patch hunk `@@ -241`) assert the IBAN-carrying memos give `BEISPIELMARKT` for `\n`, `\r\n`, `\r` and `\n\n`. The 16-case matrix and the kept-after-dropped matrix check that no dropped value survives. C4-verify shows these red without the fix (88 of 179) and green with it (`gate-logs/C4-verify.log`). So the leaky path is tested, not just the friendly one.
- **ReDoS / resource exhaustion from a crafted memo. No finding.** The new patterns contain nested `[\r\n]*` stars inside an alternation, inside the lookahead of a lazy `.*?`. Each star is followed by a fixed letter, so a failed attempt backtracks at most across one run of line breaks. I timed the package `default`+`sepa` rules, compiled as the normaliser compiles them, on synthetic adversarial memos of 10k and 40k characters: `EREF+` followed by only line breaks; `E` followed by 50 line breaks, repeated; tag prefixes split by line breaks with no `+`; `I`/`B` separated by 100 `\r\n` each, repeated; and `1&` repeated. Every run took ≤ 0.008 s and time grew linearly with length. The scratch script is `scratch/redos.py`.
- **Tag split by a character that is not a line break (`\t`, `\v`, U+0085, U+2028). Still leaks, but already documented.** `SVWZ+BEISPIELMARKT IBA N+DE00ZZZ000` still gives `BEISPIELMARKT IBA N+DE00ZZZ000`. The patch states this outright as current limit (a) in ch.5 §5.2 (patch hunk `05-building-block-view.md @@ -608`), and the brief scopes line breaks to `\n`/`\r\n`/`\r`. Line-break handling doesn't make this worse. Not a new finding. The design guard remains the adapter allowlist (ch.8 §8.5).
- **Counterparty-steered value truncation across a wrap (`…IB\nAN+`, `…SV\nWZ+`). Settled.** A counterparty can now end a kept value early by wrapping text so it reads as a split tag. That shrinks a token; it adds no personal data and moves no booking, since a poor token falls through to review (Low at most). The patch records it as current limit (b), and it is tracked in Ralphovi/autobook#183, which the brief settled at Plan. I don't raise it again, per the AGENTS.md deferral protocol.
- **`default.toml:46`, `(?<!\d&)\b\d+\b(?!&\d)`: digits joined by `&` now survive.** A memo such as `KTO 1234567890&0 MIETE` now keeps `1234567890&0` under every profile. On `main` the digit-run rule removed it. That adds a counterparty-written number to a token. It is the documented cost in limit (c) ("digits joined by `&` cannot be told apart from a pair of references"), and the brief records it for sign-off. On privacy it is no worse than what `default` already keeps (alphanumeric IBAN-shaped words survive by design, and the adapter allowlist is the guard). On abstention it makes tokens more distinct, which is not the "novel merchant looks familiar" direction. Nothing in the design rejects it: Low at most, and already recorded. Not raised.
- **Money, ledger writes, admission, idempotency, documents, boundary, licence. Not touched.** The patch changes two TOML profiles, a doc and a test file. It adds no import, no dependency and no I/O. Test memos are synthetic (`BEISPIELMARKT`, `DE00ZZZ…`, `ZZZ0815`); no real statement text was added. `Normaliser.version` changes through the profile digest, as the brief requires. That re-arms the version gate; it doesn't bypass it.
- **Gates.** `C4-ci` (`nox -s gate`), `C4-verify` and `C4-testenv-collect` pass in the frozen logs. `T2-threat-model` reports no security-relevant path touched. I agree: the normaliser profiles are not a component the threat model asks to update.

**Verdict:** the inputs are OFX memo text, reaching the `sepa` and `default` profiles. I checked IBAN redaction across wrapped tags, regex backtracking cost, other separator characters, wrap-induced truncation (#183) and `&`-joined digit survival. There is no new finding, and the one security-relevant behaviour (IBAN removal) is covered by red-then-green tests.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the changed test and design-doc paths — the brief records the merged and closed/rejected search for the profiles, but the one-commit target has no remote or history to corroborate coverage for the supporting paths (`tests/test_normaliser.py:231`, `docs/design/architecture/05-building-block-view.md:585`).
- [ ] T5 Judgment — Add an isolated split dropped-tag regression after a kept value — making `KREF` contiguous in both drop-pattern positions left all 179 tests green, yet a split `KREF+` then leaked its reference into the token when no preceding dropped field could swallow it (`tests/test_normaliser.py:231`, `src/autobook/pipeline/profiles/sepa.toml:29`, `src/autobook/pipeline/profiles/sepa.toml:37`).
- [ ] Validation — fitness-to-purpose — Decide whether preserving `1&1` is worth retaining numeric reference pairs across accounts — the effective version changed, so rerun the representative local backtest before relying on old classifier results (`docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`).
- [ ] **The success criterion promises more than its tests check.** Criterion (1) says a split tag must be recognised "at any position, including between the letters and the `+`", for "`\n`, `\r\n` or `\r`, one or more". But the concrete checks don't cover that. (1a) is "a new parameter … split by a line break inside the tag": one parameter, one split point per tag, and in practice only `\n`. (1b) adds one `\r\n` row and nothing for a lone `\r`, a run of breaks (`IB\n\nAN+`), or a break right before the `+` on dropped tags other than `IBAN`. So C4-verify can pass on a regex that handles only a single `\n` at one position. Either narrow the criterion to what is tested, or ask for (1a) to cover every split position for each tag and every kind of line break, including `\r` and `\n\n`.
- [ ] **The brief lets Do change the code, but that change would break criterion (3).** The scope says "If Do changes code instead, it must bump `NORMALISER_VERSION` per `normaliser.py:43-45`". The existing test at `tests/test_normaliser.py:136` asserts `normaliser.NORMALISER_VERSION == 1`, and criterion (3) requires every existing test to keep passing. So the code route always fails the gate unless Do also edits an existing assertion, which is review surface the brief doesn't mention. The brief's own Surfaces and Citations list only the profile files. Close the code route explicitly: limit production changes to `profiles/sepa.toml` and `profiles/default.toml`.
- [ ] **Invariant (2) can't tell a name from a reference, and the issue asked for real data before a change.** The thread says about item 2: "Revisit if real data shows it." The brief changes `default`, which every account extends, and that changes `Normaliser.version` for all accounts. ch.5 `05-building-block-view.md:656-658` says that costs a backtest re-run. The brief cites no real memo as evidence. It only says the decision was made at Plan, and "Item 2b … is fixed narrowly." Separately, the rule "digits joined by `&` are part of the name" can't tell `1&1` apart from a reference or sequence pair like `4711&0815`, which would now reach the token for every account. None of the guards in criterion (2) uses `&`, so this widening is neither checked nor recorded as a limit in scope (c). Ask the human to confirm that a global version bump is acceptable with no real-data trigger, and add the `&`-joined pure-digit reference case to the recorded limits or the guards.
- [ ] **Allowing line breaks inside tags widens the mid-word match the brief puts out of scope.** Tags are found "with no word boundary in front" (`sepa.toml:9-10`). Once breaks are allowed between a tag's letters, a value line ending in `…IB`, `…B` or `…SV` followed by a line starting `AN+`, `IC+` or `WZ+` will be read as a tag and will cut off the value. This is the same class of bug as 2a (#183), made worse by this change, but the brief's limit (b) only describes today's `ARABIC+` case. Nothing guards it: no test checks that an ordinary wrapped value still survives (for example `SVWZ+BEISPIELMARKT FILIALE\nNORD` → `BEISPIELMARKT FILIALE NORD`). Add a guard row like that, and mention the wider false-positive surface in limit (b).
- [ ] **The PR closes #141 only if #183 exists, and I couldn't confirm it does.** The brief says #183 was "filed at Plan" so that `Fixes #141` can close #141 while item 2a stays open. Neither `notes.json` nor `sources/` shows #183, and no `dependency-state.json` was supplied. I could not confirm that the issue exists, so the human should check that Ralphovi/autobook#183 exists and covers 2a before sign-off.
- [ ] C1 Spec — Confirm prior-art coverage for the changed test and design doc — the brief makes the fix falsifiable and records merged/closed searches for the profile paths, but does not show searches for those two paths and the target has no PR history (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:221`, `docs/design/architecture/05-building-block-view.md:585`).
- [ ] `src/autobook/pipeline/profiles/default.toml:46` changes `default`, which every profile extends. That re-tokenises every source account, not only `sepa`-mapped ones, and per `docs/design/architecture/05-building-block-view.md:685-688` it forces a backtest re-run. No real-data trigger stands behind item 2b. The brief's Plan-review response (finding 3) says shipping 2b on the human's Plan decision "should be confirmed at sign-off". Nothing in `check-gates.json` covers it: no row is about a backtest. Please confirm at sign-off that a global token and version change is acceptable for `1&1`, given that `4711&0815` and `03&2025` now survive into tokens.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Add an isolated split dropped-tag regression after a kept value — making `KREF` contiguous in both drop-pattern positions left all 179 tests green, yet a split `KREF+` then leaked its reference into the token when no preceding dropped field could swallow it (`tests/test_normaliser.py:231`, `src/autobook/pipeline/profiles/sepa.toml:29`, `src/autobook/pipeline/profiles/sepa.toml:37`).. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
