Bash was unavailable in this run (every command failed with `apply-seccomp: … Permission denied`); the review was done with Read, Grep and Glob only.

# Plan review — issue 31 / staging-dedup-and-overlap

What I checked: the problem statement against issue #31 (`notes.json`), the 0005 line citations against `$PDCA_TARGET`, `dependency-state.json`, and how far each criterion can be verified.

What holds up:
- The root-cause framing matches the issue's "Done when" line: "The same statement twice stages one row set; an overlapping statement with one changed line is rejected."
- The 0005 citations resolve on the target:
  - `:502` "overlap with an admitted statement is incomplete"
  - `:517` "counted once as the overlap rule matched it"
  - `:749` "conflicting line for a known bank ID"
  - `:763` *Overlap is judged per currency*
  - `:795` *Membership*
  - `:396` "memo format changed from N to M"
- The repo target `Ralphovi/autobook @ main` exists.

The findings:

- NEEDS-HUMAN — **Scope is several logical changes, not one fix.** The issue's own test is two cases. The brief's Scope bundles five separate pieces of work:
  1. the dedup and overlap rules (criteria 1–4);
  2. a change to how #161's balance chain sums lines (criterion 5, "extends #161's chain code");
  3. the full 0005 §11 schema, nine tables. Five of them (`reviews`, `operations`, `preimages`, `clearing_accounts`, `transfers_pending`) "are created empty and get no behaviour here" (brief Scope › Store);
  4. an in-place v1→v2 upgrade of the store;
  5. a new design decision, the producer-string syntax, written into 0005 §4.1.

  The brief itself rates Difficulty "high". The schema and upgrade work (criterion 6) does not depend on the overlap rules and could be its own bundle. The issue does list the schema additions, so they are in the issue's scope, but nothing here needs them. Bundling them into this patch makes the review surface much larger. Consider splitting: (a) §11 schema v2 plus upgrade plus the queue and count queries; (b) dedup, overlap and membership plus the overlap-aware balance sum.

- NEEDS-HUMAN — **The prerequisite is not built, and the fixtures the tests rely on don't exist on the target.**
  - `dependency-state.json` lists `161` as `"state": "PLANNED"`, not landed.
  - On `$PDCA_TARGET` (main), `src/autobook/staging.py:17-19` and `src/autobook/pipeline/admission.py:16-18` are still `raise NotImplementedError` stubs.
  - `tests/fixtures/synthetic/` holds only `corpus_builder.py`, `corpus.json`, `coa.json`, `ledger.beancount` and `README.md`. The "synthetic OFX builder" and "`config.toml` fixtures that #30 added" that the success criterion relies on are not there.
  - Criterion 7 names `tests/test_ofx.py`, `tests/test_admission.py` and `tests/test_balance_chain.py`. None exists on the target.

  So every statement the brief makes about #30's code is unverified on the target, for example "four tables … at schema version 1", "D1's two fail-closed reasons", and the exact reason strings "overlaps an admitted statement" and "bank ID already staged". Do must confirm all of these on the folded base before starting.
  - Criterion 7 needs #160's tests, but only `Depends on: 161` is declared. That is fine if #161 transitively stacks on #160. That chain should be confirmed.

- NEEDS-HUMAN — **Criterion 6's `out_of_scope` assertion has no named API, and the issue's "metrics" is narrowed.**
  - The issue says "`out_of_scope` excluded from the queue and the metrics". Here "metrics" means coverage and drift metrics (0005 `:140`; AGENTS.md *Out-of-scope rows*).
  - The brief turns this into "the per-status counts it exposes" from "the store's query for the pending queue". It never names that function or its signature.
  - Classification is explicitly out of scope, so nothing in this patch ever writes an `out_of_scope` row. The test has to insert one by hand through an API Do invents.

  Either name the query and count functions and state that the test seeds the row directly, or state that the coverage and drift metrics are deferred, and to which issue.

- NEEDS-HUMAN — **Two criteria have assertions that can't be pinned down.**
  - Criterion 1 accepts "'overlap with an admitted statement is incomplete', or §5's overlap reason". That string *is* §5's reason (0005 `:502-503`), so the "or" only widens what a test may accept. Require the exact string.
  - Criterion 4 ends "An original-checksum match is recorded instead where §5 says it comes first". It gives no input, no expected outcome and no line reference. Check cannot fail it. Either specify the case (same pair, original checksum known → recorded as what, in which column) or drop it.

- NEEDS-HUMAN — **A design decision is made inside a build bundle.** The producer-string syntax ("last space-separated token … non-negative integer") is a new rule recorded in 0005 §4.1 by this patch. It is confirmed by the human at Plan, but:
  - 0005 `:222` says the producer string carries "the converter plugin's name, version and memo-format version" without fixing their order;
  - the driver is a separate project (AGENTS.md "Autobook is not the driver").

  The brief doesn't say whether the driver's side agrees to this format. If it doesn't, criterion 4's version comparison only ever passes against fixtures.

- NEEDS-HUMAN — **The issue scope mentions a store location the brief leaves unaccounted.**
  - Issue #31: "SQLite in `$XDG_DATA_HOME`". The brief moves "the state directory" to #38 and says nothing about where the v2 store lives in the meantime.
  - The issue's key wording, "PK `(source_account, line_key)`", is not checked by any schema criterion. Criterion 6 lists only tables and columns, not the primary or unique keys that make "each bank line is staged exactly once" hold at the storage level.

  Add a schema assertion on the uniqueness of the key, or state explicitly that it is enforced only in code.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
