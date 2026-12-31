# Adversarial review: correlator-screen-follows-bookmark

**Result: I tried to refute the fix and could not.** No finding needs a rebuild or a human decision from this pass.
I re-ran the proof in a scratch copy (Python 3.13, beancount 3.x), not only from the frozen logs.

## Attempts that failed to refute

- **The red→green proof reproduces.** On the base source, 49 of 395 tests fail; with the patch, all 395 pass, as C4-verify says. The tests run the real reader, a real SQLite store and `screen_creates`, not a copy of them. Case 1 is red on what the screen finds ("transfer amounts disagree" instead of nothing), and case 6 on `OverflowError`.
- **The tests are not tautological.** I made 19 one-line changes to the production code, one at a time, and at least one test failed for each. They covered every condition of `_unchanged` (`src/autobook/pipeline/correlator.py:271`), the date comparisons, the choice of B's bookmark or the source's (`:607`), the hard hold (`:641`), the padding, currency and date filters of the balance (`src/autobook/book/reader.py:1331`, `:1386`), and taking each entry once (`src/autobook/contracts.py:768`).
- **Random ledgers found no wrong skip.** I compared 1500 random ledgers with an independent oracle: copied IDs, several postings to one account, net movements that cancel, identities in transit on no, one or several entries, and wrong bank balances. The balance, the in-transit facts and the findings all agreed. The first run had mismatches, and the oracle was wrong: it ignored that the screened line is itself staged and not applied. The code counts the entry there, as the rule says.
- **The new contract check does not refuse the reader's own answers.** `_occurrences_in_ids` (`src/autobook/contracts.py:768`) could have ended the whole pass on a valid ledger. All 1500 documents, with windows of both signs over three accounts, were built and parsed back unchanged. With 8000 entries and 400 windows the check took about 0.25 s.
- **The iteration 2 finding is fixed.** The ID, fingerprint and date of an occurrence must now be those of one entry in `ids`. The older-copy case is refused for the date and for the fingerprint.

## Observations, no action asked in this round

- `src/autobook/contracts.py:764`: parsing compares an in-transit `count` with `ids` only where the identity is an `autobook-id`. **Case:** two entries in `ids` have the same content hash, the bookmark names that hash, and the document says `count: 1` where the reader gives 2. It parses, and `_unchanged` could then take the period as unchanged. The reader never writes such a document (`src/autobook/book/reader.py:1365` counts both), and ch.5 says that only the `autobook-id` count is checked. So this is a gap in the defence against a corrupt document, not a way to book twice from a ledger. If the contract is touched again, `ids` now holds the hashes for a lower bound.
- `check-gates.json`, C4-verify: "49 of 395 failed" is correct, but it overstates the evidence of the defect. Most of the 49 fail because a new field, argument or version is missing on the base. The defects themselves show in about 11: the five variants of case 1, the leg's bookmark, the three missing-fact tests (at their first assertion) and the two calendar ends. That is enough. The guards of cases 2 and 4 pass on the base, as the brief says; the changes above show that they bite.
- `.oss-scanner/threat_model.md:440`: changes to the reconciled period that cancel out, or that a `pad` makes up for, still hide an entry. This follows from the rule in the specification, which compares balances, and the patch documents it. It is not a defect of this diff.

<!-- pdca:leaf-complete -->
