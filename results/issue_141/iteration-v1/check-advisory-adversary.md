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
