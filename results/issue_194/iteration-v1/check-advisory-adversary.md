# Adversarial review: issue #194 (review-file parser and `autobook decide`)

**Summary.** I tried to refute the red→green evidence and could not. The parser's framing, ID, column and account checks held against every concrete input I built. The findings below are mainly about a spec change the builder made, an overloaded column, and design choices that are hidden today but will matter once later slices add data. None of them is a broken abort path.

## The evidence

- **The red→green holds. I could not refute it.** In `gate-logs/C4-verify.log`, 77 of 81 tests fail on the red leg, every `tests/test_decide.py` test among them. They fail for the right reasons: `ModuleNotFoundError: autobook.pipeline.review_parser`, or argparse `invalid choice: 'decide'` turned into `pytest.fail` (`tests/test_decide.py:166-167`). They pass on the green leg. The tests run the production path, not a copy:
  - `World.review()` calls `cli.main(["review-file"])` (`tests/test_decide.py:151-155`).
  - `World.decide()` calls `cli.main(["decide", …])` (`tests/test_decide.py:157-170`).
  - `refused()` asserts that the staging SHA-256 is byte-identical, that the exit code is right, and that no memo, name or typed account appears on stderr (`tests/test_decide.py:194-201`).
  - `test_the_unchanged_file_those_aborts_start_from_is_accepted` (`:635-640`) is the control: it shows the A2 aborts are not caused by the fixture.

  I could not re-run the CLI suite here because `beancount` is not installed in this sandbox. That is a toolchain gap, not a refutation. The frozen log decides the gate, and I ran the parser module directly for the probes below.
- **The abuse-case tests are weaker than their names (not tagged; it only affects what the tests prove).** `test_the_parsers_abuse_cases_abort_and_record_nothing` checks only exit 5 and `review file line \d+:` (`tests/test_decide.py:1215-1219`), not the reason. Some cases therefore reach a different check than their name says. I confirmed one by running the parser regexes: "a no-break space" (`:1194`) puts the NBSP right after the row ID. `_ID` takes `ABCDEF\xa0` as the row part, and `_ROW_ID` rejects it (`src/autobook/pipeline/review_parser.py:62-65, 324-325`). So the test exercises "malformed ID", never an NBSP in the account column. It is still refused, so this is not a defect. Asserting the reason per case would make the A5 evidence say what it claims.

## The fix

- NEEDS-HUMAN [human] — **The builder changed the spec on the double-booking surface, and the human should ratify it.**
  - **The change.** The patch adds this sentence to the spec: "So is `a` on a row for which the review record holds no `shown` … recorded as usual" (`docs/design/specs/review-file/v1.md:684-686`). The code matches it: `searches_changed` requires `bool(baseline.get("shown"))` (`src/autobook/pipeline/review_parser.py:784-790`).
  - **Why it is reachable on every row today.** A review written from staging has no screens. The renderer writes no baseline for such a row (`src/autobook/pipeline/review_file.py:709`).
  - **The failing case.** On a plain `Expenses:Food` row, the user types `Assets:Savings` (one of their own accounts, open, EUR) and saves `a`. The row is recorded `approved` as a create to that account, although no transfer screen ever ran.
  - **Before the patch,** the R3 text said an edit whose postings give "one more" search is not an approval. This case gives exactly one more search, so the row would have stayed queued with the edit.
  - **Why a human must decide.** The patch relies on `apply` (#38, not built) to search again (`docs/design/architecture/05-building-block-view.md:1393-1396`). That makes a spec rule depend on a component that does not exist yet.
- NEEDS-HUMAN [human] — **`human_correction IS NOT NULL` no longer means "corrected", which contradicts brief A4.**
  - **What the brief claims.** A4 says #179 relies on "NULL when the saved destination equals the proposal".
  - **What the code writes.** `rebind` writes the former `matched_entry`, `match_source` and `applied_entry` into `human_correction` with no destination edit (`src/autobook/pipeline/decide.py:413-419`). `rebind_unverified` does the same (`:445-446`), and `reject` keeps that record (`:430-437`). A rebound row with an unchanged destination is therefore "corrected" to any `IS NOT NULL` counter.
  - **Who decides.** Spec R4 (`v1.md:833, 861, 870`) requires this shape, so the spec and the brief conflict, and that needs a decision for #179. It can only be reached through `decide.record()` today, not through the CLI.
- NEEDS-HUMAN [human] — **`decide` guesses which rows are trade lines, and the file shown to the user does not match.**
  - **The guess.** `_staged` treats any row whose proposed account is in `clearing_accounts` as a trade line with a fixed destination. That includes `retired` clearing accounts (`src/autobook/pipeline/decide.py:84-96`; `src/autobook/staging.py:591-596`).
  - **The renderer disagrees.** `_from_staging` never sets `clearing_destination` (`src/autobook/pipeline/review_file.py:732-749`). The file therefore shows that account as an ordinary editable column, without the "trade line: the clearing account is fixed" comment (`review_file.py:494-495`).
  - **The failing case.** A non-trade line is proposed to a clearing account, for example by kNN from ledger history. The user corrects it to `Expenses:Food`. `decide` exits 5 with "a trade line's clearing account is fixed", for a restriction the file never showed. The inverse also fails: a misclassified non-trade row marked `a` whose proposed clearing account is closed is quietly queued, when it should be refused.
  - **Why it is hidden today.** Nothing writes `clearing_accounts` yet. A proper fix needs a trade flag in staging, which means a schema change, and this bundle allows none.
- NEEDS-HUMAN [human] — **Corrections may be counted twice in the kNN index once a consumer exists.** `Store.corrected()` returns both `approved` and `applied` rows (`src/autobook/staging.py:598-609`). Once a corrected row is applied, the ledger `corpus` also yields that same transaction as `observed`. An index fed from both then counts one transaction twice, which inflates the neighbour vote: the rubric's *abstention-erosion* class. Nothing feeds an index yet (`05-building-block-view.md:1367-1369`). The design question of which source wins after apply should be settled before one does.
- **Probed and could not break:**
  - **Framing:** `_decode` (`review_parser.py:215-240`) for size, line length, BOM, invalid UTF-8, CR/tab/NUL/bidi/U+2028 and the final LF.
  - **Duplicates:** duplicate row, posting and candidate IDs, keyed on `(proposal, candidate, number)` (`:352-354`).
  - **Posting numbers:** a leading zero (`.01`) or an unbounded number is refused by the regex (`:62-64`).
  - **Parent lines:** a missing parent or a missing posting (`:373-383, 488-492`).
  - **Column shifts:** an echoed memo cannot shift columns, because the renderer turns whitespace into U+FFFD (`review_file.py:443-445`).
  - **Accounts:** compared byte-exact through a tuple dict, so a homoglyph is a different account (`review_parser.py:391, 435`).
  - **Atomicity:** `Store.transaction` rolls back on any `BaseException` (`staging.py:445-457`). A JSON or `KeyError` fault in staging data ends in exit 2 with no row text (`src/autobook/cli.py:480-484`).
  - **Re-running** the same file is a no-op, because `_plan` drops unchanged columns (`decide.py:509-513`).

## The verdict

- NEEDS-HUMAN [impl] — **The scanner threat model was not updated, which is why T2 is UNVERIFIABLE** (`gate-logs/T2-threat-model.log`). `.oss-scanner/threat_model.md:402-403` still says the review file's "reading it back [is] designed only". `:54` and `:58-60` still say only `review-file` writes `reviews`, and that what "`decide` do[es] with the store" is "designed only". This patch builds the parser for input #5, "The review file as handed back" (`:513-515`), and a `decide` that writes the decision columns of `proposals`. That is a newly built trust-boundary input, and under the AGENTS.md *Docs currency* rule the stale text has to be updated in the same PR. The builder updated `14-threat-model.md` but not the file the gate checks.
- **A smaller inaccuracy (not tagged).** `14-threat-model.md:154-157` (patched) describes the parser abuse cases as "built" with "encoding tricks". Some of the named cases only show that some exit-5 path fired (see the abuse-case bullet above). The claim is directionally true, but its precision is overstated.
<!-- pdca:leaf-complete -->
