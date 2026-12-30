# Adversarial review: issue 196, review-file-spec-base-grammar

**Result: not refuted.** One gap in the recorded differences needs another edit. I replayed most of C300 to C346 against the real `write_review_file` and `parse_review_file` at `$PDCA_TARGET`, and every replayed case gave the outcome the specification states.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1556-1558` (R10, *A split*) lets the user write a split on any row with the offer `full`. Proposal 0005 §12 excludes "an FX-gated row" (`docs/design/proposals/draft/0005-beancount-ledger.md:2991-2992`), and R10 links that section without naming the difference. **Concrete case:** a row queued as a possible FX leg (`fx_ground`, the row's own ground) gets the offer `full`, not `fx_confirmation` (`v1.md`, *Conventions*, item 4, and C107; `src/autobook/pipeline/review_file.py:351-361`). I rendered such a row with an `FX gate: Aktiva:Bank:Pfundkonto GBP: no rate` comment, typed `(split)` over its account and added `.0`, `.1` and `.2`. The parser accepted it at `a`, `?`, `s` and `x`, and `a` decoded to a create. C342 (`v1.md:2506`) tests only the offers `fx_confirmation` and `no_create_multi`, so a reader would take the 0005 exclusion as fully enforced. The parser's own comment says "not FX-gated" too (`src/autobook/pipeline/review_parser.py:88-90`). R10 does describe the code correctly. What is missing is the record: "FX-gated row" can mean only a row the gate holds back, or also one it queues. Fix: add an open question that states what the code does and that this reading of 0005 is not decided, and add the `full` FX-ground row to C342. Do not choose an answer.

## Notes, no action required

- `v1.md:1622-1628` (R11, *What only a create checks*) does not say that an `applied` row is exempt. The code skips these checks there (`src/autobook/pipeline/review_parser.py`, `_decision`: `kind == "create" and row.status != "applied"`). Example: a retry with `a` on an `applied` row whose account has left the ledger is accepted by the parser. The text limits the rule to where `a` "records a create (R4)", and R4 calls that retry a no-op (C14, C151), so it can be read correctly.
- Criterion 7: its four scripts and the pin input are not in this bundle, so I could not run them. As a partial substitute I compared base and patched `v1.md`. R1 to R6, the case rows C1 to C209 and the examples E1 to E6 are byte-identical. This supports the purpose of the first three scripts but does not replace their logs.

## What I tried to refute and could not

- **The red→green greps.** Criteria 1, 5 and 6 print 0, 2 and 5 on the base and 7, 0 and 0 on the patched tree, as the brief says. `gate-logs/C4-verify.log` is exit 77, which the brief expects for a docs-only patch. The green `nox -s gate` says nothing about whether the prose matches the code.
- **E7.** Rebuilt from five synthetic rows, the renderer's output equals the example character by character, also with the rows handed over in another order.
- **R7 and R8.** Byte order mark, CRLF, tab, invalid UTF-8, missing final LF, lines of 8192 and 8193 bytes, files of 4,194,304 and 4,194,305 bytes, every header variant of C304 and C305, the cut at 4096 bytes for one-, two- and three-byte characters, and C334's 4109-character account.
- **R9.** Reversed lines, malformed, unknown and duplicate IDs, missing parents, the 7-character IDs of C308, and the unlisted-row case C338.
- **R10 and R11.** The amount spellings of C317, the user-written splits of C318, C336, C339, C340 and C342 (but for its `no_create_multi` and trade-line variants), the source account and Equity at all four statuses (C335), homoglyphs, escaped accounts (C321 to C324), trade lines (C344), the deleted account (C345) and the closed source account (C346, parser result only).
- **R12.** The comment order with and without a no-create offer (C326), the joined candidate comment (C327) and the orphaned row with a proposed split (C343).
- **R13.** All six precedence pairs of C332 gave the stated exit code and line.
- **Links.** Every reference-style link in `v1.md` is defined and used, and every anchor into a local file resolves.

**Not replayed:** cases that need the full command, staging or a ledger (C303, C306, C331, C333, C337), and C329, which applies only from D3 (#41) on. Many command-level tests fail in this sandbox, so for these I rely on reading the code and on `gate-logs/C4-ci.log` (3192 passed).

<!-- pdca:leaf-complete -->
