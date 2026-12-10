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
