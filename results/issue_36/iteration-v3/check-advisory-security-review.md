Attacker-reachable inputs this diff touches: the date, amount and currency of a staged statement line (from the OFX file, so the bank or converter controls them), and ledger entries after a plugin or a user edit. Nothing calls `match_existing` yet, so its behaviour can't be reached from the CLI today. The wider `Store.claims()` is live, through `decide`.

## Findings

- NEEDS-HUMAN [human] — **High once #232 or #38 calls the search (a line tied to the wrong entry, or booked twice); not reachable today.** `src/autobook/pipeline/correlator.py:114`: **an ordinary edit to an entry held by an `unverified` row releases the hard hold, and the line is then matched automatically.**
  - **Input and who controls it:** the ledger entry, edited by the user or rewritten by a plugin. No attacker is needed.
  - **What goes wrong:** the hold is found only by comparing the claim's key with the candidates' `claim_key` and `content_hash`. Proposal 0005 §8.2 says the opposite: "an edit, a removed `autobook-id` or a lost identity never releases it — while it cannot be located, every possible counterpart waits".
  - **Reproduced** with the bundle's own `World` helpers. The line and the other row are both -42.90 EUR in checking:
    1. The other row is `unverified` and matched the entry by hash. The line gives `queue`, "claimed by an unverified row". Change only the narration (`spent(narration="typo fixed")`) and it gives `match_existing`.
    2. The other row is an `unverified` create. Remove the entry's `autobook-id` and the line goes from `queue` to `match_existing`.
    3. The same create, with the ID kept and the entry's amount changed to 42.91: the line gets no match, so it goes on to be created.
  - **Documentation:** `.oss-scanner/threat_model.md:373` and chapter 5 record only case 2 as a limit. Case 1, the likelier edit, is not stated, and no test covers any of the three.
  - **Why this is a human decision:** the brief fixes the function's five inputs, and `unverified` is a set of IDs with no account, amount or date. The search therefore cannot tell which lines are possible counterparts of a claim it cannot locate. Either widen that input here, or accept the limit, state it in full and make closing it a condition of #232 and #38. `existing.ids` is ledger-wide, so a missing `autobook-id` can already be detected; a lost content hash cannot.

- **Note for #232, not a defect against this brief.** `src/autobook/pipeline/correlator.py:104`: a pending row's old claim stays in force for the whole call, even when the same call has just queued that row.
  - **Reproduced:** row P (day 0) is pending and matched entry "one" (day 0). Entry "two" (day -4) is then added. Searching P with a second line Q (day 3) gives P `queue`, "ambiguous match", and gives Q no match, although "one" is in Q's window and P no longer selects it.
  - **Consequence:** §8.2 counts a pending claim, so the result follows the design. It is safe only if the create screen ignores claims that are not validated, as §8.2 requires. That screen is not built yet, so #232 should not book from "no match" without it.

## Checked, no finding

- **Money:** the search compares integer cents, and tests net movements for zero with `Decimal` built from the contract's text. No float.
- **Privacy:** queue reasons and the `ValueError` are fixed text, with no memo, account, amount or name. The patch adds no logging or network use. The test data is synthetic.
- **Ambiguity and identity:** several candidates, identical entries sharing one hash, and an `autobook-id` on more than one entry all queue. The duplicate-ID and `unverified` holds also cover claimed candidates, so round 2's two reproductions are closed and have tests.
- **Missing search:** a contract that does not cover the line's window raises an error instead of reporting "no match".
- **`Store.claims()`:** the SQL is parameterised and gives at most one claim per row. Match claims are unchanged. Including rows with a saved destination goes slightly past the brief's create-disposition condition, and it closes a gap: `decide` saves a destination without changing the disposition.
- **`decide` residue:** a creator row decided in the same review file still loses its claim in `_check_claims`. This is already tracked in #229 and not raised again.
- **Resource use:** cost grows with lines × claims. 4,000 lines against 10,000 claims took about 8 s here; not disproportionate for a local batch.
- **Boundary:** the correlator does not import `beancount`, and nothing is written to the ledger or staging.

I ran five probe tests against the target source in a temporary environment. I did not re-run the full gate; its frozen log shows the bundle's 68 tests passing with the fix.

<!-- pdca:leaf-complete -->
