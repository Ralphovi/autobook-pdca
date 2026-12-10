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
