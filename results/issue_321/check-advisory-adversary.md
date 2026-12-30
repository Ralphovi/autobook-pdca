# Adversarial review (advisory): issue 321, iteration 6

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`.

**Result: attempted to refute the three round-6 changes, the gate verdict and the citations; could not.** No finding needs to go back to Do. The limits below are listed so that sign-off does not rest on more than was shown.

## Evidence

- **C4-ci red is the known harness limit; not refuted.** Both attempts in `gate-logs/C4-ci.log` (lines 158 and 319) fail on `docs/design/specs/README.md:23: broken link: recovery/v1.md` and nothing else. The docs session aborts there, so `adr_index.py`, the step after it (`noxfile.py:135`), never ran in the gate. I ran the docs steps on a scratch copy with both files in the Git index: `docs_links.py` gave 263 links in 47 files, 0 broken; `lint_docs.py`, the docs-check unit tests and `adr_index.py` pass. `typos` on the two paths is clean. I did not rerun the whole `nox -s gate`; formatting, lint, types, tests and licences rest on the frozen log.
- **There is no executable red→green, as the brief states.** `gate-logs/C4-verify.log` exits 77 because the patch ships no test. The tables at `rec:921-993` are prose, so my check of them is by reading, not by running. "Conforms" cannot be shown until #38, #39 and #322 exist.
- **References hold.** Every test ID named in `rec` is defined exactly once (71), every test row has all its columns, and no row of R7, sub-heading of R7 or R8, or #322-only test ID is mentioned. All link labels resolve, and so do the anchors into other documents. Text quoted from 0005, `ai` and the review-file specification was found in those documents.

## Attempts on the fix

- **Ownership by an ID on two entries (`rec:731`, `rec:744-749`, FP9a at `rec:981`): not refuted.** I tried to show that FP9a still loses its hold through the rule above it, "a validated claim ... names it" (`rec:730`), since `a1` is `applied` and the lost entry now carries `a1`'s ID. It does not: `ai:484` calls a claim validated only where exactly one entry has the identity and that entry has the recorded fingerprint. The own-write rule (`rec:732`) needs a unique ID too. `c1` as booked does not reach `d1` (Checking against Savings), so the test does isolate the changed rule and would fail on the previous text.
- **`approval_valid` stored `false` beside a failed batch assertion (`rec:636-641`, RA6a at `rec:967`): not refuted.** An implementation that stops at the batch assertion and never evaluates the gate would store `true`, and the second `resolve` would then wrongly pass `c1`. The test catches that. No other row holds `c1` in that setup, so the stored value alone decides.
- **The account a reapproval adds, in `resolve` (`rec:591-600`, RA7a at `rec:969`): not refuted.** Before the reapproval `m1` moved only Checking and Groceries, so neither *booked* nor *counterpart* reaches `d1` on Savings. H is deleted before the `resolve`, so *current* and *possible* do not either. The hold comes from the added account only, and `m1`'s set has no row of B2, so `rec:511-518` gives the required listing.
- **The new uniqueness condition against the older tests: no conflict found.** It can only make more entries possible. In RT3 (`rec:939`) and FP8 (`rec:979`), the tests that copy an entry with its ID, `c1` counts as located, so the table is not consulted for it.

## Known limits, disclosed in the text (no action asked)

- **The hold can still be lost where the borrowed ID is on one entry only.** Case: FP9a, with `a1`'s own entry deleted as well. The lost entry is then the only one with `a1`'s ID, ownership rules it out, and `d1` becomes `applied`. `rec:1028-1031` says so, and it follows from the rule as the iteration 5 sign-off set it. It is an exception to the brief's invariant that no edit ends a hold on an entry that may be the lost one.
- **The sign-change limit of open question 16** (`rec:1075-1078`) stands as disclosed. The brief reserves it for the human at this sign-off.

<!-- pdca:leaf-complete -->
