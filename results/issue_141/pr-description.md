# normaliser: recognise line-split SEPA tags, keep 1&1 style names

## Summary
**User impact:** Two kinds of bank statement lines were turned into the wrong
merchant name. When a bank or export tool wrapped a payment line in the middle of a
field label, the label was not recognised: the merchant name could come out with
account-number text attached, or disappear entirely. Separately, a merchant whose name
is made of digits joined by an ampersand lost its digits, so `1&1 TELECOM` became just
`TELECOM`. Wrong names mean wrong categorisation, and the first case lets an account
number reach the model adapter, which must never see one.

This PR makes the normaliser recognise field labels that a line break splits, and
keep digits that an ampersand joins into a name.

Reported in [#141](https://github.com/Ralphovi/autobook/issues/141).

## Motivation
Statement lines are wrapped at a fixed width, or joined with a line break by the
export tool, and the OFX reader passes the text through unchanged. The normaliser has
to give the same result however the producer wrapped the line. Merchant names such as
`1&1` are real names, not reference numbers.

## What to look at
Two small profile files change: the SEPA profile and the default profile. Try it
with a SEPA-mapped account and the memo `SVWZ+BEISPIELMARKT<LF>IBA<LF>N+DE00ZZZ000`:
it now gives `BEISPIELMARKT` instead of `BEISPIELMARKT IBA N+DE00ZZZ000`. With no
profile mapping, `1&1 TELECOM` now stays `1&1 TELECOM`. Digit runs joined by other
punctuation (`0815/4711`, `*4711`, `(4711)`) are still removed.

Two things to know. The default profile feeds every other profile, so the normaliser
version changes for every account and a backtest re-run is needed. And `4711&0815`,
which cannot be told apart from `1&1`, is now kept too. The architecture chapter says
so.

## Root cause
The SEPA tag patterns matched each tag as one unbroken string, so a tag with a line
break inside it was neither removed with its value nor treated as the end of the
previous value. The default digit-run rule treats `&` as a word boundary, so it
removed each `1` of `1&1`, and the punctuation rule then removed the orphaned `&`.

## Fix
- `src/autobook/pipeline/profiles/sepa.toml`: the dropped-tag rule, its end-of-value
  lookahead and the kept-tag rule allow `[\r\n]*` between any two characters of a
  tag, including right before the `+`. Spaces and tabs are deliberately not allowed.
  The patterns use verbose mode so each tag sits in its own cell. Without the
  `[\r\n]*` they match exactly what they matched before.
- `src/autobook/pipeline/profiles/default.toml`: the digit-run rule is now
  `(?<!\d&)\b\d+\b(?!&\d)`, so a run with `&` and a digit right next to it is kept.
- `docs/design/architecture/05-building-block-view.md`: the `default` and `sepa`
  bullets describe the new behaviour, and a "Current limits" list records what
  remains: a tag split by a space (`IBA N+`) is not recognised; a word ending in a
  tag's letters before `+` is read as that tag (`ARABIC+`), which line breaks now also
  allow across a wrapped value, tracked in Ralphovi/autobook#183; numeric names
  joined by other punctuation or by `&` with spaces (`24/7`, `1 & 1`) are still
  erased.

`normaliser.py` and `NORMALISER_VERSION` are untouched, and no existing assertion
changed.

## Verification
- **Claim:** A SEPA tag split by `\n`, `\r\n`, `\r` or `\n\n` at any position gives
  the same token as the unsplit tag, in both roles.
- **Checked:** `src/autobook/pipeline/profiles/sepa.toml:27-45` (dropped tags and
  lookahead) and `:51-55` (kept tags), against the table in
  `docs/design/architecture/05-building-block-view.md:593-603` ("Every tag of the set
  ends the value of the tag before it").
- **Test:** `tests/test_normaliser.py` — the 16-case matrix of four line breaks by four
  split positions over all 15 tags, plus the explicit memo rows. Two further tests put
  a split kept tag right after a dropped value, and a split dropped tag right after a
  kept value, because only there does each tag's own match decide the output. They
  fail pre-fix and pass post-fix. A line break inside a value is still a word
  separator (`SVWZ+BEISPIELMARKT FILIALE<LF>NORD` → `BEISPIELMARKT FILIALE NORD`).
- **Claim:** Digits joined by `&` survive, and other digit runs are still removed.
- **Checked:** `src/autobook/pipeline/profiles/default.toml:41-46` (digit-run rule),
  with the rule that removes orphaned punctuation at `:48-52`.
- **Test:** `tests/test_normaliser.py` — `1&1 TELECOM` → `1&1 TELECOM` (fails
  pre-fix), `H&M 4711` → `H&M`, and guards for `*4711`, `0815/4711`, `(4711)`,
  `03/2025`, `4711-0815`, all still removed.
- **Claim:** Nothing else regressed.
- **Test:** the full normaliser suite passes, including the glued-export case
  `EREF+NOTPROVIDEDSVWZ+BEISPIELMARKT`. With the profile hunks reverted and the tests
  kept, 264 of 355 cases fail. With them, all 355 pass. The formatter, linter, type
  checker, spell checker, docs check and the full test session on Python 3.14 also
  pass. Python 3.11 to 3.13 were not run locally.

Fixes #141
