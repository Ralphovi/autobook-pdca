# Adversarial review (advisory): recovery spec, R1 to R6

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`,
`rf` = `docs/design/specs/review-file/v1.md`, `0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **The split of the hold's width gives `apply --from` two rules for the same `x`** (`rec:672-675`, repeated in `rec:872-875`). `decide` follows R6 and `apply` follows W23 "as it stands". But `apply --from` also records decisions, "through the same two stages" as `decide` (`rf:738`), and its `x` on an `unverified` row is the same group-aware rejection (`0005:1777-1787`). The text does not say which width sets the commit set there. Concrete case, from OE1's rows: the user removes `c1`'s `autobook-id` and changes its postings to Savings −25.00 / Groceries +25.00, and changes `d1`'s postings to Checking −10.00 / Groceries +10.00 with its ID left on. `d1` holds `c1` under both rules, since its entry is now in `c1`'s Checking search. `c1` holds `d1` only under R6: the edited entry is in `d1`'s Savings search, but it has neither `c1`'s fingerprint nor a −10.00 movement on Checking, so W23 (`ai:814-821`) misses it. So `x` on `d1` rejects both rows through `decide`, and `d1` alone through `apply --from` if W23 governs. That breaks R4 item 2, "never one alone" (`rec:462`). Fix: limit the W23 bullet to the checks of `apply`'s steps 3 and 6, and say that the decisions `apply --from` records follow R6 as `decide` does. CS11 (`rec:824`) runs `decide` only; add the `apply --from` variant.

- NEEDS-HUMAN [impl] — **R1's new commit paragraph contradicts `resolve`** (`rec:266-273`). It ends without a limit: "Where a check fails, no row is updated and `committed_ts` is not set." `resolve --keep-current` repeats the same checks on the same operation. Where they fail it does update the rows, to `unverified`, and marks the operation committed (`0005:2386-2391`, `0005:2418-2421`). R2 (`rec:306-308`) and EV1 (`rec:803`) need exactly that. Read as written, setup V (`rec:742-744`) could never leave its rows `unverified`, nor release the journal. The words "in a live run and in recovery alike" limit only the sentence before. Fix: limit the last sentence to a live run and automatic recovery, and name `resolve` as the exception.

- **The recovery bullet has no test and no pointer to one** (`rec:676-679`). It decides that a batch is not rolled back for a hold that only R6 has. The R6 row of *Requirements to tests* (`rec:788`) covers `resolve` (FP11) and `apply` (FP2, FP3) but not recovery, and does not say that #322 adds a test, as other rows do. Minor: a pointer is enough.

- **The example journal breaks its own field table** (`rec:110-113`). `files` is "every file step 1 loaded" (`rec:163`), but the example lists only `autobook.bean`, although its `first_call.main_file` is `/books/main.bean`. The text says that only `apply_in` is abbreviated (`rec:140`). Minor.

## Attempted, could not refute

- **C4-ci red.** The frozen log has one finding, `docs/design/specs/README.md:23: broken link: recovery/v1.md`; every other session passed in both attempts. I applied `patch.diff` to a scratch clone with both files in the Git index: `docs_links.py` reports 262 links and 0 broken, and `lint_docs.py` and `typos docs` pass. This is the one finding the brief allows, not a defect of the patch. I did not rerun the full `nox -s gate`.
- **Red on the base.** The file is not in the base commit, so the check is red there. As the brief says, that proves little. C4-verify's exit 77 is correct for a change to `docs/` only.
- **The own-entry exemption (criterion 3).** I traced OE1 to OE6 against W23, W35, W54, W55 and `ai` R5. The setups can be built, and the required results follow:
  - OE2: W54 does not compare the narration, so the edited entry still passes the read-back.
  - OE3: `d1`'s entry is Savings' own, so it is left out of `c1`'s transfer screen (`ai:731`) and batch B can be applied second.
  - OE6: the exemption ends with the claim, which closes the earlier finding about `rejected` rows.
- **The wide hold.** In FP9, FP10 and FP11 the row is held by R6's possible entry and not by W23, so these tests do tell the two rules apart. FP8 agrees with open question 7.
- **References.** No row of R7's table, no R7 or R8 sub-heading and no test or edit that #322 adds is named. Every test named in *Requirements to tests* exists.

## Not checked

- `build-notes.md` is withheld from this review. So I could not check the lists that criteria 1, 2, 7 and 9 require: the diff against the draft, the mentions, the question map and the gate log.

<!-- pdca:leaf-complete -->
