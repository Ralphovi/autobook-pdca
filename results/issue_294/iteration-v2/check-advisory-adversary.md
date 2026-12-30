# Adversarial review: issue 294, review-spec-user-splits (iteration 2)

**Result:** one refutation stands, a narrow gap in the display conditions. The evidence and the other new cases held up when I ran them.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1928`: the conditions for showing the previous split (`:1928-1952`) do not exclude a `pending` row that still holds a match. On such a row the first way out (`:1968`, "type the right amounts") is refused. This is the same trap as last round's missing "at least two parts".
  - **Failing case:** a `pending` row holds a `search` match, the user deletes the matched entry, and no `propose` has run since. That is the last variant of C225 (`:2896`). The row is shown `?` with no candidate line and the offer `no_chosen_match`. It can meet every listed condition: no FX result, no trade line, no kept edit, and two valid parts.
  - **With the previous split shown,** a file with corrected expense amounts and `a` exits 5 by G4 ("While a row's match is lost, no file approves the row", `:1153`). Saved at `?`, it also exits 5 if the parts do not balance, although R4 (`:1345-1354`) and C225 want that file accepted.
  - **What stands against it:** only the word "queued" (`:1925`) could exclude this row. The specification never defines that word, and `:1351` says such a row is written "as for a queued row".
  - **Basis:** this comes from reading the text. `decide` has no G4 yet, so I could not run it.
  - **Fix:** add the condition "it holds no match (`matched_entry` is `NULL`)", add it to open question 59 (`:3510`), and preferably add a variant to C356.
  - **Related, and run:** a row staged `match_held` with no candidate line refuses the corrected split too (`src/autobook/pipeline/review_parser.py:959`, "the entry in the ledger has to be confirmed first"). R10 already notes that no review shows that entry yet (`v1.md:1898`). The same condition could name this row, so that whoever builds the offer before #299 does not run into it.

- **C356 is weak evidence until the offer is built** (`v1.md:2966`). Its variants "closed account" and "single part" expect that no previous split is shown. Nothing proposes one today, so they pass whether or not the conditions are implemented. The text says that C352 to C356 are not built (`v1.md:2271`), so this is no defect in the patch. It does mean a green C356 proves nothing yet.

## Tried to refute, could not

- **Red before, green after.** The base has no `previous_split` in `v1.md`; the patched file has it. The brief's second red check, `grep -c "C347"` printing 0, no longer holds: the base already has a C347. The patch correctly starts at C348.
- **C348 to C351, through the real `decide`.** Every variant exits 5 at the line the case names: `.0` three times, `.1` for the zero part, and the row line for the one-cent miss, the closed account and the USD-only account.
- **C352 to C355.** I used the real renderer and `decide`, with only the renderer's balance check switched off, equivalent test accounts, and `rule` as the method, since the code does not know `previous_split`.
  - The offer is `no_chosen_match`, the row line is `?`, and `shown.exact` holds both accounts with empty entries.
  - The unbalanced file exits 5 at the row line with `?`, `s`, `x` and `a`.
  - The corrected expense part is approved. The corrected loan part stays `pending` with the edit kept. The deleted row stays undecided.
  - The balanced file with `a` is approved with no correction recorded.
  - Not run: the `previous_split` comment, and C354's follow-up review.
- **Last round's findings.** C354 now keeps the recorded `shown` and asks for a second approval after the loan amount changes. C356's two entries have different dates, both inside the ±5 day window, and that variant is marked *(renderer)*. The condition for two parts is in the text and in a variant that isolates it.
- **References.** Every link reference in `v1.md` is defined, and the C331 list and the case ranges include the new cases.
- **C4-verify "unverifiable"** (`gate-logs/C4-verify.log`) is what the brief expects of a change to `docs/` only. It does not count against the patch.

<!-- pdca:leaf-complete -->
