**Attacker-reachable inputs this diff touches:** none in running code, because the patch changes four Markdown files only. The new specification does fix how #38 must write two untrusted texts into the ledger: counterparty text (payee and narration, from the OFX `NAME`/`MEMO`) and the document URL (`autobook-doc`). I reviewed those rules as if they were built.

## Findings

No findings.

## What I checked

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3 on Python 3.14, using synthetic data only.

- **Memo text forging an entry, a posting or metadata** (`docs/design/specs/entry-format/v1.md:165`, R5). The seven escapes contain it. In every case below there was no load error, no extra or missing entry, and narration, `autobook-doc` and `autobook-id` came back exactly as given:
  - every Unicode scalar value;
  - 60,000 random strings made mostly of backslashes, quotes, line breaks and control characters;
  - texts of up to 1,000,000 characters, and one of 5,000 line breaks;
  - a text ending in a backslash;
  - the memo `x"\n2026-01-01 * "forged"\n  Assets:A 1 EUR\n  Expenses:B -1 EUR\n; `, with real line breaks.
- **The hostile case has a vector.** E8 covers quotes, backslashes, line breaks and a trailing backslash; E9 covers the unescaped control characters. My renderer gave the stated bytes for E1 to E11, and each entry loaded with the stated texts.
- **Money** (R7, R8). Amounts are rendered from integer cents with no float, every posting has an explicit amount and currency, and the currency is taken from the statement, not assumed.
- **Writes outside the entry** (R3, R10; read, not run). Appending changes no existing byte. `init --rebuild` changes only the 36 UUID characters. A line 1 in any other form is refused (exit 2), so the one-store check fails closed.
- **Undo** (`docs/design/specs/entry-format/v1.md:263`, R9; read, not run). The span is limited to an entry the user has not edited. Edited entries are left to #39, with the orphaned-line hazard stated.
- **Privacy.** The examples use synthetic names, accounts and URLs. I saw no IBAN, credential or real memo.

## Known and already settled, not raised

- **Raw control and bidi characters** (`docs/design/specs/entry-format/v1.md:784`, open question 8). The review file shows U+FFFD where the ledger gets the character itself, and a terminal may act on U+001B. The sign-off in `brief.md` keeps this for the draft and has it settled with #106 before #38 is built. The specification states these costs.
- **The red docs gate.** `gate-logs/C4-ci.log` fails only on three links to the new file. The sign-off attributes this to a harness fault (added files are untracked). It has no security bearing.

<!-- pdca:leaf-complete -->
