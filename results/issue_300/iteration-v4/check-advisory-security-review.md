Attacker-reachable inputs this diff touches: **counterparty text** (OFX `NAME`/`MEMO`, threat model entry point 1), which R5 lets into the payee and narration of the owned file; the statement's **dates and amounts** (R4, R6, R8); and the owned file **as other writers leave it** (entry point 4: R3, R10). The patch is a specification only, so nothing is exploitable until #38 implements it.

## Findings

- NEEDS-HUMAN [human] — **Low** (the scale has no entry for this; Low is the nearest, because no account, amount, currency, date or row changes). `docs/design/specs/entry-format/v1.md:184`, the choice recorded at `:775`. **Input:** the `NAME` or `MEMO` of a statement line, written by anyone who pays or bills the user. **What goes wrong:** R5 writes every control character outside its seven escapes, and the bidi controls, raw into the ledger. The review file shows U+FFFD in those places, so the user approves a text that differs from the one written. Afterwards U+202E can make the entry read differently in an editor, ESC sequences reach a terminal that prints the file, and one U+0000 makes `grep` answer only "binary file matches". **Shown with:** `<NAME>MUSTER⟨U+001B⟩]0;x⟨U+0007⟩ ⟨U+202E⟩TKRAM⟨U+0000⟩⟨U+0085⟩Z</NAME>`. The built OFX parser (`read_statements`) returns this name with every character intact. For vector E9 (`:585`), Beancount 3.2.3 loads the entry without an error, and `bean-format` exits 1 on the file. **Decision:** open question 8 already lists this choice and its costs, so it needs confirming, not rebuilding. The safer option it names is U+FFFD, as in the review file; the price is that the loaded text no longer equals the input. Whether raw memo text reaches these fields at all depends on #106, so the two are best decided together.

No other finding.

## What was checked

Checks ran against Beancount 3.2.3 in a scratch environment, with synthetic data only.

- **Forged directives, metadata or postings from a memo:** not possible under R5. The narration `X"⟨LF⟩2026-01-01 open Assets:Evil⟨LF⟩  a: "\` loads as one transaction with that exact text, and no `open` appears. The trailing backslash and the quote are both covered by vector E8, so the vectors test the hostile case and not only the friendly one.
- **Rules against vectors:** a renderer written from R4 to R8 gives the exact expected bytes for E1 to E11. All of them load without an error, and payee, narration and `autobook-doc` equal the input.
- **Extreme dates:** an entry with a value date in year 0001, 1699, 2100 or 9999, or a booking date in 2100, loads without an error. A bank's sentinel date therefore does not make a batch fail to load.
- **Very long text:** a narration of 200,000 characters, and one of 200 line breaks, load without an error.
- **Money (R8):** the text is made from integer cents, no float takes part, and every posting has an amount and a currency.
- **Appending (R10, read only):** a file whose last line is an unterminated comment gets LF LF, so the comment cannot swallow the entry's first line. No existing byte changes.
- **Undo span (R9, read only):** no value can hold a raw LF or CR, so memo text cannot add a line to a span or fake its end.
- **Store line (R3, read only):** it fails closed. Any other form of line 1 counts as a mismatch and the run refuses with exit 2.
- **Privacy:** the vectors use placeholder names and `paperless.example` URLs, with no IBAN. The one merchant text, in E1, is copied from proposal 0005 §10.2.

<!-- pdca:leaf-complete -->
