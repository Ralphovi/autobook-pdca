## Summary
**User impact:** On an account set up for SEPA-style bank memos, part of a payee
name or payment text can silently disappear. A memo about "ARABIC+ KAFFEE" is
reduced to "ARA", so Autobook then works from a cut-off name.

This PR adds a second SEPA profile, `sepa-separated`, for accounts whose bank
export keeps its fields apart. It keeps such words whole. You opt in per account;
nothing changes for an account until you do.

Reported in [#183](https://github.com/Ralphovi/autobook/issues/183).

## Motivation
Some banks glue memo fields together, so the existing `sepa` profile has to find
a field marker even in the middle of a word. Users whose bank separates the
fields pay for that with lost text, although their export does not need it. The
memo alone cannot reliably say which kind it is, so the user says it per account.

## What to look at
- The new profile, `sepa-separated.toml`, and the guidance on choosing between
  the two in chapter 5 of the architecture docs.
- To try it, map an account to `sepa` in `accounts.toml` and normalise
  `SVWZ+ARABIC+ KAFFEE`: you get `ARA`. Map it to `sepa-separated` and you get
  `ARABIC+ KAFFEE`.
- **Choose with care.** Use `sepa-separated` only if the export never puts a
  field marker directly after a letter or digit. If unsure, stay on `sepa`.
- **What a wrong choice costs.** On an export that does glue fields, a merchant
  name can be lost and glued values can stay in the result. An IBAN after a glued
  `IBAN+` or `DEBT+` is removed only if the value starts with two letters and two
  digits, with nothing but spaces or line breaks before or among them. So a
  malformed account number can stay, and so can a valid IBAN with a stray
  separator (`IBAN+/DE00…`, `IBAN+:DE00…`). The documentation's example mentions
  only the malformed case.
- Adding a profile changes the normaliser version for every account, so plan one
  backtest re-run.

## Root cause
`sepa` matches its tags with no word boundary in front, deliberately, because
some exports glue fields (`EREF+NOTPROVIDEDSVWZ+…`). `BIC+` is therefore found
inside `ARABIC+`, and the rest of the value is dropped as a BIC. No package
profile covered exports that separate their fields.

## Fix
- New `src/autobook/pipeline/profiles/sepa-separated.toml`, extending `default`,
  with the same tag set and drop/keep roles as `sepa`. A tag starts only where no
  letter or digit stands right before it, in all three places one is matched:
  the dropped tag, the lookahead that ends its value, and the kept tag. Line
  breaks may still split a tag.
- A first rule still finds a glued `IBAN+`/`DEBT+` before an IBAN-shaped value
  and removes it up to the next tag, glued or not.
- `sepa.toml` gains only a comment pointing to the new file; its patterns,
  `default.toml` and `normaliser.py` are unchanged.
- Chapter 5 describes the three package profiles and replaces the "open problem"
  note with the limits that remain.

Other limits that remain: a word broken across lines right before a tag's letters
is still read as the tag under both profiles. Under `sepa-separated`, a word
ending in `IBAN` or `DEBT`, followed by `+` and IBAN-shaped text, is too. A
decomposed accent (letter plus combining mark) right before a tag does not count
as part of the word, which truncates the same way `sepa` does.

## Verification
Paths are on this branch.

- **Claim:** a value word ending in any tag's letters survives whole.
  **Checked:** `src/autobook/pipeline/profiles/sepa-separated.toml:47-78`;
  `tests/test_normaliser.py:393-412`, every tag of the set.
- **Claim:** separated memos give the same result as under `sepa`, including
  split tags and tags right after punctuation.
  **Checked:** `tests/test_normaliser.py:415-462`.
- **Claim:** a wrongly mapped account keeps no IBAN-shaped value of a glued
  `IBAN+`/`DEBT+`, adjacent, wrapped or spaced.
  **Checked:** `sepa-separated.toml:24-40`; `tests/test_normaliser.py:474-522`.
- **Claim:** `sepa` behaves as before, and no account is mapped by the package.
  **Checked:** `src/autobook/pipeline/profiles/sepa.toml:6-7` is a comment only;
  `tests/test_normaliser.py:367-370` records `sepa`'s `ARA` result.
- **Claim:** the documented limits are the actual behaviour.
  **Checked:** `tests/test_normaliser.py:525-541`;
  `docs/design/architecture/05-building-block-view.md:713-732`.
- **Test:** `tests/test_normaliser.py` — 473 pass with the change; 117 fail
  without it, because the profile does not exist. To show the tests also pin the
  behaviour, the new file's rules were weakened one at a time (`sepa`'s patterns,
  no IBAN safeguard, a narrower IBAN match, a different boundary); each made
  tests fail.
- **Full gate:** `nox -s gate` passes; its tests ran on Python 3.14 only.

Fixes #183
