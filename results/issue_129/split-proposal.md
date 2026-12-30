<!-- pdca:split-proposal v1 -->
# Split proposal — issue 129

<!-- Drafted in the Plan session of 2026-12-24. The human approved the split there. -->

## Why this slice is oversized

#129 asks for four normative texts: the entry format, `apply-in`/`apply-out`, recovery, and the
writer part of the review-file specification. Each has its own subject, its own test vectors and
its own reader. The one comparable text, the review-file specification, was started with #126, was split
several times since (#199, #203, #204, #205, #210, #215, #196, #211) and is still a draft. Four at once would not converge at Check.

**Seams.**

1. **Entry format.** What a created entry looks like, byte for byte, with the owned file's
   header. It needs nothing from the others.
2. **`apply-in` and `apply-out`.** Every field the pipeline hands to the writer, and its JSON
   shape. The writer part of the review-file specification belongs here: 0005 §18.1
   (`:3754-3764`) defines it as "what `apply-in` and the batch journal carry".
3. **Recovery.** The journal copies every check input `apply-in` carries, so its field list
   cannot be written before that one.

**Rejected:** the writer part of the review-file specification as a fourth child. It would edit
`review-file/v1.md`, which #211 edits now and #197 is to freeze, only to say what `apply-in`
carries. It goes into the `apply-in` specification, which cites R3 for the approval.

**"All are stable".** The children write `status: draft`, as #126 did, and #37 and #38 correct
them while they build. A stable specification is frozen (ADR-0004), so any correction would
need a v2. Making them stable is then one later step for all three, like #197 for #126. This
departs from the issue's "Done when"; the human approved the split with that reading.

## Wave sketch

- **First wave: child-1** (entry format).
- **Second wave: child-2** (`apply-in`). It cites the entry format for what a created row's
  fields become, and both edit the index `docs/design/specs/README.md`.
- **Third wave: child-3** (recovery). It copies child-2's field list and compares entries as
  child-1 writes them.

**Undecided design questions.** #106 (what goes into payee and narration) and #107 (one owned
file, or one per year) are open. They do not block the drafts: child-1 fixes how any payee and
narration is written and leaves their content open, and child-3 is written for the one owned file
0005 §10.1 has today. Both must be decided before the specifications become stable and before #38
starts.

<!-- pdca:child child-1 -->
# Entry-format specification (v1, draft)

- **Slug:** spec-entry-format
- **Defect / goal:** Goal: a specification that fixes the exact bytes Autobook writes into the owned file: the file's header and every created entry. Proposal 0005 §10.2 (`docs/design/proposals/draft/0005-beancount-ledger.md:1674-1706`) shows an example and says "The exact bytes — key names, ordering, quoting, the header — are a contract with other tools and with Autobook's own undo. They get a specification under `docs/design/specs/` when the writer is built." There is none, so #38 has nothing to render against and #39 nothing to remove exactly.
- **Success criterion:** A new `docs/design/specs/entry-format/v1.md` from `docs/design/templates/spec.md`, `status: draft`, with these properties:
  1. An independent implementation can produce the same bytes from it alone. It fixes: the encoding, line ends and the blank lines between entries; the header with the five root-name options; the entry's first line (date, flag, narration, and a payee where there is one: both forms, since which text goes into payee and which into narration is #106's and stays an open question here); quoting and escaping of quotes, backslashes, line breaks and control characters; the metadata keys, their order and value types (`autobook-id`, `autobook-value-date` as a Beancount date and absent without a value date, `autobook-doc`); the postings' order, indentation, column alignment, sign and exactly two decimals.
  2. Its *Conformance* section has at least one vector for each rule, each a complete input with the exact expected text: a plain create, a split, a value date and none, a document link, a payee and none, a text that needs escaping, a file that does not end in a line break, and the header.
  3. Every vector is valid Beancount. Do saves each to a synthetic file with the accounts it needs, loads it with the project's reader, and pastes the result into `build-notes.md`: no load error, and the loaded entry has the stated date, flag, metadata, accounts and amounts.
  4. No rule contradicts 0005 §10.1, §10.2 or §11.3. Where 0005 leaves a point open that the specification fixes, it is listed under *Open questions* as chosen for v1, to confirm. #106 and #107 are listed there as not decided, and no rule decides either: the examples follow §10.2, a narration and no payee.
  5. `docs/design/specs/README.md` lists it as v1, draft. `git diff --name-only` shows these two files only, and `nox -s gate` passes.
- **Falsifiability:** Red on the base: `test -e docs/design/specs/entry-format/v1.md` fails. Criterion 3 can go red for a real reason, since a vector with wrong quoting does not load. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new document)
- **Scope (one logical fix) / out of scope:** the bytes of the header and of a v1 created entry (one currency, no cost, no price). / out of scope: deciding #106 or #107; the bookmark directive (0005 §11.3 fixes it, and #274 writes it); units at cost and priced postings (#130, #131); how the file is written, compared or restored (recovery, #38); any code; any edit to 0005.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 5 and `nox -s gate`)
- **Difficulty:** medium
- **Citations expected:** the 0005 passage for each rule; `docs/design/specs/review-file/v1.md` R7 and R11 for how a specification here words encoding and escaping.
- **Prior-art check (triage cycles):** `docs/design/specs/` holds the review-file specification only. The writer modules are stubs.
- **Disposition hint:** new-feature
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# apply-in / apply-out specification (v1, draft)

- **Slug:** spec-apply-in
- **Defect / goal:** Goal: a specification that lists, field by field, what the pipeline hands the ledger writer (`apply-in`) and what it gets back (`apply-out`). Proposal 0005 §4.4 (`docs/design/proposals/draft/0005-beancount-ledger.md:307`) names the groups of inputs and says: "The field-by-field list is fixed by the `apply-in` specification before the writer is built (§16)." Without it #37 has no contract to build, and the writer could be missing an input it may not read from staging.
- **Success criterion:** A new `docs/design/specs/apply-in/v1.md` from `docs/design/templates/spec.md`, `status: draft`, with these properties:
  1. One table per object gives each field's name, JSON type, whether it may be absent or null and what that means, and its source: the staging column, configuration key or contract field it comes from. Money is integer cents with a currency, account paths are component lists, and dates are ISO dates, as in the existing contracts.
  2. It covers every input §4.4 names: per row the proposal ID, disposition, accounts or split, amount, currency, date, value date, narration, document URL, for a match how it was decided and its canonical identity, and for a trade create the expected clearing account; the approval baselines, with an empty set distinct from none; the FX gate's results per leg and its inputs; the clearing-account registry; the claims with their fingerprints; the holds in force; the closing-balance inputs of step 7 with each statement's checksum and each account's bookmark.
  3. **Every check has its input.** A table goes through each check of §10.3 steps 2, 3, 6 and 7, §7, §8.2 and §18.1, and names the fields it reads. No row says "staging" or "configuration": the writer reads neither (§4.4).
  4. **The writer part of the review-file specification** (§18.1, `:3754-3764`) is settled: how a match's mode and the candidate set a create was approved over are carried, tied to R3's record in `docs/design/specs/review-file/v1.md`, and how a decision an earlier `decide` recorded is replaced or withdrawn by the file being applied.
  5. `apply-out` is given the same way: per row `{proposal_id, entry, status}`, per closing balance `asserted`, `failed` or `deferred` with the reason, the completed statements and the new bookmarks.
  6. *Conformance* has a complete synthetic document for: a create, a split, a `search` match, a `chosen` match, a trade create with an empty evidence set, a batch with only matched rows, and the `apply-out` of each. Every JSON block parses (`python3 -m json.tool`), and Do pastes the output into `build-notes.md`.
  7. The index lists it as v1, draft. `git diff --name-only` shows the two files only, and `nox -s gate` passes.
- **Falsifiability:** Red on the base: `test -e docs/design/specs/apply-in/v1.md` fails. Criterion 3 is falsifiable by reading: one check without its input refutes it. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new document)
- **Scope (one logical fix) / out of scope:** the fields and JSON shape of `apply-in` and `apply-out` for v1 cash rows and S1 trade creates. / out of scope: the journal and what is kept on `unverified` rows (child-3); how entries are rendered (child-1); units, cost, price and lots (#130, #131); any code (#37); any edit to 0005 or to the review-file specification.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 7 and `nox -s gate`)
- **Difficulty:** high
- **Depends on:** child-1
- **Citations expected:** the 0005 passage for each field and check; the existing contracts' conventions in `src/autobook/contracts.py`; R3 of the review-file specification for `reviews.baselines`.
- **Prior-art check (triage cycles):** `apply-in` and `apply-out` are "Designed, not implemented" (`docs/design/architecture/05-building-block-view.md:209`, `:211`). No code or document lists their fields.
- **Disposition hint:** new-feature
<!-- pdca:end child-2 -->

<!-- pdca:child child-3 -->
# Recovery specification (v1, draft)

- **Slug:** spec-recovery
- **Defect / goal:** Goal: a specification of what survives an interrupted batch and how it is resolved. Proposal 0005 §10.4 (`docs/design/proposals/draft/0005-beancount-ledger.md:2367-2374`) lists what "the recovery specification must settle", and the review-file specification waits for two of the answers (its open questions 35 and 36). Without them the writer (#38) would have to invent rules for which rows a crash or an edit may release.
- **Success criterion:** A new `docs/design/specs/recovery/v1.md` from `docs/design/templates/spec.md`, `status: draft`, that settles each point of that list as a numbered requirement:
  1. The journal's field list, with its JSON shape, states (written, published, committed) and the order in which it is made durable, for `apply` and for `undo`. It contains a copy of every check input the `apply-in` specification defines, by reference to its fields.
  2. The evidence kept on an `unverified` row: which fields, where, and until when.
  3. How a retry leaves out the batch's own and sibling writes: unique resolution of the ID, the fingerprint after a reapproval, and rejected siblings counting again.
  4. The commit set of a joint resolution: which rows are decided together, and that none is committed unless all pass. The answer covers the cases the review-file specification refuses today for want of a rule (G1; its open question 36 and case C220).
  5. How a staging-only reapproval of an `unverified` row replaces its evidence, and which destination then governs.
  6. The footprint of a hard hold when the write or the match was edited or can no longer be located, including which claim the row keeps (open question 35).
  7. A decision table for recovery, for the one owned file of 0005 §10.1 (#107, one file per year, is listed under *Open questions* as not decided): for the owned file's state (*before* hash, *after* hash, neither), the pre-image's (missing, as rendered, other) and the journal's (not published, published, committed), the outcome and exit code. Every combination has exactly one row, or a row that says why it cannot occur.
  8. At least one graduation test per requirement, each stated as setup, crash or edit point, command, and the required staging, ledger and exit code.
  9. The index lists it as v1, draft. `git diff --name-only` shows the two files only, and `nox -s gate` passes.
- **Falsifiability:** Red on the base: `test -e docs/design/specs/recovery/v1.md` fails. Criterion 7 is falsifiable by counting: 27 combinations, each covered once. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Reproduction:** n/a (new document)
- **Scope (one logical fix) / out of scope:** recovery, `autobook resolve` and what they read, for v1 cash rows and S1 trade creates. / out of scope: S2 trade groups; the fields of `apply-in` (child-2); code (#38, #39); any edit to 0005 or to the review-file specification. Where an answer means that G1, C220 or open questions 35 and 36 of the latter must change, `build-notes.md` lists the change as a follow-up to file.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 9 and `nox -s gate`)
- **Difficulty:** high
- **Depends on:** child-2
- **Citations expected:** the 0005 passage for each requirement (§8.2, §10.3 to §10.6, §18.1); G1 and open questions 35 and 36 of `docs/design/specs/review-file/v1.md`.
- **Prior-art check (triage cycles):** nothing writes a journal. The tables `operations` and `preimages` exist and are empty (`docs/design/architecture/05-building-block-view.md:2156-2157`).
- **Disposition hint:** new-feature
<!-- pdca:end child-3 -->
