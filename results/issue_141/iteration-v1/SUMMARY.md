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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (24 of 115 failed), green with it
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

Review of Autobook #141 — recognize line-wrapped SEPA tags without unfolding values, and preserve ampersand-joined numeric merchant names such as `1&1`.

| Item | Verdict | Basis |
|---|---|---|
| C1 Spec | NEEDS-HUMAN | Confirm prior-art coverage for the changed test and design doc — the brief makes the fix falsifiable and records merged/closed searches for the profile paths, but does not show searches for those two paths and the target has no PR history (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:221`, `docs/design/architecture/05-building-block-view.md:585`). |
| C2 Reproduction (red pre-fix) | PASS | With only the two production profiles stashed, the split IBAN value survived and `1&1 TELECOM` became `TELECOM`. There were 24 assertion failures and 91 passes, with no collection failures (`tests/test_normaliser.py:177`, `tests/test_normaliser.py:285`, `gate-logs/C4-verify.log:1191`). |
| C3 Change | PASS | Production edits stay in the two authorized profiles, existing tests are intact, and the docs retain glued-export compatibility and the agreed #183 deferral (`src/autobook/pipeline/profiles/default.toml:46`, `src/autobook/pipeline/profiles/sepa.toml:9`, `docs/design/architecture/05-building-block-view.md:627`). |
| C4 Verification (red→green) | PASS | Restoring the patch byte-for-byte took the same suite from 24 failing to 115 passing. Frozen CI shows 1,556 tests passed and the container log shows 1,576 tests collected (`gate-logs/C4-verify.log:13`, `gate-logs/C4-ci.log:85`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | All 8,860 independently generated tag splits matched in both roles without unfolding values, and the digit-rule correction preserved the ampersand name without retaining the stated punctuation guards. Neither correction relies on a capability probe (`src/autobook/pipeline/profiles/sepa.toml:27`, `src/autobook/pipeline/profiles/sepa.toml:37`, `src/autobook/pipeline/profiles/sepa.toml:51`, `src/autobook/pipeline/profiles/default.toml:46`). |
| T1 Structure | PASS | The existing profile loader, rule order and account mapping remain the boundary for token changes, with no new API, dependency, or change to ledger writes (`src/autobook/pipeline/normaliser.py:105`, `src/autobook/pipeline/normaliser.py:270`). |
| T2 Shape | PASS | The path scan found no threat-model trigger. The privacy-sensitive change removes recognized split IBAN values without changing what the adapter can receive, and the docs distinguish non-line-break splits that still retain values (`gate-logs/T2-threat-model.log:10`, `src/autobook/pipeline/model_adapter.py:5`, `docs/design/architecture/05-building-block-view.md:623`). |
| T3 Runtime | PASS | The shipped profiles compiled and ran through the actual loader. On the same interpreter and account mapping the global digest changed from `1-c4a52b58f22a` to `1-4b219015ddae`, making the prior backtest version stale (`src/autobook/pipeline/normaliser.py:262`, `src/autobook/pipeline/normaliser.py:350`, `docs/design/architecture/05-building-block-view.md:685`). |
| T4 Contribution | N/A | The PR description and commit message are absent by design at Check. The contribution gate defers its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a regression for a split kept tag immediately after a dropped field — all 115 tests passed when the lookahead stopped recognizing split `ABWE+`, even though that mutation erased the beneficiary name (`tests/test_normaliser.py:61`, `tests/test_normaliser.py:229`, `src/autobook/pipeline/profiles/sepa.toml:40`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to ship on synthetic evidence and when to rerun the deployment backtest — both package profiles now retain numeric reference pairs such as `4711&0815`, the version changes globally, and wrapped values can still be cut at false tag boundaries tracked in #183 (`docs/design/architecture/05-building-block-view.md:627`, `docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`). |

Review evidence

- The target matched the brief's base and reversed cleanly against the supplied diff. The red leg kept the new tests and stashed only the profiles. The restored diff was byte-identical.
- Docs lint, docs-check tests, link and ADR scans, spelling, and licence-checker unit tests passed locally. The offline nox run could not install its dependencies, the local backtest and kNN tests could not import scikit-learn, and this sandbox could not reach Docker. The frozen logs show successful full nox sessions, including the synthetic backtest and kNN suites, and successful book-image collection. Neither log establishes a backtest on a representative deployment corpus (`gate-logs/C4-ci.log:56`, `gate-logs/C4-ci.log:64`, `gate-logs/C4-ci.log:115`, `gate-logs/C4-testenv-collect.log:10`).
- For T5, the patch returns `BEISPIEL VERBAND` for `EREF+ZZZBEFORE AB\nWE+BEISPIEL VERBAND`. Restricting only the in-memory `ABWE+` lookahead branch to whole tags returned an empty token and still passed all 115 tests. The checked-in split matrix puts `ABWE+` after another kept tag, where that lookahead is not needed (`tests/test_normaliser.py:61`, `tests/test_normaliser.py:229`).
- The affected-path Git history query returned only the synthetic base commit and no remotes. The Plan record is the available evidence for the profile-path search of merged and closed/rejected work (`brief.md:180`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 141 / sepa-split-tags-and-ampersand-names

**Verdict: I tried to refute the fix and could not.** I attacked the red→green evidence, the two regexes and the docs. Every case I built either gives the right token or is a limit ch.5 §5.2 already records. One sign-off item is left. The brief itself asked for it to be confirmed.

## The evidence (attempted to refute; could not)

- **Red→green is real and runs through the production code.** `gate-logs/C4-verify.log` shows 24 of 115 failing with the profile changes reverted. That is exactly the new cases: `1&1 TELECOM`, the 16 cells of the (1a) matrix and the 7 new (1b) rows. The 6 `default` guards and the 2 (1c) guards stay green before and after, which is what the brief says should happen. I re-ran `tests/test_normaliser.py` against the patched target and all 115 pass. The tests go through `normaliser.load()` and the package profiles (`tests/test_normaliser.py:102-109`), not a copy of the patterns. So a profile that is reverted or wrong does turn them red.
- **The (1a) matrix is not a tautology** (`tests/test_normaliser.py:221-238`). It asserts that no tag is left whole in the input (`:234`). It then reuses the strict assertions of `:206-218`: every kept value survives and nothing else does. Because of that, a dropped value whose `.*?` ran past a split *kept* tag would fail it. For example, the `MREF+` value runs into `C\nRED+` in `SEPA_TAGS` order. The check against the unsplit token at `:238` is extra. Its baseline is already pinned by the `spaced` case at `:199`.

## The fix (attempted to break; could not)

- `src/autobook/pipeline/profiles/sepa.toml:26-45` gives the right token for each of these:
  - mixed breaks inside one tag (`S\nV\r\nW\rZ\n+`);
  - `\r\n\r\n` right before the `+`;
  - a split tag inside a glued export (`EREF+NOTPROVIDEDS\nVWZ+…` → `BEISPIELMARKT`);
  - lower case (`svwz+…\nib\nan+de00zzz000` → `BEISPIELMARKT`);
  - the issue's list of five boundary tags (`SVWZ+MIETE ABWE+MUSTER GMBH KREF+X123 BIC+ABCDEFXX` → `MIETE MUSTER GMBH`).
- The `(?x)` layout holds no unescaped `#` or significant whitespace, and the version digest changes (`1-4b219015dd…`), so the version gate fires.
- **No regex blow-up.** The worst memos I built run in about 50 ms or less: a 400k-character run of `\r\n` inside a value, 200 × (`E` + 1000 `\n`), and 50k × `E\nR\nE\nF\n`. Each failing lookahead only backtracks over its own run of line breaks.
- **Breaks that the regex does not take as a split still leak, as documented.**
  - `IBAN \n+DE00…` and `IBA\n N+…` (a space next to the break) leak the IBAN.
  - So do ` `, `\x85` and `\x0b`.
  - These fall outside the brief's definition of a line break (`\n`, `\r\n`, `\r`). They are covered by limit (a) at `docs/design/architecture/05-building-block-view.md:623-626`. They are not a refutation.
  - The OFX parser decodes `&amp;` (`src/autobook/pipeline/statement_source.py:185-188`), so `1&amp;1` reaches the normaliser as `1&1`. That route is fine.
- `src/autobook/pipeline/profiles/default.toml:46`, `(?<!\d&)\b\d+\b(?!&\d)`, behaves as follows:
  - **Guards hold.** `1 & 1` → ``, `BEISPIELMARKT 4711 &0815` → `BEISPIELMARKT`, `KARTE 1&1` → `` (rule 2 runs first), `05.03.&1` → ``.
  - **Kept by design.** `MIETE 03&2025` and `2025&03` keep their digits. These are the `&`-joined reference pairs that limit (c) records as the cost of keeping `1&1` (`05-building-block-view.md:635-638`).
  - **Trailing punctuation stays.** `1&1/4711` → `1&1/` and `1&1-4711` → `1&1-`. This is the existing rule-9 behaviour: rule 9 removes only punctuation that stands between spaces, so `TELECOM/4711` already gives `TELECOM/` on main. It is outside this diff.

## The verdict

- NEEDS-HUMAN [human] — `src/autobook/pipeline/profiles/default.toml:46` changes `default`, which every profile extends. That re-tokenises every source account, not only `sepa`-mapped ones, and per `docs/design/architecture/05-building-block-view.md:685-688` it forces a backtest re-run. No real-data trigger stands behind item 2b. The brief's Plan-review response (finding 3) says shipping 2b on the human's Plan decision "should be confirmed at sign-off". Nothing in `check-gates.json` covers it: no row is about a backtest. Please confirm at sign-off that a global token and version change is acceptable for `1&1`, given that `4711&0815` and `03&2025` now survive into tokens.
- `check-gates.json`: the C4 rows are backed by their logs. C4-ci ran the full gate (1556 passed, 1 skipped because `gnucash` is not installed). T4 is `deferred` until publish, so the PR body's `Fixes #141` and its mention of Ralphovi/autobook#183 are not checked yet. That is a process note, not a refutation.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 141 (sepa-split-tags-and-ampersand-names)

**Attacker-reachable inputs this diff touches:** the OFX `MEMO` text (threat model, *Where untrusted input enters* item 1: counterparty-written, also mangled by accident in converters and line wrapping). It reaches the two package normaliser profiles this diff changes (`src/autobook/pipeline/profiles/sepa.toml:27-55`, `src/autobook/pipeline/profiles/default.toml:46`). The normaliser is built, but nothing runs it on admitted lines yet (threat_model.md:61-63). Its token's eventual sinks are the kNN index and the model adapter. There, the remote-backend allowlist is the privacy guard (05-building-block-view.md §5.2, §8.5). Under the threat model, normaliser output quality is "Lower priority" (threat_model.md:764), and "a poor normalised token that still falls through to review" is **Low** (threat_model.md:998).

## Findings

No finding at Low or above that the builder needs to act on. Here is what I checked:

- **ReDoS / resource exhaustion (checked; no finding).** The new `sepa` rule 1 (`sepa.toml:27-45`) puts `[\r\n]*` between every pair of tag characters, inside both the tag and the `(?=…)` lookahead that ends a lazy `.*?`. Every `[\r\n]*` is followed by a literal letter or `\+`, and neither can match `\r`/`\n`. So backtracking inside a tag is linear in the run of line breaks, with no nested ambiguity. I applied the patched rule chain (all `default` + `sepa` patterns, `re.IGNORECASE`, `sub`, as in `normaliser.py:110-111`) to synthetic adversarial memos of 30k–200k characters. The cases were:
  - a dropped tag with no terminator (`IBAN+` + 200k `Q`);
  - partial tags padded by line breaks (`E` + 1000×`\n`, repeated; `A\n…B\n…W\n…X`, repeated);
  - 100k `\r\n`;
  - 100k `I\n`;
  - 20k `EREF+\n`;
  - 100k `1&` for the new `default` rule 8 look-arounds.

  Every case finished in ≤ 0.04 s, so time grows in proportion to the input.
- **IBAN / dropped value reaching the token (checked; the patch narrows this, no regression).** Before the patch, `SVWZ+BEISPIELMARKT\nIBA\nN+DE00ZZZ000` put the IBAN into the token. Now the split tag is recognised, both as its own start and as the end of the previous value (`sepa.toml:29-44`). The attacker-reachable case is tested, not only the friendly path:
  - the 16-case matrix `test_a_sepa_tag_split_by_line_breaks_is_the_same_tag` (`tests/test_normaliser.py:221-240` in the patched tree) re-applies `test_no_sepa_tag_and_no_dropped_value_survives`, so no dropped value (IBAN, BIC, references) survives any split;
  - the rows at `tests/test_normaliser.py:284-294` cover `\n`, `\r\n`, `\r`, `\n\n` and a tag split at every position (`S\nV\r\nW\rZ\n+`).

  The remaining leak path is a tag split by a space (`IBA N+`). It predates this patch and is now recorded as current limit (a) in `05-building-block-view.md:621-626`. The adapter allowlist still guards it. Not a finding against this diff.
- **Counterparty text forcing a value to end early (checked; no new capability).** A wrapped kept value that ends in a tag's leading letters (`…IB` / `AN+…`) is now read as the tag, which drops what follows (`sepa.toml:35-43`). A counterparty who writes the purpose text could already write `IBAN+` literally and get the same effect. So the patch gives an attacker nothing new. The accidental case only makes the token poorer, and the row still falls through to review (**Low**, threat_model.md:998). It is the mid-word match deferred to Ralphovi/autobook#183 and recorded at `05-building-block-view.md:627-634`. It is settled under the reviewer protocol, so I am not raising it again.
- **`&`-joined digit runs now kept (`default.toml:46`; checked, Low, documented).** `BEISPIELMARKT 4711&0815` now keeps `4711&0815` under every profile, so a reference pair joined by `&` can carry a per-payment number into the token. This does not erode abstention: a varying token looks *less* familiar, so the row tends to fall to review rather than be pre-marked. It does not move a privacy boundary either. A remote backend receives only allowlisted or pack-matched tokens, which such a token will not match. The token stays local (staging, local model). The look-arounds only spare a run that has a digit on the far side of the `&`, so `*4711`, `0815/4711`, `(4711)`, `03/2025` and `4711-0815` are still removed. The guard tests at `tests/test_normaliser.py:173-190` check this. Recorded as limit (c), `05-building-block-view.md:635-638`. No action.
- **Version / gate tuple (checked).** Both profile files change, so `Normaliser.version` changes through the pattern digest. Old proposals therefore cannot be booked under the new tokens (version gate). No caller or `NORMALISER_VERSION` change was made, as the brief requires.
- **Fixtures / privacy of test data (checked).** All new memos are synthetic. They use `BEISPIELMARKT`, `DE00ZZZ000`, `ZZZ0815`, `FILIALE NORD`, and generic made-up `1&1 TELECOM` / `H&M` shapes, as the brief allows. There is no real IBAN, statement line or correspondent name.
- **Out of the surfaces:** no money, ledger-write, admission, idempotency, paperless, document, boundary-import or dependency/licence surface is touched. The gate evidence is C4-ci pass and C4-verify pass: 24 of 115 tests red without the fix, all green with it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior-art coverage for the changed test and design doc — the brief makes the fix falsifiable and records merged/closed searches for the profile paths, but does not show searches for those two paths and the target has no PR history (`brief.md:34`, `brief.md:180`, `tests/test_normaliser.py:221`, `docs/design/architecture/05-building-block-view.md:585`).
- [ ] T5 Judgment — Add a regression for a split kept tag immediately after a dropped field — all 115 tests passed when the lookahead stopped recognizing split `ABWE+`, even though that mutation erased the beneficiary name (`tests/test_normaliser.py:61`, `tests/test_normaliser.py:229`, `src/autobook/pipeline/profiles/sepa.toml:40`).
- [ ] Validation — fitness-to-purpose — Decide whether to ship on synthetic evidence and when to rerun the deployment backtest — both package profiles now retain numeric reference pairs such as `4711&0815`, the version changes globally, and wrapped values can still be cut at false tag boundaries tracked in #183 (`docs/design/architecture/05-building-block-view.md:627`, `docs/design/architecture/05-building-block-view.md:635`, `docs/design/architecture/05-building-block-view.md:685`).
- [ ] `src/autobook/pipeline/profiles/default.toml:46` changes `default`, which every profile extends. That re-tokenises every source account, not only `sepa`-mapped ones, and per `docs/design/architecture/05-building-block-view.md:685-688` it forces a backtest re-run. No real-data trigger stands behind item 2b. The brief's Plan-review response (finding 3) says shipping 2b on the human's Plan decision "should be confirmed at sign-off". Nothing in `check-gates.json` covers it: no row is about a backtest. Please confirm at sign-off that a global token and version change is acceptable for `1&1`, given that `4711&0815` and `03&2025` now survive into tokens.
- [ ] **The success criterion promises more than its tests check.** Criterion (1) says a split tag must be recognised "at any position, including between the letters and the `+`", for "`\n`, `\r\n` or `\r`, one or more". But the concrete checks don't cover that. (1a) is "a new parameter … split by a line break inside the tag": one parameter, one split point per tag, and in practice only `\n`. (1b) adds one `\r\n` row and nothing for a lone `\r`, a run of breaks (`IB\n\nAN+`), or a break right before the `+` on dropped tags other than `IBAN`. So C4-verify can pass on a regex that handles only a single `\n` at one position. Either narrow the criterion to what is tested, or ask for (1a) to cover every split position for each tag and every kind of line break, including `\r` and `\n\n`.
- [ ] **The brief lets Do change the code, but that change would break criterion (3).** The scope says "If Do changes code instead, it must bump `NORMALISER_VERSION` per `normaliser.py:43-45`". The existing test at `tests/test_normaliser.py:136` asserts `normaliser.NORMALISER_VERSION == 1`, and criterion (3) requires every existing test to keep passing. So the code route always fails the gate unless Do also edits an existing assertion, which is review surface the brief doesn't mention. The brief's own Surfaces and Citations list only the profile files. Close the code route explicitly: limit production changes to `profiles/sepa.toml` and `profiles/default.toml`.
- [ ] **Invariant (2) can't tell a name from a reference, and the issue asked for real data before a change.** The thread says about item 2: "Revisit if real data shows it." The brief changes `default`, which every account extends, and that changes `Normaliser.version` for all accounts. ch.5 `05-building-block-view.md:656-658` says that costs a backtest re-run. The brief cites no real memo as evidence. It only says the decision was made at Plan, and "Item 2b … is fixed narrowly." Separately, the rule "digits joined by `&` are part of the name" can't tell `1&1` apart from a reference or sequence pair like `4711&0815`, which would now reach the token for every account. None of the guards in criterion (2) uses `&`, so this widening is neither checked nor recorded as a limit in scope (c). Ask the human to confirm that a global version bump is acceptable with no real-data trigger, and add the `&`-joined pure-digit reference case to the recorded limits or the guards.
- [ ] **Allowing line breaks inside tags widens the mid-word match the brief puts out of scope.** Tags are found "with no word boundary in front" (`sepa.toml:9-10`). Once breaks are allowed between a tag's letters, a value line ending in `…IB`, `…B` or `…SV` followed by a line starting `AN+`, `IC+` or `WZ+` will be read as a tag and will cut off the value. This is the same class of bug as 2a (#183), made worse by this change, but the brief's limit (b) only describes today's `ARABIC+` case. Nothing guards it: no test checks that an ordinary wrapped value still survives (for example `SVWZ+BEISPIELMARKT FILIALE\nNORD` → `BEISPIELMARKT FILIALE NORD`). Add a guard row like that, and mention the wider false-positive surface in limit (b).
- [ ] **The PR closes #141 only if #183 exists, and I couldn't confirm it does.** The brief says #183 was "filed at Plan" so that `Fixes #141` can close #141 while item 2a stays open. Neither `notes.json` nor `sources/` shows #183, and no `dependency-state.json` was supplied. I could not confirm that the issue exists, so the human should check that Ralphovi/autobook#183 exists and covers 2a before sign-off.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T5 Judgment — Add a regression for a split kept tag immediately after a dropped field — all 115 tests passed when the lookahead stopped recognizing split `ABWE+`, even though that mutation erased the beneficiary name (`tests/test_normaliser.py:61`, `tests/test_normaliser.py:229`, `src/autobook/pipeline/profiles/sepa.toml:40`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-09

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
