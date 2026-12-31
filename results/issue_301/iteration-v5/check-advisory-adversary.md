# Adversarial review: apply-in / apply-out specification (round 5)

Two refutations stand, both from reading the rules as an implementer would. Neither is covered by an example. All paths are in the target tree.

## Refuted

- NEEDS-HUMAN [impl] — **W23 does not hold a lost identity when the `unverified` row is itself a match, so a transfer can be booked twice.** `docs/design/specs/apply-in/v1.md:572` and `:728-733` say that while no entry has the claimed identity, every possible counterpart of the claiming row is queued. But a counterpart needs the postings of **each** row to move the other's source account (`:701-702`). The claiming row is in `other_rows`, whose `postings` is `[]` where nothing is saved or proposed (`:295`). That is the normal state of a match: the spec's own matches have `"proposed_postings": []` (`:1476`, `:1761`, `:1786`, `:2410`). So such a row has no counterparts and the check does nothing. The text compensates only for a match **in the batch** (`:731-733`).
  - **Failing case:** Savings row U (+60.00, 1 August) is `unverified` and matched a hand-written entry H, named by its content hash. The user changes H's narration, so U's claim names nothing. The Checking row (-60.00, 31 July) is a create the user approved over the edited H. W31 and W33 pass, because H is in the shown set (`:580`, `:582`), and W23 finds no counterpart. A second transfer is written. 0005 §8.2 forbids this: "no approval over shown candidates [...] overrides it", and an edit "never releases it".
  - **Second gap, same rule:** a counterpart must have a **different** source account (`:699`). U is an `unverified` create of -20.00 in Checking and the user removes its `autobook-id`. Another Checking line of -20.00, two days later, then `search`-matches that entry. W21 sees it as unclaimed, since the claim names the old proposal ID, and W23 does not apply. 0005 §8.2 holds "every match to it".
  - **Fix:** give the writer the footprint of the `unverified` row, for example the postings of the entry it matched, and cover its own account too. For the second case the input exists: `claims.hash` (`:428`) still equals the entry's fingerprint, which excludes metadata. The *Not decided* item for #302 (`:3487-3489`) covers only what lies "beyond W23", and round 4's item 2 asked for this in W23 itself.

- NEEDS-HUMAN [impl] — **A statement that carries two currencies completes on the balance of one of them, also while its own balance in the other is deferred.** *Which statements complete* (`docs/design/specs/apply-in/v1.md:845-852`), W73 (`:622`) and W74 (`:623`) are judged per account and currency K. They complete every open statement with a `coverage` range in K that ends on or before D, "also where they have no asserted balance of their own". No rule asks about the statement's other currencies. `statements.currencies` (`:325`) lists them, but no check or prose says how it is used.
  - **Failing case:** S covers 1 to 31 July on a multi-currency account, with `CURDEF` EUR and a dated GBP balance, so it carries both (`:325`). All its lines are `applied`. Its GBP balance is `deferred` as `unevidenced`, because the user wrote a GBP entry no line shows. Statement T of the same account states a EUR balance for 31 July, which is `asserted`. S has a EUR range ending on 31 July, so it completes with T and leaves staging. No GBP bookmark is written, and the days S covered in GBP are covered by nothing from then on, so a later GBP balance is deferred as `uncovered_history`.
  - This is the rubric's *Ledger leads* class: "a statement completed with [...] its closing balance deferred". Sources with more than one currency are in v1 (`:211`).
  - **Fix:** complete a statement only when the condition holds in every currency of `statements.currencies`, and add an example.

## Attempted, could not refute

- **Red to green.** The new file is absent on the base. The red `C4-ci` is one broken link, `docs/design/specs/README.md:22` (`gate-logs/C4-ci.log`); every other session in that log passed. With both paths in a temporary index, `docs_links.py` reports 0 broken links, `lint_docs.py` is OK, and `typos` passes on both files. I did not re-run the full `nox -s gate`. `C4-verify` is unverifiable, as the brief expects for a docs-only patch.
- **Conformance documents.** My own script checked every JSON block: it parses, its keys are exactly those of its table, and no field marked "never" is null. Rows, lines, claims and `line_keys` agree with each other, and each matched row's `applied_hash` equals its `match.hash`.
- **Quotes and IDs.** W01 to W77 have no gap, and every quote in the check table is verbatim in 0005.
- **Round 4, item 1 (W74).** `coverage.ranges.to` can be earlier than the printed period end (`docs/design/specs/apply-in/v1.md:342`). I looked for a statement that completes with lines after its own balance date, but admission rejects such lines (`src/autobook/pipeline/admission.py:109`). C15 is consistent. The two-currency case above is separate.
- **Round 4, item 3 (W06).** The check, its outcome and R11's `conflict` list agree (`:555`, `:735-743`, `:1008`).
- **Round 4, items 4 and 5 (C13, C14).** I recomputed both. C13 now passes W69 and is deferred only by the line-date window. In C14 the edited entry queues the create, and W69 defers the balance although that day's total agrees.
- **Round 4, item 6.** The last *Not decided* item now lists "ambiguous transfer" among #297's fixed texts.

## Note on this review

- While testing the link check I ran `git add -N` on `docs/design/specs/apply-in/v1.md` in the target, which I should only read. I undid it at once with `git reset` on that path. `git status` again shows what it showed at the start, and no file content changed.

<!-- pdca:leaf-complete -->
