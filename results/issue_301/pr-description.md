## Summary
**User impact:** nothing changes for users yet. The step of `autobook apply` that writes approved rows into your ledger is not built, and it cannot be built safely until it is written down what that step is given and what it must check. Without that, it could miss something it needs and book a payment twice or accept a wrong balance.

This PR adds that description as a draft specification, "apply-in and apply-out" v1, and lists it in the specification index. Documentation only.

Reported in [#301](https://github.com/Ralphovi/autobook/issues/301).

## Motivation
The part that writes the ledger never reads the staging database, so it can check only what it is handed. Proposal 0005 names the groups of inputs and says the field-by-field list is fixed by this specification before the writer is built (#37).

## What to look at
The new file is `docs/design/specs/apply-in/v1.md`. It is long, and most of it is worked JSON examples. A short first pass:

- **Scope** and **R1**: the two calls, and what is deliberately defined elsewhere.
- **R6**: the table of checks. Each row links its section of proposal 0005 and names what it reads.
- **R11** and **R12**: how a batch can end, and what is recorded afterwards.
- **Open questions**: choices made for v1 that need confirming, and what is left undecided. Before #37 starts, the undecided point on what the first call returns for a ledger that already has load errors needs an answer.

This builds on the entry format specification (#300, PR #310), which it links to. Merge that one first.

Two things are left for the journal work (#302):

- A transfer can still be booked twice after some hand edits of an entry whose apply was never confirmed, for example when it keeps its ID but is moved out of the matching window. The specification lists this as not decided.
- In example C16, the sentence saying that looking the entry up in the ledger "would have found none, and the row would book the payment a second time" overstates it: an entry that is not found is recorded as unknown, which holds the row. The double booking would follow only if "no accounts moved" were recorded instead. The same example also cannot by itself show that recovery kept the recorded values; that needs a test of `autobook resolve`.

## Root cause
Proposal 0005 §4.4 leaves the field list of `apply-in` to a specification, and the architecture marks both contracts as designed and not implemented (`docs/design/architecture/05-building-block-view.md:244`). No document listed the fields.

## Fix
- New `docs/design/specs/apply-in/v1.md`, status `draft`.
- One row for it in `docs/design/specs/README.md`.

No code, no change to proposal 0005 or to the review-file specification. The architecture is not updated, since a draft changes no implemented contract.

## Verification
- **Claim:** the list proposal 0005 asks for now has a home.
  **Checked:** `docs/design/proposals/draft/0005-beancount-ledger.md:307`; `docs/design/specs/apply-in/v1.md:146-500` defines the first call and every `apply-in` object; `:1059-1134` defines `apply-out`.
- **Claim:** the checks made at apply name their inputs, and staging and configuration are not among them.
  **Checked:** `docs/design/specs/apply-in/v1.md:560-1046` (R6).
- **Claim:** every outcome of a row and of a batch is named, with what is recorded.
  **Checked:** `docs/design/specs/apply-in/v1.md:1047-1244` (R7 to R12).
- **Claim:** the examples are consistent with the tables.
  **Checked:** a one-off script parsed every example block and compared its keys and required fields with the tables at `docs/design/specs/apply-in/v1.md:1254-5273`. The script is not part of this PR.
- **Claim:** the repository checks pass.
  **Checked:** `nox -s gate` passed with the new file known to git, including the documentation link check.
- **Test:** none. The change is documentation only and no code implements the contract yet.

Fixes #301
