# Adversarial review: issue 191

**Result: attempted to refute the evidence, the fix and the verdict; could not.** There are no
NEEDS-HUMAN findings. I ran everything in a scratch copy of `$PDCA_TARGET` with a fresh
environment (Python 3.14, `beancount`, `scikit-learn`, `pytest`). I did not re-run the full
`nox` gate; for that I rely on `gate-logs/C4-ci.log`.

## Attempts that failed to refute

- **Red→green evidence, reproduced.** With `mining.py` and `rules.py` put back to the pre-fix
  commit, 11 of 229 tests fail; with the patch, 229 pass. That matches the C4-verify row. The
  11 are the cases for items 3, 4 and 5, as the brief predicts, and they fail on assertions
  about the production functions. No existing test line was removed or edited.
- **Round 1 finding, seed minimum: closed.** Changing `src/autobook/pipeline/mining.py:537` to
  `< 5` now fails `tests/test_mining.py:621`, through the new case at `:631` (five `ZETA` rows
  and one `ZETA MARKT`). `<= MIN_ROWS` fails 11 tests.
- **Round 1 finding, German IDs only: closed.** Dropping the `DE` condition at
  `src/autobook/pipeline/mining.py:220` now fails all three cases of
  `tests/test_mining.py:807`. Loosening `==` to `<=` or `>=` fails too.
- **Items 1a and 1b, by mutation.** Dropping `result.accepted`
  (`src/autobook/pipeline/mining.py:548`) fails only `tests/test_mining.py:599`. Dropping the
  "own rows agree" check fails only `tests/test_mining.py:611`. Each new test pins its own gate.
- **Non-ASCII position mapping** (`src/autobook/pipeline/mining.py:194-196`). The flag list
  assumes that upper-casing character by character equals upper-casing the whole memo. I checked
  every code point between two ASCII letters and found no exception. Six mutants (no flags, raw
  indexing, raw slicing, and flags over too wide a range in three ways) each fail at least one
  test.
- **Extractor fuzzing.** 400,000 generated memos mixed tags, `ß`, `ſ`, `ı`, ligatures, no-break
  spaces, tabs and split tags. Every accepted ID was ASCII, passed `is_creditor_id`, had 18
  characters if German, and appeared as such in the memo's own ASCII text. Every memo with a
  `CRED+` tag but no ID had a reason.
- **"Can never supply one"** (`docs/design/architecture/05-building-block-view.md:1619-1622`).
  A `CRED+` after `SVWZ+` gives `after_purpose`, and a second one after the bank's gives
  `multiple`. I found no counterexample to the new wording.

## Observations, no action requested

- `src/autobook/pipeline/mining.py:548`: condition (iii), that the query's candidate is the
  seed's destination, is still unpinned; removing it leaves all 229 tests green. The brief puts
  this test out of scope.
- `.oss-scanner/threat_model.md:396-398` says a payer can pick which creditor-ID rule matches.
  Read with `:532-533`, that choice also passes the ambiguity flag, because only a creditor-ID
  rule may pre-mark a flagged token. Nothing calls the engine from a command yet, and the brief
  leaves changing the trust rule to its own issue. That issue should name this consequence.

<!-- pdca:leaf-complete -->
