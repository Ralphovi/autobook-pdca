Attacker-reachable inputs this diff touches: **memo/payee text from an OFX file** (the counterparty writes it; it becomes the narration or payee in R4/R5) and the **document URL** (R6). The dates, amounts and store UUID are also outside values. The patch is a specification only, so these are findings against the byte contract that #38 will implement, not against running code.

## Findings

- NEEDS-HUMAN [human] — **Low** (my placement: no booking, amount or account changes, and the scale has no entry for it). `docs/design/specs/entry-format/v1.md:182-184` (R5), confirmed as a choice in Open question 8, `:702`. **Input:** a memo or payee, written by anyone who pays or bills the user. **What goes wrong:** R5 requires every control and format character except the seven escaped ones to go into the ledger raw: U+0000, ESC and the bidi controls included. The review file shows the same characters as U+FFFD (`src/autobook/pipeline/review_file.py:78-82`), so the user sees `�` and approves, and the live character is written.
  - *NUL:* one memo makes common tools treat the owned file as binary. On a small synthetic entry with a NUL in its narration, `grep autobook-id` prints only "binary file matches" and `git diff --stat` shows `Bin`, not lines. Git decides this from the start of a file only, so there it depends on where the entry stands. This weakens the user's ordinary ways of checking what Autobook wrote.
  - *ESC:* `\x1b[8m` (conceal) in a narration can hide the text after it, posting lines included, in a terminal that honours it when the file is shown with `cat`. I did not test this in a terminal.
  - *Reachability, run:* the OFX memo `SHOP\x1b[8m \x00 \u202e` comes out of `read_statements` unchanged, and Beancount 3.2.3 loads such text without an error. So neither admission nor a load stops it. Whether it arrives in the narration also depends on #106 (raw memo or normalised token).
  - *Decision:* Open question 8 names the alternatives (replace, as the review file does, or refuse the row) and the binary-file effect. It does not mention the terminal effect or the difference from what the review showed. Replacing with U+FFFD would match the review, but the ledger would no longer hold the bank's exact text, and a read-back would have to compare with the replaced text. Vector E9 (`:563`) fixes the raw form, so it changes with the decision.

No other finding.

## What was checked

I wrote a renderer from R4 to R8 and loaded the results with Beancount 3.2.3, in a scratch environment.

- **Forged entry, metadata or directive:** no finding. A payee and narration of `X"⏎  autobook-id: "AB-…"⏎2026-07-14 * "Y\` stay inside their quoted texts: one transaction, both texts loaded back exactly. LF, CR, `"` and `\` are all escaped, in one pass.
- **Silent change of text:** no finding. Each code point U+0000 to U+02FF, and U+2028, U+2029, U+202E, U+FEFF, U+FFFF and U+10FFFF, loads back as itself, as do a text of 200 line breaks and one of 200,000 characters.
- **Vectors E1 to E10:** my rendering equals the stated bytes for all ten, and each loads with its input's payee, narration, dates, document link, accounts and amounts. I did not run H1 to H4 or A1 to A7 as vectors; I only read them.
- **Attacker-reachable cases in the vectors:** covered by E8 (quotes, backslash, line break) and E9 (control and bidi characters).
- **Money:** no finding. R8 builds the text from integer cents, with an explicit amount and currency on every posting.
- **Undo and append:** no finding. R9 limits the span to the entry's own lines, R10 changes no existing byte, and the definition of a line (LF only) means U+0085 or U+2028 in a memo cannot shift a span.
- **Store line:** no finding. R3 reads line 1 only and compares exactly; any other form is refused, so it fails closed.
- **Privacy:** no finding. The vectors are marked synthetic and hold no IBAN or credential; the document URLs use `paperless.example`.

The failing `C4-ci` gate is a docs link check (`docs/design/specs/README.md:21`, `entry-format/v1.md` reported as a broken link), not a security matter. The file does exist in the target tree, where git lists it as untracked.

<!-- pdca:leaf-complete -->
