# Brief — issue 141 / sepa-split-tags-and-ampersand-names

> The Plan artifact (docs 02 §PLAN). Human-authored. Do reads ONLY this file.
> Decisions recorded at Plan (human, 2026-12-09):
> - **Item 1** (a SEPA tag split by a line break leaks its value) is fixed in the
>   normaliser. This is option A: the split tag is recognised; values are not unfolded.
> - **Item 2b** (merchant names made only of digits and punctuation are erased) is
>   fixed narrowly: a name of digits joined by `&` (`1&1`) survives.
> - **Item 2a** (tags match mid-word, `ARABIC+` → `ARA`) gets **no code change** here.
>   The human ruled that the matching issues will be solved differently. This cycle only
>   records today's behaviour as a current limit in ch.5 §5.2. It is tracked as
>   Ralphovi/autobook#183, filed at Plan, so the `Fixes #141` this PR carries closes #141
>   correctly.

- **Slug:** sepa-split-tags-and-ampersand-names
- **Defect:** Two token defects, both observed on `origin/main` 1092d7f.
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
- **Success criterion:** All of the following hold in `tests/test_normaliser.py`. Each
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
- **Falsifiability:** RED is shown on the host by C4-verify
  (`engine/scripts/run-verify.sh`: pytest on `tests/test_normaliser.py`, with the
  worktree's `src/` on `PYTHONPATH`). With the production hunks reverted, the package
  profiles of `origin/main` load and the new cases in (1) and `1&1 TELECOM` in (2) fail.
  This was checked at Plan on a scratch worktree of `origin/main` 1092d7f: every memo
  under Defect gave the wrong token shown there. In the same session, a candidate for (2)
  was run against the existing suite and the guard memos. It kept all 83 existing tests
  and every guard green while turning `1&1 TELECOM` green, so (2) is achievable without
  regressing the guards. A broader candidate also kept all 83 tests green but put
  `*4711`, `0815/4711`, `(4711)` and `03/2025` into tokens. That is why the guards are
  part of the criterion: the existing suite alone cannot catch that regression. No
  container, no topology, no real data.
- **Invariant to restore:** (1) Under the `sepa` profile, how a producer wrapped the memo
  across lines does not change which SEPA tags are recognised. Each tag of the full set
  plays both roles even when line breaks split it: it starts its own value (removed or
  kept per its row in the ch.5 §5.2 table), and it ends the previous tag's value.
  Sources: ch.5 §5.2 (`docs/design/architecture/05-building-block-view.md:593-603`:
  "Every tag of the set ends the value of the tag before it"; dropped tags "are removed,
  up to the next tag of the set") and ch.8 §8.5 (`08-crosscutting-concepts.md:175-176`).
  Line breaks inside a *value* keep today's meaning, a word separator. Unfolding lines
  (option B) was declined at Plan.
  (2) Under `default`, digits that are part of a merchant name joined by `&` are part of
  the name. Digit runs that stand alone or are joined by any other punctuation remain
  noise, because they are references and sequence numbers that vary per payment. Source:
  ch.5 §5.2 `default` bullet (`05-building-block-view.md:585-592`: "Digits inside a word,
  as in a creditor ID, and multi-word merchant names survive").
  Both are non-structural behavioural fixes; the structural Plan-exit gate does not
  apply.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Surfaces:** data
- **Difficulty:** medium (two package profiles, their tests in one existing file, and
  ch.5 §5.2. Part (2) changes `default`, which every profile extends, so tokens and
  `Normaliser.version` change for every account, not only `sepa`-mapped ones. That forces
  a backtest re-run, per ch.5 `05-building-block-view.md:656-658`. No caller changes:
  the version already hashes every effective rule.)
- **Scope:** (1) Make the package `sepa` profile recognise a tag of the full set split by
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
- **Repro instruction:** On `origin/main`:
  (1) With a temporary user directory holding an `accounts.toml` that maps one account
  to `profile = "sepa"` (as `_sepa()` does, `tests/test_normaliser.py:102-105`), call
  `normaliser.load(dir).normalise("SVWZ+BEISPIELMARKT\nIBA\nN+DE00ZZZ000", account).token`.
  It returns `'BEISPIELMARKT IBA N+DE00ZZZ000'`; the expected value is `'BEISPIELMARKT'`.
  (2) With an empty user directory (`_token()`, `tests/test_normaliser.py:108-109`),
  `_token(dir, "1&1 TELECOM")` returns `'TELECOM'`; the expected value is
  `'1&1 TELECOM'`.
  Repeat with the other memos under Defect and the guards in criterion (2).
- **External dependencies:** none
- **Test file:** tests/test_normaliser.py (append to the existing suite). C4-verify
  reverts the production hunks and keeps this file. It classifies the changed files under
  `src/autobook/pipeline/profiles/` as production and `tests/test_*.py` as a test
  (`engine/scripts/run-verify.sh:145-152`), so the appended cases earn a genuine red.
  Memo values must be synthetic per the file header (`tests/test_normaliser.py:3-4`:
  IBAN values start `DE00ZZZ`, creditor IDs carry `ZZZ`). The merchant-name strings in
  (2) are generic made-up shapes; do not add a real company's statement text.
- **Citations expected:** Do must cite path:line on `main` for every change.
  Rules: `src/autobook/pipeline/profiles/sepa.toml:21` (dropped tags and the boundary
  lookahead), `:27` (kept tags), header `:7-11`; `src/autobook/pipeline/profiles/default.toml:41-44`
  (digit-run rule 8) and `:46-50` (punctuation-fragment rule 9).
  Peer test shapes to mirror:
  - `tests/test_normaliser.py:183`, the `one-tag-per-line` parameter built with
    `_all_tags` (`:119-121`), for (1a);
  - the `(memo, expected)` table at `tests/test_normaliser.py:228-247` (e.g. the row at
    `:235`, `EREF+ZZZ0815\nSVWZ+BEISPIELMARKT`) for (1b);
  - `test_a_memo_that_is_all_noise_gives_an_empty_token`
    (`tests/test_normaliser.py:169-170`, via `_token`) for the `default` cases in (2).
  Docs: `docs/design/architecture/05-building-block-view.md:585-609`.
- **Prior-art check (triage cycles):** Searched by path
  (`src/autobook/pipeline/profiles/sepa.toml`, `.../default.toml`,
  `src/autobook/pipeline/normaliser.py`) across merged history, open and closed PRs, and
  issues. Only PR #50 touches them: it is merged, it is the original normaliser (bundle
  issue_23), and `git log` shows no later commit to any of them (6b5a99d). No open or
  closed/rejected PR attempts either fix. The issue's "Related" remark (only five tags act
  as value boundaries, `sepa.toml:36`) describes a pre-merge state of #50. On
  `origin/main` the lookahead at `sepa.toml:21` lists the full set, and
  `SVWZ+MIETE ABWE+MUSTER GMBH KREF+X123 BIC+ABCDEFXX` → `MIETE MUSTER GMBH`, so no
  action is needed. The one issue comment (external account, `authorAssociation: NONE`)
  proposes anchoring tags at whitespace. That conflicts with the glued-export design and
  failed the `[glued]` test when tried at Plan, so it is not adopted. Its linked fixture
  is not used (fixtures are synthetic and ours).
- **Disposition hint:** likely-fix

Plan-review response (revision pass, 2026-12-09):
- Finding 1 (the criterion promises more than the tests check): addressed. (1a) is now
  the matrix of 4 line-break kinds × every split position, including right before the
  `+`. It also asserts the token equals the unsplit token. (1b) adds a lone `\r` row and
  a `\n\n` row. Both were checked red on `origin/main` 1092d7f.
- Finding 2 (the code route breaks criterion (3)): addressed. The code route is closed,
  and production changes are limited to the two profile files.
- Finding 3 (no real data, global version bump, `4711&0815`): partly addressed. The
  `&`-joined pure-digit reference case is now recorded in limit (c). The backtest cost
  is stated under Difficulty. The brief stands on shipping item 2b with no real-data
  trigger, because that was the human's decision at Plan (see the header). This should
  be confirmed at sign-off.
- Finding 4 (line breaks widen the mid-word match): addressed. Guard (1c) checks that a
  wrapped value survives, and limit (b) now describes the wider surface across a wrapped
  value.
- Finding 5 (#183 might not exist): verified. Ralphovi/autobook#183 is OPEN, titled
  "normaliser: SEPA tags match mid-word (`ARABIC+` → `ARA`)", and covers item 2a.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T5 Judgment — Add a regression for a split kept tag immediately after a dropped field — all 115 tests passed when the lookahead stopped recognizing split `ABWE+`, even though that mutation erased the beneficiary name (`tests/test_normaliser.py:61`, `tests/test_normaliser.py:229`, `src/autobook/pipeline/profiles/sepa.toml:40`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Add an isolated split dropped-tag regression after a kept value — making `KREF` contiguous in both drop-pattern positions left all 179 tests green, yet a split `KREF+` then leaked its reference into the token when no preceding dropped field could swallow it (`tests/test_normaliser.py:231`, `src/autobook/pipeline/profiles/sepa.toml:29`, `src/autobook/pipeline/profiles/sepa.toml:37`).. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
