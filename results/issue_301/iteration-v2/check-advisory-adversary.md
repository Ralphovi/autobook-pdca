# Adversary review: issue_301 (apply-in / apply-out specification)

Verdict: **refuted on one substantive point** (the counterpart rule, first bullet), with two smaller inconsistencies in the text and examples. The red gate is an artefact of how the harness runs it, not a defect in the patch.

- NEEDS-HUMAN [impl] — **A transfer that is already reconciled is counted again as a counterpart posting, so every later batch on that account fails and rolls back.** `docs/design/specs/apply-in/v1.md:608` defines a counterpart posting as any posting to A "dated on or before D, of another account's entry (R5) that no applied line of A matched". It has no lower bound at A's bookmark. The next definition, *unevidenced* (`:611`), does have one ("dated after A's bookmark").
  - **Failing case, continuing the spec's own example C6** (`:1770`): the Checking to Savings transfer `…PKH` of 2026-07-07 is matched, and both July statements complete. Their rows and claims then leave staging (0005 §11.2). In August, `…PKH` is in no `lines` object, and its first posting is in Checking, whose bookmark is 2026-07-31. R5's third bullet (`:456`) therefore makes it "another account's" for Savings. No applied Savings line matches it any more, because that line was deleted.
  - W66 does not stop it, since the bookmark covers July. The expected balance becomes the stated balance + 100.00, while the ledger equals the stated balance. With no unevidenced posting to explain the difference, W69 gives `failed`, the batch is rolled back and the run exits 6. This repeats for every later Savings batch.
  - **Fix:** count only postings dated after A's bookmark, plus those the bookmark's `in_transit` names and no applied line has matched. 0005 §11.3 (`docs/design/proposals/draft/0005-beancount-ledger.md:2883`, `:2933`) keeps exactly those open. A conformance example with a completed transfer before the bookmark would catch it.

- NEEDS-HUMAN [human] — **One mis-delivered file can block `apply` for every account, with no clearing path.** `docs/design/specs/apply-in/v1.md:392` makes the command refuse the whole run (exit 2) when a hold resolves to no account. It assumes this only happens for a source that was removed ("configuring the source **again**", `:394`).
  - **Reproduced** with the target's code in a scratch copy: `propose` on a file for the unconfigured account `ACCT-9999` with one `REVERSALFITID` line exits 7. It still records a `cash_correction` hold (`src/autobook/pipeline/admission.py:508` does so before any source lookup), and the statement row has `source_account` NULL. None of the three rules at `:384-390` gives an account for that hold.
  - 0005 has no clearing path for holds in v1 (`0005-beancount-ledger.md:884`). So a file from an account the user never meant to import stops all booking until they configure that account.
  - The spec lists the refusal as open question 13, but not this consequence. **Decision needed:** refuse the run, or report the hold and go on when no statement was ever admitted for its identity.

- NEEDS-HUMAN [impl] — **The `search` examples show a match without a hash, which the review-file specification never produces.** `docs/design/specs/apply-in/v1.md:224` allows `match.hash` to be `null` for "a `search` match the review showed no candidate line for", and examples C3 (`:1238`) and C6 (`:1793`, `:1819`) use it for ordinary matches.
  - An approved `search` match is a `confirm`. That needs a `held_match` line, and `decide` then stores the match's fingerprint (`docs/design/specs/review-file/v1.md`, R3 *What `decide` stores*, R4 stage 1, C116 and C117). `a` on a row whose match has no such line is refused (G3, C127).
  - So the `null` case looks unreachable, and no conformance document shows the normal one, a `search` match with a hash. Fill the hashes in C3 and C6, and either remove the `null` case or name a row that reaches it. Low severity: nothing wrong is written.

- NEEDS-HUMAN [impl] — **R6 and R11 disagree on which checks end in `conflict`.** W01 and W02 (`docs/design/specs/apply-in/v1.md:496`, `:497`) give "in step 6 conflict where a file was written and the owned file changed". R11's list for `conflict` (`:766`) is W46, W52, W57, W58, W73 and W74, without W01 or W02. An implementer who validates `failed_check` against that list would reject a correct `apply-out`, and R11 then treats it as the writer's fault. Add W01 and W02 to the list.

- NEEDS-HUMAN [human] — **The C4-ci red is not a defect in this patch, and another build round cannot clear it.** The only failure is `docs/design/specs/README.md:22: broken link: apply-in/v1.md` (`gate-logs/C4-ci.log`). `docs_links.py` resolves links against `git ls-files`, and the new file is untracked in the gate's tree. In a scratch copy with the file staged, `lint_docs.py`, `docs_links.py` (229 links, 0 broken) and `adr_index.py` all pass; the frozen run never reached the last one. The other sessions in the log are green. I did not re-run the full `nox -s gate`. The harness has to index new files before it runs the gate; the previous round was sent back for the same red.

Attempted and could not refute:

- **Conformance documents:** all 18 JSON blocks parse, and a script found no missing key, extra key or forbidden `null` against the tables. All posting lists sum to zero. The match fingerprints that were wrong in the last round (C3, C4, C6) are now consistent.
- **Balance arithmetic:** C2, C4, C5 and C8 come out as their `apply-out` says.
- **Check table:** every quotation in W01 to W74 is in 0005, and every `apply-in` path in *Reads* exists in the tables. That shows the paths are real, not that each list is complete.
- **A `search` match whose entry was edited after the review:** W19 (`:514`) does not compare `match.hash`, but G2 of the review-file specification refuses such a file before the batch is built, so R8's equality (`:670`) holds at apply.
- **Previous findings:** `proposed_postings` for creates, the undated balance, "result of step 6" in the step 7 checks, and entries released to the user are each addressed in the text.
- **Red before the fix:** C4-verify is unverifiable (exit 77) as the brief expects. The base has no `docs/design/specs/apply-in/v1.md`, so the stated red holds.

<!-- pdca:leaf-complete -->
