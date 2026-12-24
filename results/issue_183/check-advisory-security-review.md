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
