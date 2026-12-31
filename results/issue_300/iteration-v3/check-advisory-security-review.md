**Attacker-reachable inputs this diff touches:** none in running code (docs only). As the contract the writer (#38) and undo (#39) will be built to, it governs one untrusted input, **counterparty text** (OFX `NAME`/`MEMO`), which may reach an entry's payee or narration (which text goes where is open, #106). The document URL and the root names are quoted by the same rule.

## Findings

- NEEDS-HUMAN [human] — **Low (nearest fit; the scale has no entry for narration text)**, `docs/design/specs/entry-format/v1.md:182`: R5 writes every control character outside its seven escapes, and every bidi control, raw into the ledger. **Input:** the memo, controlled by anyone who pays or bills the user. **What goes wrong:** the review file shows U+FFFD for such a character (`docs/design/specs/review-file/v1.md`, R11), so the user approves a line that differs from the narration written. The threat model puts "a review file that shows something other than what is written" in scope. The raw character can also reorder the displayed line in an editor (U+202E) or be acted on by a terminal (U+001B). **Shown by:** the spec's own vector E9, with narration `A\u0000B\u001bC…F\u202eG`, which loads without an error with those characters intact. Account, amount, currency and date are unaffected, and no entry can be forged this way. The spec discloses this as open question 8 (`v1.md:725`) and names the alternatives: replace the characters as the review file does, or queue the row. It is a design choice to confirm before #38 is built, not a builder defect. If an earlier round already deferred this point, treat it as the same item.

No other finding.

## What was checked

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3, installed in a scratch environment. All data was synthetic.

- **Vectors E1 to E11:** the rendered bytes equal the stated bytes. Each loads as one transaction with no error, and with the input's payee, narration, ID, document URL, accounts and amounts.
- **Breaking out of the quoted text (R5):** no attempt succeeded. Each narration loaded back exactly, as one transaction, with no extra directive. Tried:
  - a quote followed by a complete forged entry with its own `autobook-id`, separated by LF, CR, U+0085 or U+2028;
  - a backslash before the closing quote, and one or three trailing backslashes;
  - NUL at the start, at the end and before a quote;
  - injected `include` and `plugin` lines.
- **Control characters:** each of U+0000 to U+001F and U+007F to U+009F, in payee and narration, loads back as itself.
- **Size:** a narration of 1,000,000 characters and one of 198,000 escaped characters both load correctly.
- **Span and undo (R9, R10), by reading:** a line ends at LF only (`v1.md:60`), and R5 leaves no raw LF in a text. A memo therefore cannot add a line to a span or move its end. #39 must split on LF only, not on Unicode line breaks.
- **Money (R8), by reading:** the text is made from integer cents with no float, and every posting has an explicit amount and currency.
- **Store line (R3), by reading:** it is read from line 1 only and compared exactly; any other form is refused. Memo text cannot reach line 1, because entries are only appended.
- **Privacy, by reading:** the vectors use synthetic names and `paperless.example`. No IBAN or credential appears.
- **Test coverage of the hostile case:** E8 and E9 cover escaping and raw control characters, and require the loaded text to equal the input. That is enough for a specification.

Not executed: vectors H1 to H4 and A1 to A7, which I only read. The failing `C4-ci` gate is a broken-link report for the new file (`gate-logs/C4-ci.log`), with no security bearing.

<!-- pdca:leaf-complete -->
