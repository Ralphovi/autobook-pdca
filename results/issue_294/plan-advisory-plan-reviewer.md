# Plan review: issue 294 / review-spec-user-splits

`v1.md` = `docs/design/specs/review-file/v1.md`, `0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`, both read at `57a9443`.

- NEEDS-HUMAN — **The brief's ways out do not work on a row that offers `m`.** Criterion 2 names two: type the right amounts, or delete the row and its posting lines. It also says the refusal holds at every status.
  - `m` is legal only with the row line at `?` (`v1.md:328-330`), and an offer that does not balance aborts at `?`. Once its amounts are corrected it is a split the user writes, which R10 accepts "never with a match: not beside `m`" (`v1.md:1551-1585`). Deleting the row line removes the `m` too. So the user cannot confirm a match on such a row at all.
  - Under `fx_confirmation`, `no_create` and `no_create_multi`, correcting the amounts is also refused: the parser accepts a written split only under `full` and `no_chosen_match` (`review_parser.py:90`, `:551`; C342).
  - 0005 makes the offer "for a queued line" (`0005:3065`) but allows a written split only on a row that is "not a match, a trade line or an FX-gated row" (`0005:3033-3034`). The brief does not notice this conflict. It should say which review offers may carry a `previous_split`, or list it as an open question, and add a case with a candidate line.

- NEEDS-HUMAN — **"Delete the row and its posting lines" is incomplete.** The parser aborts on "a candidate line without its row line" (`v1.md:315-324`). A row that shows candidates needs those lines, and their posting lines, deleted as well. As worded in criterion 2, the normative text would send the user into another exit 5.

- NEEDS-HUMAN — **Criterion 1 cannot be met as written.** It wants, for "each sentence of `0005:3045-3062`", "the case that shows it". That range also says that `method` records `user_split`, that apply books exactly those postings and recovery re-checks them, and that the corpus trains nothing on them.
  - `grep user_split` finds nothing in `v1.md` or in `src/`, and the brief's own Notes say that no line of `src/` writes it. Apply, recovery and the corpus are not review-file behaviour.
  - Do must either leave cells empty and fail the criterion, or invent cases and widen the scope. Limit the table to the parse rules (the first three bullets), or allow "not this specification, because …" as an entry.

- NEEDS-HUMAN — **The brief leaves a contradiction in `v1.md` that no criterion catches.** `v1.md:1136-1139` has `review-file` write `?` "so that the file saved unchanged is accepted, as for a queued row ([§8.1]: 'A queued row saved unchanged therefore never blocks the rest of the file')". Criterion 2 makes a queued row that does block the file. The brief raises the §8.1 clash only as a sign-off question about 0005. It never mentions that `v1.md` quotes the sentence itself, and criterion 5 searches only for wording about amounts. Require the exception to be stated there or in R10.

- NEEDS-HUMAN — **"That is what 0005 says" is too strong for `s` and `x`.** `0005:3070-3073` aborts "if the user saves it unchanged", and the row is `?`. A row changed to `s` or `x` is not saved unchanged. The abort there comes from R10's "Whatever the row's status", which was written before this offer was covered. The result is that a user cannot skip or reject the row without first typing amounts that balance. Open question 1 should present this as a choice made by this specification, separate from the `?` case, because `s` and `x` could pass without a stale offer being booked.

- NEEDS-HUMAN — **Accounts in an offer are not covered.** The earlier entry may be old ("a statement completed long ago still supplies it", `0005:3073-3074`), so a part's account may since have been closed or removed. The brief defines only the amounts.
  - Correcting an amount turns the offer into a written split, and then every part's account is read as text and must be in the ledger (R11, *In a split the user writes*; C340). So the main path, "amounts corrected and `a`: accepted", exits 5 if one untouched account is gone. With `a`, a closed account is also refused.
  - An offer that balances and is left unchanged counts as a proposed split. The R11 table bars Equity only for a part of a split the user writes, so the same Equity part is judged differently depending on whether an amount was edited.
  - Ask for the rule and at least one case, or put it out of scope explicitly.

- NEEDS-HUMAN — **What a re-review shows is undefined.** `v1.md` provides for reviews that list an `approved` row (`v1.md:1015`, open question 12). For a `previous_split` row the user has corrected and approved, the brief does not say whether the next review shows the approved amounts or the old offer. The renderer today builds the lines from `proposed_splits` (`review_file.py:777-781`). If that carried over, the old offer would come back at `?`, and saving the file unchanged would exit 5 instead of withdrawing the approval. Add the rule, or record it as an open question.

- NEEDS-HUMAN — **The zero-part case is not fully specified.** Criterion 1 builds it on C318's file and gives only "a part of `0,00 EUR`". If the other part stays as C318 has it, the file also fails to balance, so the case has two faults and does not isolate the zero rule. The existing test pairs it with `42,90 EUR` (`tests/test_decide.py`, `"a zero part"`). Name both parts, as the brief does for the one-cent case.

What I tried to fault and could not: the defect matches the issue body, which asks for the same three checks. `previous_split` is absent from `v1.md`, and no case there has a zero part, a changed `.0` or parts that miss by one cent. The parser already refuses all three, naming the lines the brief gives. The base `57a9443` is the target's HEAD. The only comment in the thread is automated triage and holds no constraint. No prerequisite is declared. I could not check the state of the `Conflicts with` bundles, because no `dependency-state.json` was supplied, and I did not run `nox -s gate`.

<!-- pdca:leaf-complete -->
