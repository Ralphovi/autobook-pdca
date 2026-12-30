# Adversarial review: issue 293, decline-displayed-fx-confirmation (iteration 5)

`v1.md` is `docs/design/specs/review-file/v1.md` and `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`, both at `$PDCA_TARGET`. This is a docs-only change, so every failing case below was found by reading the rules, not by running code.

## Findings

- NEEDS-HUMAN [impl] — **The new comment tells the user to type a mark that refuses the whole file** (`v1.md:1364-1377`). It is required whenever the row's offer "takes `a`" and the matched entry's lines are all offered, and it MUST say that `a` "books the line again". On a "possible FX leg" row that is false.
  - **Failing case:** take C231 (`v1.md:2756`), but a model proposed `Aktiva:Bank:Tagesgeld` for `Q7M2XB`, the account H itself uses, in place of `Ausgaben:Sonstiges`. That is the likely proposal for a real transfer. The user adds GBP to that source, and no `propose` runs. The gate now holds back the row's own postings as well as H's.
  - **What the text gives:** a model's guess is only queued, so the offer is `full` (`v1.md:136`, C107). `match_source` is `search`, and H's line has `fx_offered` `true`. Both bullets at `v1.md:1371-1374` hold, so the comment is written. `a` with the account unchanged then aborts with exit 5 (`v1.md:1100-1101`, `0005:1295-1297`), and every other decision in the file is lost with it.
  - **Why no case shows it:** C230 to C239 all propose an account that passes the gate, as the brief asks.
  - **Fix:** for a row queued as a possible FX leg, have the comment say that `a` needs another account first, or leave out the `a` half. Add the outcome to C231. Extend the hand-over to #299 and question 58 if the condition changes.
- NEEDS-HUMAN [human] — **C238's double booking is still accepted when the older review also types over the account** (`v1.md:1047-1052`, `v1.md:1119-1124`). The previous sign-off said not to accept that booking. The third condition only narrows G3's exception, and G3 never reaches an `a` whose destination is typed over.
  - **Failing case:** run C238's last sequence (`v1.md:2763`): the directive is changed back and H is confirmed from the new review. Then save the first review with `a` on `Q7M2XB` and its account changed from `Ausgaben:Sonstiges` to `Ausgaben:Haushalt`.
  - **What the text gives:** the edit changes no search, so Edited is `no` and the `a` is an approved create, exactly as in C129's second half (`v1.md:2701`). The confirm of H is cleared. H still has the fingerprint shown, so by C238's own reasoning `apply` step 3 does not queue the row, and the line is booked beside H.
  - **Status:** the route exists on the base too (`src/autobook/pipeline/decide.py:303`), and the brief keeps the typed-over rule unchanged, so the builder could not close it. But `v1.md:1122-1124` says without qualification that "G3 refuses the `a`, and the confirm stays", and question 57 (`v1.md:3254-3278`) does not name this route.
  - **To decide:** either extend the third condition to a typed-over `a` that changes no search, or accept the gap and have G3 and question 57 state it.

## Attempted, could not refute

- **Red→green by text.** The base has no `C230` and still has the *Left open* bullet. The patched file has one row for each of C230 to C239, and the bullet is gone. I re-ran `docs_links.py`: 232 links, 0 broken. Every reference-style link used in `v1.md` has a definition. `gate-logs/C4-ci.log` shows all 8 `nox` sessions passing. `C4-verify` exits 77 because the patch ships no test, which the brief expects, so I do not count it against the fix.
- **The third condition.** I tried an entry edited and then restored (C234), a source configuration undone (C236), an `open` directive undone (C238), and one of two shown entries no longer offered (C233, fifth copy). With the account left alone, each has one outcome, and it agrees with G3 and with `0005` §10.3 step 3.
- **The first two conditions.** I tried no line with the recorded identity (C232, C235), another entry's plain line beside the offered one (C237), a kind `e` line with the same identity (C233, fourth copy), and the offer `full` (C239). A wrong implementation of any of these fails at least one case.
- **R1's `u` wording** (`v1.md:401-406`). It is now limited to the create over the trade match `held_match` names, and it agrees with C111 and C239.
- **An `a` recorded before the change is undone, then applied.** It can still book beside the entry, but question 57 says so openly (`v1.md:3267-3273`).

<!-- pdca:leaf-complete -->
