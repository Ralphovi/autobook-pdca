# Plan advisory: issue 36, match-existing-search-and-claims

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` in the target at `44d81be`. Findings are in order of weight.

- NEEDS-HUMAN — **The main in-transit scenario rests on a list that 0005 §10.3 does not say contains the entry.**
  - Brief, *In transit*: `autobook-in-transit` "lists the postings the ledger already had and the bank had not shown yet". That is what is meant to rescue B's unmatched side of a transfer booked from A on 31 March. Case 10 tests it as "a transfer's second side (listed by `autobook-id`, claimed only for the other account)".
  - The one passage that says what the writer records is narrower. 0005:2152-2154: "recording the in-transit postings — those dated on or before the closing date **that lines dated after it matched**". A counterpart that no line of B has matched yet is not in that set. Step 7 still lets B's statement complete with it, by adding it to the expected balance (0005:2071 onwards).
  - §11.3 (0005:2904-2907) assumes the opposite: "A counterpart posting recorded there that no line of this account has matched yet stays a candidate". So 0005 contradicts itself, and the brief quotes only one side.
  - Consequence: if #38 builds the writer from §10.3, this slice's filter drops the entry, B's 1 April line gets "no match", and the transfer can be booked twice. Case 10 stays green because its fixture writes the directive by hand. *Documents* would meanwhile remove the in-transit limit from ch.5 and the threat model as solved.
  - Suggested revision: cite 0005:2152-2154, state that the rule works only if the writer also lists unmatched counterparts, name the issue that owns this (#38 or a proposal fix), and keep that dependency in the ch.5 and threat-model text.

- NEEDS-HUMAN — **"The bookmark check reports it" is false for the edits that matter, and leaves a gap outside *Known limit*.**
  - Brief: "A listed entry that is edited afterwards may no longer be recognised. That is settled: an edit in completed days is the user's, and the bookmark check reports it (0005 `:1533-1536`)."
  - The check compares only the account's **balance** at `through_date` with `autobook-ledger-balance` (0005:2930-2934). Changing the payee, narration, flag or a tag changes the content hash (AGENTS.md; 0005 §8.2) but not the balance. Removing an `autobook-id` does not change the balance either. Nothing is reported, the entry is no longer recognised as listed, and the line gets "no match".
  - The cited passage is about "A matched entry that changes". The case here is an entry still waiting for its match.
  - This breaks the brief's own invariant ("No line is … passed on as new while the ledger … say that an existing entry may already be that line, except where *Known limit* below names the issue"). *Known limit* covers only the `unverified` hold.
  - Suggested revision: correct the sentence, and add this case to *Known limit* and to the ch.5 limits with an owning issue. Otherwise narrow the invariant.

- NEEDS-HUMAN — **"None → no match" contradicts merged text, and the brief gives its follow-up no owner.**
  - AGENTS.md:294-295 (a hard rule): "An ambiguous or absent match is queued". 0005:1458: "**Ambiguous or absent** → queue. Never guess." `docs/design/architecture/08-crosscutting-concepts.md:111` also lists an absent `match_existing` as queued.
  - The behaviour itself is supported by the issue ("A line with no candidate goes on to classification") and is not disputed here. But the brief opens with "The design is proposal 0005 §8.2 … and AGENTS.md's hard rules, already merged", and does not say that it departs from both.
  - It says only that "AGENTS.md's wording is aligned in a separate change", with no issue or PR number. It does not mention 0005:1458 or ch.8:111 at all.
  - Suggested revision: name the issue for the alignment, list all three places, and say whether ch.8 is corrected in this PR.

- NEEDS-HUMAN — **The multi-currency rule goes further than the issue's text, and the brief does not say so.**
  - The issue narrows the slice to: "a line is queued **instead of matched** when … the source has more than one configured currency", then "A line with no candidate goes on to classification". Case 11 queues every line, including those with no candidate and those of 0.00.
  - 0005 §7 supports the wider rule ("the user decides every line"). But *Alternatives* attributes the narrower one to "the earlier brief's table", not to the open issue this PR closes.
  - The other support, "#232's criterion 14", is not in `notes.json` or `sources/`, so it could not be checked in this review. The same goes for "#302, criterion 6", on which *Known limit* relies.
  - Suggested revision: record this as a deliberate departure from the issue text, and quote the two external criteria in the brief.

- NEEDS-HUMAN — **Two outcomes that the new rules create are left unspecified.** Both are small, and one line each would settle them.
  - *Identical entries at a bookmark.* The list holds identities, not occurrences, and the reader compares it as a set (`src/autobook/book/reader.py:1218`). With two identical hand-written entries, one reconciled and one in transit, the rule "`claim_key` **or** `content_hash` is in `in_transit`" keeps both. The line is then always "ambiguous match". That is safe, but it conflicts with case 10's "An entry dated on or before `through_date` that the directive does not list is not a candidate", and no case tests it.
  - *Missing search on a multi-currency source.* Case 7 says a contract that answers no search for the line raises `ValueError`. Design says row 1 of the table "needs nothing from the contract". The brief does not say outright which wins, and case 11 has no test for it.

Checked and not faulted:

- All four `Depends on` ids are present and `COMPLETE` in `dependency-state.json`. The base `44d81be` holds the `bookmarks` section and the `trade_evidence` flag.
- The cited lines in `contracts.py`, `reader.py`, `decide.py`, `staging.py` and `correlator.py` say what the brief claims.
- The base is red as described: the correlator is a stub, and `Store.claims()` omits created entries.
- The wider `Store.claims()` is not hidden scope, because the issue asks for it.
- No code in `src/` was found that moves a row to `unverified`.

Not checked: the round 4 patch and its gate results are not among this review's inputs. Claims about them were not verified, including that the patch applies to `44d81be` and which new tests fail against round 4.

<!-- pdca:leaf-complete -->
