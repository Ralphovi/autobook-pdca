# Security review: entry-format specification (issue 300)

**Attacker-reachable inputs this diff touches:** the payee and narration text, which can come from an OFX `NAME`/`MEMO` written by a counterparty, and the document URL. The patch is documentation only and runs no code, but it fixes how #38 must write those texts into the ledger. Findings are therefore against the design.

**Result:** one finding, Low, for the human. I found no way for these texts to forge an entry, a posting, a metadata line or a directive.

## Findings

- NEEDS-HUMAN [human] — **Low** (my rating; the threat model's scale names no such case). `docs/design/specs/entry-format/v1.md:182` (R5), vector E9 at `:566`, open question 8 at `:724`. **Decide whether counterparty text may put raw control, line-separator and bidi characters into the ledger. The open question leaves out one measured cost.**
  - **Input and who controls it:** a payer or biller writes the memo. The built OFX reader keeps U+0000, U+001B, U+202E and U+2028 in `MEMO`. It also decodes `&#27;` to U+001B.
  - **What goes wrong:** R5 writes these characters unchanged.
    - *Not in the open question:* one such memo stops Beancount's own `bean-format` on the whole owned file. It exits 1 with an `AssertionError`. This happens for U+000B, U+001C to U+001E, U+0085, U+2028 and U+2029, because the tool uses `str.splitlines()`. Vector E9 contains two of them. The ledger still loads correctly and no booking changes.
    - *Already in the open question:* the user approves a review line showing U+FFFD while the entry gets the real character, and a terminal may act on U+001B. Amounts, accounts and dates are not affected.
  - **Concrete input:** the narration `MUSTER⟨U+2028⟩MARKT`, rendered by R4 to R8 after the H1 header, then `bean-format` on that file (Beancount 3.2.3).
  - **Choice:** keep the characters and add the `bean-format` cost to question 8, or write U+FFFD for them as Review file R11 does. The second makes the entry match what was approved, but the loaded text then differs from the statement's.

## What I checked, with no finding

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3.

- **Injection through quoted texts (R5):** every code point from U+0000 to U+02FF, plus U+2028, U+2029, U+202E, U+FEFF and a few others, was put in the payee, narration and document URL. So were 400 random mixes of quotes, backslashes, line breaks and control characters. Each file loaded as exactly one transaction with the texts unchanged and no error.
- **Large input:** a narration of 2,000,000 characters that all need escaping loaded without an error and unchanged.
- **Vectors:** E1 to E11 match my renderer byte for byte and load without an error. A1 to A7 match the R10 separator table. E8 and E9 cover the hostile text cases, not only the friendly path.
- **Money (R8):** amounts are made from integer cents, with no float. Every posting has an explicit amount and currency.
- **Forged line boundaries:** the conventions say only LF ends a line, and R5 escapes LF and CR. A memo therefore cannot fake an entry's span (R9) for undo, provided #39 follows that definition and does not use `str.splitlines()`.
- **Store line (R3):** only line 1 is read and it is compared exactly. Text elsewhere in the file cannot supply a store UUID, and any other form is refused.
- **Privacy:** the examples use synthetic data. Whether the raw memo becomes the narration is left open in #106, and this patch does not decide it.

**Not checked:** the writer, the read-back and undo are not built, so nothing could be tested end to end. I read H1 to H4 but did not run H3 or H4.

<!-- pdca:leaf-complete -->
