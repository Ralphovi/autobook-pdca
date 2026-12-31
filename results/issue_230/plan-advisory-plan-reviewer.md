# Plan review: issue 230 / written-split-on-possible-fx-leg

Method: read at `57a9443` and probed with a throwaway parser-level test (renderer, then `parse_review_file`). Beancount is not installed here, so `decide` and the CLI were not run.
Short names: `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` is `docs/design/specs/review-file/v1.md`.

Findings 1 and 2 would put false or contradictory statements into normative text.

- NEEDS-HUMAN — **1. Criterion 3 makes a wrong outcome normative: on the row C342 describes, the split is generally not approved.** The brief wants C342's queued variant to end in "accepted: a create of the split the user wrote". That variant has offer `full` *and a candidate line* (`v1.md:2541`, pointing at C107). C107's guess is `Aktiva:Bank:Waehrungskonto`, one of the user's own accounts (`v1.md:2429`).
  - R3, *A destination typed over* (`v1.md:661-683`), says that if the saved postings give "one fewer" destination search, `decide` MUST leave `approved` null and keep the row queued. Replacing an own-account guess with two expense parts does exactly that. The code agrees: `searches_changed` at `review_parser.py:887-897`, then `typed_over` at `decide.py:262-263`.
  - Probe, `fx_ground=True`, one exact candidate at `-`, `a`, two expense parts: with the guess at `Assets:Savings`, `searches_changed=True, approval=None`. With the guess at `Expenses:Food`, it is approved.
  - The brief's repro and criterion 5 see an approval only because they have **no candidate**, so the review record has no `shown`. Neither the brief nor question 50 mentions R3.
  - Revise: C342 must name the guessed account and state the R3 outcome (`pending`, edit kept) where the guess is an own account and the review holds a `shown`. The new R10 sentence and the 0005 text should say "may write", not imply "is approved". Add a guard test with a candidate. It cannot use `_written` (`tests/test_decide.py:1474`) unchanged, because that helper deletes the candidate lines and the file is then refused.
  - The added "destination currency unknown" outcome has the same problem on this row: R3 alone already leaves it `pending`, so it would not show that the gate ran.

- NEEDS-HUMAN — **2. The definition in criterion 1 contradicts itself for a "destination currency unknown" row that has an FX candidate.** The second bullet makes a row FX-gated if it takes `m` only because of a candidate's own ground. The next paragraph says a row queued with "destination currency unknown" "is not one: the user may write a split on it". A row can be both.
  - Only "possible FX leg" is the row's own ground and gives `full` (`v1.md:131-136`). A currency-unknown row with a multi-currency candidate therefore gets `fx_confirmation` (`review_file.py:362-363`).
  - Probe: that row is refused with "the review did not offer a split on this row".
  - So criterion 2's "MUST accept such a split on a row the gate only queued, whichever of the two offers the row has" is also wrong: there is a third possible offer. With no change under `src/` allowed, the documents would contradict the parser.
  - Revise: state which bullet wins (as built, the candidate's ground), and limit the MUST to rows whose offer is `full` or `no_chosen_match`.

- NEEDS-HUMAN — **3. "A row the gate holds back, so `out_of_scope`" reuses a phrase that already means something wider.** In 0005 §8.2, "holds the row back" means "the gate's verdict on the postings proposed for the row". `v1.md:2699-2704` reads that as including the rows the gate **only queues** as a possible FX leg. Used in §12, the same words would cover the very rows the ruling excludes, and so recreate the ambiguity being fixed.
  - Revise: define the first bullet by the disposition alone (`out_of_scope`, create barred), or say explicitly that §12's meaning is narrower than §8.2's.

- NEEDS-HUMAN — **4. The guard-test fixture is described in a way that can miss the gate.** Criterion 5 asks for "a guess that points at an account in another currency". 0005 §7 queues a guess as a "possible FX leg" only where its `open` **allows the line's currency** and the gate would still exclude it (`0005:1293-1297`). A guess at an account opened only for another currency is discarded by validation instead.
  - A part booked to such an account already exits 5 on the base, without #128's gate. Probe: "the account does not allow the row's currency" (`_Chart.bookable`). So the second test, "one part to the account the gate named: exit 5", could pass for the wrong reason.
  - Revise: require an own account whose `open` allows EUR but whose admitted statements carry another currency (or more than one), and have the test assert the gate's own reason, not only the exit code.

- NEEDS-HUMAN — **5. C342 cannot be written as specified without a new fixture.** It builds on E7 through C318. E7's ledger "opens the accounts the file shows and no other, each … for EUR" (`v1.md:2285` ff.). It therefore has no foreign-currency account "the gate named" and no asset or liability account whose `open` names no currency. In E7, `KHPV4Y` is also decided by a rule, which the gate would put out of scope rather than queue.
  - Revise: have the brief name the extra accounts, the guess and its method, and the line at which the new exit 5 is reported. C342's present refusals are "at the line of `KHPV4Y`"; a refused part may be reported elsewhere.

- NEEDS-HUMAN — **6. The ruling that reverses the issue is not in the tracker record.** The issue title is "Reject user-written splits on FX-gated rows", and its body asks to "reject the split as required by proposal 0005 §12". `notes.json` has `"comments":[]`. The brief cites a "maintainer, 2026-12-26" ruling with no link, so neither Do nor a reviewer can verify the premise of the whole change.
  - Action: the human confirms the ruling at sign-off, ideally by recording it on #230 first. The brief should then cite that comment.

**Attempted and not faulted.** The ambiguity is real: 0005 uses "FX-gated row" at `:3033-3034` without defining it. The cited passages for question 50, R10 and chapter 5 are where the brief says. The parser refuses a written split on `no_create` and `fx_confirmation` with the quoted message. #128 exists as a bundle in state `PLANNED`, and the brief tells Do to stop if it is not in the base. The `Conflicts with` ids could not be checked from these inputs.

<!-- pdca:leaf-complete -->
