# Plan review: spec-recovery-kept-state

**Limits of this review.** `notes.json`, `sources/` and `dependency-state.json` were not in the sandbox, only `brief.md`. So I could not compare the defect with the tracker thread, look for an ignored comment, or confirm the state of #303, #322 and #197. I did not open the archived draft, which is outside my inputs. What I say about R1 to R6, CS9 and open question 6 comes from the brief's own description. Paths are in the target at `57a9443`; `0005` and `ai` are as in the brief.

**Checked, no fault found.** The base resolves (`57a9443` is `origin/main` in this checkout). The specs of #300 and #301 are in the tree. The citations `0005:2409-2416`, `:1482-1486`, `:3734-3738` and `ai:629` point at the text claimed. Review-file open questions 35, 36 and 52 do wait for this specification.

## Findings, most serious first

- NEEDS-HUMAN — **Criterion 3's rule contradicts its own exception.** It says a row's own entry, where its identity resolves to exactly one entry, "never lets another row hold that row, whatever that other row has lost". It then requires that two creates of one batch, account and amount "still hold each other (CS9)". If both CS9 entries are present, each identity resolves to exactly one entry, so the rule as worded can be read to release both. The brief does not say what separates the cases. Revise it to name what is exempted (for example, only treating this row's own entry as the other row's *lost* entry) and what still holds (the other row's located entry, and its lost entry as it was booked).

- NEEDS-HUMAN — **The 0005 passage cited for criterion 3 does not support a rule that broad.** Three gaps:
  - `0005:3734-3738` covers "a row's own **uniquely verified created** entry". The brief replaces "verified" with "identity resolves to exactly one entry". An entry edited with its `autobook-id` intact still resolves, but "counts like any entry" (`0005:3761`, said there of another row's screen). Review-file open question 51 records that 0005 "does not say whether the entry of an `unverified` row counts as verified".
  - The brief says "a row's own entry" without limiting it to creates. `0005:3739` says the opposite of matched rows: the matched entry "stays in its own baselines".
  - The passage removes a row's *own* entry from that row's screens. It says nothing about a hold that comes from *another* row's lost entry. `0005:1482-1486` governs that: a lost identity "never releases it", and "every possible counterpart waits for an attended resolution".

  The brief should limit the rule to verified creates or call it a new decision for sign-off. It should also say why it does not break the brief's own *Invariant to restore* (no lost identity releases a hold).

- NEEDS-HUMAN — **The new test for criterion 3 covers only the harmless case.** `c1` is Checking −10.00 and `d1` is Savings −25.00, with different accounts, amounts and batches. The brief does not give `c1`'s other account, either date, or whether `c1`'s `moved_accounts` is known. Under the merged W23 text, a lost `c1` reaches `d1` as a counterpart only if `c1` moved Savings or its accounts are unknown (`ai`, *A lost entry*). If `c1` went to an expense account, `d1` is unrelated and the test also passes under a much narrower change than the stated rule. Fix those values, and add the cases that decide the rule: `c1` lost and booked as a transfer into `d1`'s account; the same account and amount with one entry lost; `d1` a match; `d1` edited but still carrying its ID.

- NEEDS-HUMAN — **Criterion 4 would leave two draft specifications in contradiction.** The brief says W23 "holds less until it is widened". But `ai:848` is a positive rule: "Nothing else waits. A line of the claiming row's own account that meets none of this is another movement of the bank". An implementer of #38 cannot satisfy both that and the wide hold. Editing `apply-in` is out of scope, and FP2 and FP3 are "not required yet", so no conformance test covers the difference. The brief should say which specification governs until W23 changes, and give the widening an issue number, not only a line in `build-notes.md`. It also leaves unclear whether open question 6 is being decided ("the wide hold stays") or stays open; the human needs to know which one they are signing.

- NEEDS-HUMAN — **No criterion checks that the delegated questions are answered.** The goal is to settle what 0005 §10.4 leaves open, but criterion 1 only asks that "the text is the draft's". Fidelity to a draft that four attempts did not get accepted is not evidence that the goal is met. Add a mapping from each item to a requirement and a test (or an explicit open question), for:
  - the items of `0005:2409-2416`: journal and evidence fields, retries, the commit set of a joint resolution, reapproval and the destination that governs, footprints, graduation tests;
  - what `apply-in` hands to #302 (its *Not decided* list, from `ai:5443`): an entry edited that keeps its identity; a copy that alone keeps the identity; a lost entry changed in amount or account, or into a transfer neither row shows;
  - whether the accounts approved in a reapproval are added to `moved_accounts` (`ai` R4, *The `other_row` object*).

  The brief names none of the `apply-in` items. Its follow-up list for `apply-in` has only W23, although `apply-in` points to #302 for these throughout.

- NEEDS-HUMAN — **Criterion 8 and the expected red C4-ci leave no clear pass condition.** Criterion 8 needs `nox -s gate` green with both files in the index, while the brief says C4-ci "will be red for a reason that is not in the patch". The mechanism is real: `.github/docs-check/docs_links.py` takes its file list from `git ls-files`. But a red accepted in advance can hide a real failure. State the one permitted finding (the specs index's link to `recovery/v1.md`, and nothing else), and require the log of the indexed run as evidence for criterion 8.

- NEEDS-HUMAN — **The base-red check proves almost nothing.** `test -e docs/design/specs/recovery/v1.md` turns green for an empty file. The other falsifier, criterion 3 being "red on the draft", is a reader's judgement about prose, not a command. The two docs linters check that linked files exist, and `lint_docs.py` skips `#` links, so I found no gate for criterion 2's "every reference to them … still resolves". Name the reviewer checks explicitly, such as a list of every R7/R8 reference and its target, so that Check has something to fail.

- NEEDS-HUMAN — **The conflict declaration is incomplete.** The ordering note says #197 "edits the specs index too, so neither runs in the same wave", but `Conflicts with:` lists only 303. If the scheduler reads the field and not the prose, #197 can run alongside this slice. Add 197.

- NEEDS-HUMAN — **The tracker issue is never given.** Criterion 7 requires the front matter to name "this slice's tracker issue", but the brief only says "Child 1 of the issue-302 split" and names the sibling, #322. Do would have to guess, or copy #302 from the draft. State the number.

- NEEDS-HUMAN — **The scope depends on another issue's outcome.** The notes say that if #303 is in the base, `resolve --reject` alone rejects "and CS11 goes". That changes R4 item 2 and drops a test, against criterion 1 ("the text is the draft's") and criterion 5 (the CS tests are held). Fix the version for `57a9443`, where #303 is not mentioned in the docs, and send a base that contains #303 back to Plan.

- NEEDS-HUMAN — **Some of the content belongs to the sibling.** Criterion 5 keeps every setup, kill point and edit, "all of them, since #322's tests use them", while R7, R8 and their tests are out of scope. Material that only #322's tests use costs review here with no requirement to check it against. Keep what JT, EV, RT, CS, RA and FP use, and move the rest to #322, or say why it must land now.

<!-- pdca:leaf-complete -->
