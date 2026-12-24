# Adversarial review: issue 183, sepa-profile-for-separated-fields

**Verdict: could not refute.** I tried to break the evidence, the boundary rule, the IBAN rule and the docs. No finding needs a human or a rebuild. All runs used a copy of `$PDCA_TARGET` in my scratch directory.

## Refutation attempts that failed

- **Red→green, reproduced.** `tests/test_normaliser.py` gives 473 passed with the patch, and 117 failed / 356 passed with `src/autobook/pipeline/profiles/sepa-separated.toml` removed. That matches `gate-logs/C4-verify.log`. The tests go through the production `normaliser.load` and `normalise`, with no mocks or copied patterns (`tests/test_normaliser.py:379`).
- **"Red only because the file is missing."** True of the C4 red leg: every failure there is "not a profile". So I mutated the patterns instead, and the tests do catch the behaviour:
  - `sepa.toml`'s patterns in the new file: 51 fail, 45 of them criterion (1).
  - Rule 1 (`sepa-separated.toml:24`) removed: 21 fail, including all 14 cases at `tests/test_normaliser.py:497`.
  - Rule 1 limited to one unbroken run of letters and digits: 17 fail, including every adjacent case and every break-or-space-after-`+` case the brief names.
  - Boundary removed from the dropped tag, from the lookahead, or from the kept tag: 34, 16 and 12 fail, so each of the three places is covered.
  - Boundary made ASCII-only: 15 fail. Boundary replaced by `\b`: 1 fails (the `_` case).
- **Fuzzing against `sepa`.** On 40,000 random separated memos (1 to 8 tags; space, line break, `/` or `; ` between fields; some tags split by a break) the two profiles gave the same token every time. The same fields glued after a kept value left no `DE00` or `DE77` start of an IBAN-shaped value in any token.
- **Slow patterns.** Inputs of 100,000 to 200,000 characters (repeated `IBAN+DE00`, long runs of breaks or spaces) finished in 0.03 s or less, like `sepa`.
- **Scope.** The patch leaves `normaliser.py`, `default.toml` and `sepa.toml`'s patterns alone; `sepa.toml` gains only a comment (`src/autobook/pipeline/profiles/sepa.toml:6-7`).

## Observations, no action requested

- `src/autobook/pipeline/profiles/sepa-separated.toml:29`: on a wrongly mapped account, a **well-formed** IBAN also stays if anything but white space stands between the `+` and the value. `SVWZ+BEISPIELMARKTIBAN+/DE00ZZZ00000000000000` gives `BEISPIELMARKTIBAN+/DE00ZZZ00000000000000`; `sepa` gives `BEISPIELMARKT`. `:`, a zero-width space and `DE-00…` do the same. Criterion (4) allows only spaces and line breaks there, and the limit at `docs/design/architecture/05-building-block-view.md:722-726` covers it ("starts like an IBAN"). But its example, "so a malformed account number can stay", and the brief's sign-off note both read narrower than the real leftover. Worth knowing when accepting that risk.
- `src/autobook/pipeline/profiles/sepa-separated.toml:50`: a decomposed accent counts as a boundary, because a combining mark is not a letter to the pattern. `SVWZ+CAFÉBIC+ KAFFEE` keeps the whole word when `É` is one character, but gives `CAFÉ` when it is `E` plus U+0301. The result is the same as `sepa`'s, so nothing gets worse, and I have no evidence that a bank export sends such text.

## Gate verdicts

- I found no unwarranted claim in `check-gates.json`. The C4-verify row proves only that the profile was missing before the fix; the mutations above supply the rest. I did not re-run `nox -s gate`; its log (`gate-logs/C4-ci.log`) shows format, lint and types passing and 3144 tests passed.

<!-- pdca:leaf-complete -->
