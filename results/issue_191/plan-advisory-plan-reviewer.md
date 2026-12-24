# Plan review: issue 191 (advisory)

- NEEDS-HUMAN — **Criterion (2) asks for a sentence that is still false.** It wants all three texts to say "text in the *purpose field* cannot substitute an ID". The rule does not know where the purpose field is. It only knows whether an `SVWZ+`, `ABWA+` or `ABWE+` tag stands before `CRED+` (`src/autobook/pipeline/mining.py:179-181`). Purpose text with no recognised tag in front is trusted: `_read_creditor_id("UEBERWEISUNG CRED+DE00ZZZ00000000001")` returns the ID (run on a scratch copy). `raw_memo` is whatever the ledger narration holds (`src/autobook/book/reader.py:837`), and ch.5 already says a tag split by a space is not recognised. The issue's thread proposed the "purpose field" wording, but the brief should not copy it unchecked. Suggested wording: "text after an `SVWZ+`, `ABWA+` or `ABWE+` tag cannot substitute an ID; any other text can, including `EREF+` and untagged text".

- NEEDS-HUMAN — **The invariant promises more than criterion (4) and the scope deliver.** The invariant says an ID is accepted "only when the memo holds exactly that ID" and is never built "out of other characters or neighbouring text". The planned fix breaks this in two cases:
  - Other countries: the brief admits this one. `CRED+AT00ZZZ00000000001 RECHNUNG 4711` is still glued into one ID.
  - German IDs, which the brief does not admit: a short ID plus trailing text that adds up to 18 is still accepted. With the length rule applied, `CRED+DE00ZZZ0000000001 X` yields `DE00ZZZ0000000001X`.

  A Check reviewer who judges against the invariant would reject a correct patch. Narrow the invariant to what (3) and (4) actually enforce, and add the German case to the documented limit of (4).

- NEEDS-HUMAN — **The doc and message list misses the rules-file side of item 4.** The notes say item 4 tightens the rules file, so a German ID of another length now refuses the whole file at load. But the Scope lists only ch.5 `:1562-1582` and `:1911-1912` plus the threat model, limits production edits to `mining.py`, and says `rules.py` needs none. Two places would then be incomplete:
  - ch.5 `05-building-block-view.md:1076` defines the key as "a SEPA creditor identifier in upper case without spaces".
  - `src/autobook/pipeline/rules.py:440-443` reports "(upper case, no spaces)". A user with a 17-character `DE` ID satisfies both conditions and is not told why the file was refused.

  Add `:1076` to the doc list. AGENTS.md "Docs currency" covers a change to what a config key accepts. Then either allow the one-line message edit in `rules.py` or state that the message stays as it is.

Otherwise, I tried to fault the root cause, the criteria, the scope and the target, and could not:

- **Target:** the base is `272265e`, as the brief says. No `Depends on` is declared. I did not check the `Conflicts with` ids.
- **Criteria (1a), (1b) and (5):** on a scratch copy with the item 4 and item 5 rules applied, the described rows behave as stated. Each mutation turns its own case red (10 rows for 1a; 13 rows at 0.987 for 1b). With six own `ZETA` rows, `rows` is 11.
- **Criterion (6):** the full `tests/` run gave 2964 passed and 16 skipped, both before and after those two rules. The item 3 non-ASCII change was not simulated.

<!-- pdca:leaf-complete -->
