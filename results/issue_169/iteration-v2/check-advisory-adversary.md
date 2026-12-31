# Adversarial review: issue 169, diagrams-agree-with-0005

**Result:** one gap in the new step 1 text, one ordering question for the human, and one check I could not finish (rendering). The two diagram corrections held up. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/06-runtime-view.md:393-398`: the new list of gate outcomes leaves out an untouched row whose gate result *changed* without the row being *excluded*. **Failing case:** the review showed a row to an unimported account declared `open Assets:Savings EUR`, pre-marked `a`. Before apply, the directive becomes `open Assets:Savings` (any currency). The gate now returns "destination currency unknown", which 0005 `:1227-1229` queues; it is not an `out_of_scope` exclusion. The user typed nothing, so none of the three outcomes in the text applies, and read literally the row falls under "the rest of the batch goes on" and is booked. 0005 `:1234-1237` says any result on the proposed postings that differs from the one the review showed leaves the row out, reported, until a new review shows it. Suggested fix: replace "A row it now excludes with no posting typed over" with wording that covers both, such as "A row with no posting typed over that the gate now excludes, or whose gate result differs from the one the review showed".
- NEEDS-HUMAN [human] — `docs/design/architecture/06-runtime-view.md:370-374` and `:391-393`: the text puts the strict parse before the step 1 read and says the returned contracts are "for the FX-leg gate". 0005 also needs ledger facts for the parse itself. The strict parser aborts on an account "not open in the ledger" (`:3049-3050`), and for an `m`, `decide` re-runs the match predicate "on the loaded ledger" and aborts with exit 5 if it fails (`:1554-1557`). **Case:** the user types over a destination with an account the ledger never opens. That must be exit 5 with nothing recorded, but the described order has no ledger loaded at the parse, and the later use of `coa` is stated as the gate only. The brief's criterion 3 prescribes this order, and the unchanged diagram line `docs/design/architecture/diagrams/booking-run-sequence.mermaid:55` already had it, so this is not a builder slip. Decide whether these checks belong after step 1 (and the text should say so) or whether 0005 needs a follow-up.
- NEEDS-HUMAN [human] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`: criterion 4 (both diagrams render) is not confirmed here. `mmdc` with the brief's config exits 1 for both files because the sandbox blocks Chrome's startup (`socket() failed: Operation not permitted`). This is an environment limit, not evidence against the patch. Both patched files do parse with the installed Mermaid library (sanitizer and DOM stubbed), and a deliberately broken copy of each fails. Still open: layout, especially the 14-line message at `:71`. Run the two `mmdc` commands on a host with a browser and look at the pictures.

## Evidence

- **No red→green test exists.** `gate-logs/C4-verify.log` reports exit 77, "patch ships no test", as the brief expects for a docs-only change. The passing `gate-logs/C4-ci.log` covers lint, links, typos and the unchanged code; nothing in it checks what the diagrams say.
- **The greps are weak, as the brief admits.** `still the only candidate` counts 1 before and 1 after the patch; it passes only through the "names the exceptions" alternative, which I confirmed by reading. The `corr --> docs --> cls --> disp` count goes from 1 to 0.

## Attempted to refute, could not

- **Step 6 message** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): it carries all three parts of 0005 `:1951-1957`. The claim is now scoped to the source account, and to its currency where the account has several, matching 0005 `:1488-1491`. A second leg of the same entry is no longer ruled out.
- **Flow order** (`docs/design/architecture/diagrams/c4-container.mermaid:43`): search, bills, classifier, FX-leg gate, pairing, disposition, batch gate, staging, as criterion 2 asks. The gate and the pairing are separate nodes.
- **Ledger inputs lost in the split** (`docs/design/architecture/diagrams/c4-container.mermaid:53-55`): the search, the gate and the pairing each have their edge from the reader again.
- **Typed-over rows** (`docs/design/architecture/06-runtime-view.md:393-398`): exit 5 for an excluded row with a typed-over posting, and queueing with the edit kept for an edit that alone makes the currency unknown, agree with 0005 `:1273-1281` and `:1237-1241`.
- **Scope:** only the three files named in criterion 5 changed.

<!-- pdca:leaf-complete -->
