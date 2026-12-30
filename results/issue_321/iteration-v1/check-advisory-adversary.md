# Adversarial review: issue_321 (advisory)

Paths are relative to `$PDCA_TARGET`. `rec` is `docs/design/specs/recovery/v1.md`, `ai` is `docs/design/specs/apply-in/v1.md`, `rf` is `docs/design/specs/review-file/v1.md`, `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. The cases below are traced through the text; there is no code to run them on.

## Findings

- NEEDS-HUMAN [human] — **Reapproving an edited match drops an account from the hold** (`rec:495-496`, `rec:508-510`). For a match, R5 replaces `hash` with the newly shown fingerprint but keeps `postings` and `moved_accounts`. The reason given, "a reapproval writes no entry", fits a create only: a match never writes one, and here the user has approved an entry that posts elsewhere.
  - **Failing case:** `m1` is an `unverified` `chosen` match, Checking −30.00, to H, which carries an `autobook-id` and posts to Leisure. The user changes H's second posting to Savings and reapproves it with `m`. RA1 (`rec:805`) and `rf` C199's variant (`rf:2483`) allow a reapproval after an edit. Before `resolve` validates `m1`, the user deletes H. Savings then shows +30.00, approved as a create from income.
  - **Result:** the create is not held. *Booked* uses the old `postings`, there is no *possible* entry, and *counterpart* finds Savings neither in `moved_accounts` nor in the new row's postings (`ai:827-836`). While H was located, *current* did cover Savings. So the deletion ends a hold on an account the approval in force named, against `rec:665` ("No state does") and `0005:1482-1486`. If the user then books `m1`'s line by hand as the transfer, Savings is booked twice.
  - RA1 changes only the narration, so no test shows this. An option is to add the reapproved entry's accounts to `moved_accounts` for a match, and take its `postings`. It is tagged human because brief criterion 7 itself prescribes "kept".

- NEEDS-HUMAN [impl] — **The own-entry exemption does not say whether a `rejected` row S still qualifies** (`rec:615`, `rec:633-639`). It covers any "created row S whose entry is its own write as R3 defines it", with no status. R3's definition (`rec:375-378`) has none either, but `rec:408-411` says that once a row is `rejected`, or returned to `pending` by an undo, "its entry is no write of the batch".
  - **Case:** as OE1, but `d1` is `rejected` and its entry stays in the changed owned file. `c1`'s entry is deleted, and `resolve` then checks an `unverified` match to `d1`'s old entry. By `rec:615` that entry is ruled out and the match passes. By `rec:408` it is an ordinary nobody's entry (`ai:551-552`) and the match is held. Two conforming implementations differ.
  - The stated reason, "accounted for by S", does not hold once S has released its claim. Limit the rule to a row that still has its claim (`unverified`, `applied`, or being checked by this run), and add that case beside OE1 to OE5.

- NEEDS-HUMAN [impl] — **The split of the hold's width omits recovery** (`rec:653-660`). It assigns `resolve`, `--reject` and `decide` to R6 and `apply` to W23. Recovery also runs W23, since a check of step 6 "runs again in recovery" (`ai:563-566`, and W23's Steps `3, 6`, `ai:629`), and `undo` starts recovery as well as `apply` (`0005` §10.4).
  - **Case:** `m0` is an `unverified` match whose hand-written entry was edited and is lost. A later batch, with a create and a match to an unrelated hand-written entry of another amount, passes W23 and is killed at K4. `undo` then recovers it. By W23 the batch commits; by the wide rule it fails and is exchanged back (exit 6).
  - The text should say that recovery of an apply follows the rule its apply used, whichever command runs it. Otherwise a batch can pass at apply and fail in its own recovery.

## Attempted and not refuted

- **The C4-ci red.** Both attempts fail only on `docs/design/specs/README.md:23: broken link: recovery/v1.md`, the one finding the brief allows; every other session passed (`gate-logs/C4-ci.log`). That run did not check the links *inside* the new file, because it is untracked. In a scratch clone with both files in the index, `docs_links.py` reports 262 links and 0 broken, and `lint_docs.py` and `typos` pass. I did not re-run the full `nox -s gate`.
- **Red on the base.** The file is absent at the base commit, so the check is red there. As the brief says, that proves little.
- **References.** The link checker skips `#fragment` anchors, so I checked them separately: every anchor resolves, no link reference is undefined or unused, and every test named in the document exists in it. No `M..`, `DT`, `RS`, `T0x` or `KP` name, and no R7.x or R8.x sub-heading, is left over.
- **Quotations.** Those my script could isolate from 0005, `apply-in` and the review-file specification match their sources, ignoring markup and line breaks.
- **OE1 to OE5.** The required results follow from R3, R4 and R6 with the stated values, including the setup orders in OE3 and OE4 that avoid W35 and W23. In OE4, `c1` and `d1` hold each other, so `d1` fails as a member of the set and not strictly because it is "held"; the result is the same.
- **FP8 to FP10.** Each follows from the text, and each fails for an implementation without the rule it tests.
- **The new exemption against CS3 to CS5, FP5a, FP6a and FP6b.** None of their stated results changes.

## Not verified

- `build-notes.md` is withheld here, and I did not open the archived draft, which is outside my inputs. So criterion 1 (the diff against the draft), the lists of criteria 2, 6 and 7, the builder's own gate log (9), and the claim that criterion 3 is red on the draft are unconfirmed by this review.

<!-- pdca:leaf-complete -->
