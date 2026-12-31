# Adversarial review: issue 196

I tried to refute R7–R13 by reading them against the renderer and the parser, and by running `write_review_file` and `parse_review_file` from the target on synthetic rows. One MUST in R11 is false for the code and is not recorded as a difference. One sentence next to it is incomplete. The rest held.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1498-1500` (R11) says the parser MUST take an account column left as written, "on a row line or a posting line of a split", to mean the staged account, "never the shown text read back". **The code does not do this once the user changes an amount of a proposed split.** `_destinations` then goes to `_written_split` (`src/autobook/pipeline/review_parser.py:492-495`), which reads every part's account with `_parsed(posting.account)` (`:564`) and never uses `_typed` (`:445-459`).
  - Reproduced with a rule split whose first part is `Ausgaben:Zero<U+200B>Width`, shown as `Ausgaben:Zero<U+FFFD>Width`. Only the two amounts were edited, the row was marked `a`, and both account columns were left as written.
  - Result: exit-5 error "no such account in the ledger". If the chart also holds an account with the shown name, the file is accepted as a create to **that** account, so the shown text is read back.
  - With the amounts untouched, the staged account is kept, as R11 says. `tests/test_decide.py:900` covers only that case.
  - Beancount cannot open such an account, so no money is at risk today. But R11 and C316/C317 specify exactly these accounts, and success criterion 3 wants every such difference under *Open questions*, where questions 37–42 do not have it.
  - Fix in this patch: limit the sentence to a split whose amounts and parts are as proposed, or keep the MUST and add an open question naming the parser's behaviour. No code change is in scope.
  - The same sentence also fails for a staged destination that is literally `(split)`: the unchanged file is refused with "a split row is missing a posting line" (`review_parser.py:483`). R11 itself considers destinations that read as a placeholder (`v1.md:1492-1496`), so the same edit should cover it.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1500-1501` (R11) says the parser MUST abort on a typed-over account the ledger does not have, and gives `(none)` as the only other value. `(split)` typed over an ordinary row's account is also legal: it starts a split the user writes (`review_parser.py:483`, `:495`; 0005 §12, *A split the user writes*). Reproduced: `(split)` typed over `Ausgaben:Rest`, with `.0`, `.1` and `.2` added, is accepted as a create. An independent parser built from R11 alone would refuse that file. Name `(split)` beside `(none)` and link 0005 §12.

## Minor, no action needed from the human

- `v1.md:1334-1336` (R7) lets a row or candidate line with no description end in `…` when its columns alone are over 4096 bytes. `v1.md:1436-1437` (R10) says such a line ends with its account. The renderer does the former (`review_file.py:631-642`). An "except as R7 allows" in R10 would settle it.
- `v1.md:1626-1628` says C300 to C322 all belong to #32 and #194, but C320 (`v1.md:2277`) applies only from D3 (#41) on.

## Attempted to refute, could not

- **Greps of criteria 1, 5 and 6:** 7, 0 and 0 on the patched tree.
- **R1–R6 unchanged:** their text is byte-identical to the base, and the patch removes or edits no existing case row. The four scripts of criterion 7 are not among the inputs and no row of `check-gates.json` runs them, so their exit codes are not confirmed here.
- **E7:** regenerated from synthetic rows, it equals the block in `v1.md` byte for byte.
- **R7:** cuts of ASCII, multi-byte and spaced names stay within 4096 bytes and between characters. Question 37 (`…` on a long posting line) reproduces.
- **R8, R9:** the header, ID form, look-up and the split between exit 3 and exit 5 match `review_parser.py:62-68` and `:333-396`.
- **R11 white space:** in this Python, `str.isspace` beyond R7's categories is exactly category Zs, as stated. "OFX `NAME`, the memo is not shown" is right (`statement_source.py:1479`), and corrects the brief's "payee and memo text".
- **R12:** the comment order, and no `FX gate:` line under a no-create offer, match the output.
- **R13:** the exit codes match `cli.py:510-594`, including exit 2 with the review already recorded when standard output fails.
- **Links:** every reference in `v1.md` is defined, and every relative anchor resolves.

## On the gate evidence

- `C4-ci` passing says nothing about whether the specification is true: no gate compares R7–R13 with the code. `C4-verify` is unverifiable, as the brief expects for a docs-only patch, so criteria 2 and 3 rest on review alone. The first finding is a miss of criterion 3.
- I did not re-run the test suite, because `beancount` is not installed here. The frozen `C4-ci` log shows 3192 passed. My probes needed only the renderer and the parser, which import without it.

<!-- pdca:leaf-complete -->
