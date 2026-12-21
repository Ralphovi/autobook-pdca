# Adversarial review — reader-existing-core (iteration 3)

**The evidence.** I re-ran the green leg myself: `tests/ledger/test_existing.py` gives 67 passed against the patched `$PDCA_TARGET`, with beancount 3.2.3 in a scratch venv. For the red leg I read `gate-logs/C4-verify.log`. All 67 tests fail on `AttributeError` (no `contracts.ExistingSearch`, no `Reading.existing`), and they fail inside the test bodies, not at import. So the red→green is real. It runs through the production path, `reader.read()` → `Reading.existing()` → `contracts.parse_existing` (`src/autobook/book/reader.py:220`), not through a copy of it. C4-ci (`nox -s gate`) passes in its log.

**Mutation attack.** On a scratch copy of the target I applied 21 single-line mutations. 18 were killed, including these:
- removing the pad exclusion (`reader.py`, `_existing_rows`);
- summing in the caller's context instead of `_SUM_CONTEXT` (`reader.py:831`);
- dropping the ID pattern;
- strict `<` date bounds in both the search and the screen (the round-2 finding, now covered);
- dropping the screen's zero test;
- excluding every `P`-flagged transaction;
- each of the cross-field parse checks (ids count, screen-in-ids, claim key listed, searched amount, `:` in a component, the ±2^63 bound);
- dropping tags or posting flags.

Three survived.

- NEEDS-HUMAN [impl] — `src/autobook/contracts.py:339` (`ExistingPosting.moves`) and `tests/ledger/test_existing.py:571-588`. Settled 4 says "define it once, here", because child-2's evidence relies on it, but the test does not pin the definition. **Failing case:** change `Decimal(self.units.number) != 0` to `> 0`, and all 67 tests still pass. The only entry under test has both `+100.00` and `-100.00` in `Aktiva:Girokonto`, so the positive leg alone satisfies `found.moves(GIRO)`. An ordinary debit (one `-10.00 EUR` posting in the account) would then report "does not move", and nothing would catch it. **Fix:** in that test (or the A1 one), add an entry with a single negative posting in the searched account and assert `entry.moves(GIRO)`.
- `src/autobook/book/reader.py:911` (`label=cost.label`). Replacing it with `label=None` survives. Settled 3 / A8 require the entry as loaded to carry every field the content hash covers, and the cost label is one of them. The A3b cost leg (`tests/ledger/test_existing.py:225`, `1.5 ACME {64.00 EUR}`) has no label. This is a minor test gap and the code is correct, so I am not tagging it. It could be closed with a one-word change, a `{64.00 EUR, "lot-1"}` cost in that fixture.
- `src/autobook/contracts.py:432` (`Candidate` refuses an account/currency listed twice in `net_movements`). Removing the check survives, because no parse-refusal row exercises it. The brief's A10 list does not require this check, so it is informational only.

**Fix attacks I could not land:**
- **Pad position collision.** A hand-written transaction cannot share a `(filename, lineno)` with a `pad`, since there is one directive per line, and plugin positions are covered by the parametrised `with_plugin` cases.
- **Caller-context dependence.** With a caller context of `prec=3, Emax=5`, `Decimal("1E+10")` construction and the `decimal_cents` comparison are still exact.
- **Snapshot paths.** `ids[].file` could have pointed at a snapshot temp path. It does not: the snapshot is held in memory and `meta["filename"]` is the real path (`reader.py:473-480`).
- **Other `Reading` constructors.** There are none besides `read()` (`reader.py:281`).
- **Round-1 and round-2 carry-forwards** (non-empty `errors`, unrepresentable exponent text, inclusive screen bounds): each now has a refusal or a boundary test, and the mutation probe confirms it is killed.

**Note, not tagged (contrived and plugin-only):**
- **Huge exponents.** `_SUM_CONTEXT` (`reader.py:771`) uses `MAX_PREC`. Summing two postings whose exponents lie far beyond the default context, such as `1E+999999999999999999` and `1E-999999999999999999`, raises `MemoryError` rather than `TypeError`/`ContractError`, and `existing()` aborts for the whole load. No ledger file can spell such a number. A plugin computing under the default context is bounded at about ±10^6 exponent, and I checked that `1E+999999` + `1E-1000026` sums in 3 ms to 2,000,027 characters of exact text. Only a plugin that builds a `Decimal` from text or a tuple can reach this. I do not consider it worth another round, given the protocol's "do not iterate review rounds chasing silence".

**The verdict.** The only reviewer-level claim I would challenge is that the "moves" rule (Settled 4) is proven. It is implemented correctly, but its test cannot tell `!= 0` from `> 0`. Beyond that, I attempted to refute the eligibility rule, exact summation, one-load building, transactions-only counting and the parse refusals, and could not.

<!-- pdca:leaf-complete -->
