# Advisory security review — issue_160 (OFX parser, admission core, staging, `autobook propose`)

**Inputs this diff touches that the threat model treats as untrusted:** OFX file contents (item 1: memo, name, FITID, amounts, dates, currencies, balances, account identity, markup), the producer string and the original checksum (item 2), and the FITID as a line identity (item 3). The ledger is only *read*, through the existing reader (item 4, unchanged). Trusted inputs that are also touched: the user's config file (`$XDG_CONFIG_HOME`) and the staging store location.

## Findings

No finding at any severity on the threat model's scale. Below is what I checked and why each item holds.

- **Statement lines and amounts come only from the OFX file, as exact money.** `src/autobook/pipeline/statement_source.py:1023-1045` (`_cents`) accepts ASCII digits only (`:171`). It builds a `Decimal` from the string and decides whole cents in a context sized to the value, with `Inexact`/`Rounded` trapped. No float is used, and amounts outside signed 64-bit range are flagged. `src/autobook/pipeline/admission.py:477-497` rejects the whole statement for a missing, invalid, fractional or out-of-range amount. `src/autobook/staging.py:290-305` sums in Python, not with SQLite `sum()`. The fixture builder (`tests/fixtures/synthetic/ofx_builder.py`) has no floats; its decimal literals are strings. No finding.
- **A statement is admitted whole or rejected whole, with no line-level fixes.**
  - `admission.py:211-224` stages a statement by one `store.admit` call, inside the call's single `BEGIN IMMEDIATE` transaction (`staging.py:232-245`, `src/autobook/cli.py:323`).
  - Every rejection reason (`admission.py:60-91`) is fixed text, and no rejected file stages a line.
  - Correction or reversal markers reject the whole statement (`:364-365`). On a bank-ID source, a missing or duplicate FITID rejects it (`:588-593`), and so does a FITID already staged (`:615-619`).
  - Those three checks fail closed, as D1 decided. Repeated once-only elements, out-of-place elements and mixed-case tags refuse the file instead of letting the first value win (`statement_source.py:562-577`).
- **Hidden lines and hostile markup.** A record is staged only if it is closed (`statement_source.py:1113-1117`), and a file with any unclosed element is `broken` and refused (`:742-750`, `:1217`). So no record is silently dropped from an admitted statement. Markup that is not a valid tag inside `NAME`/`MEMO` is a syntax error, never text (`:700-709`). A correction marker hidden in such markup still raises a hold. Entity decoding (`:476-484`) excludes NUL and surrogates and decodes only once.
- **Crash or hang reachable from a statement file.**
  - Nesting is capped at 40 levels (`:178`, `:784-843`), so a deep file grows neither the stack nor the cost of a closing tag.
  - Comment, header and markup scanning is linear: an unterminated `<!--` jumps to EOF (`:717-723`), and the regexes at `:153-171` have no nested quantifiers.
  - I ran a 40-second mutation fuzz of `read_statements` and `scan` from a synthetic base statement, inserting markup, entities, invalid UTF-8, deep wrappers, NULs and huge digit runs. It made 389,275 inputs; 7,921 parsed, and **none raised anything but `Refused`**.
  - The date arithmetic in admission (`admission.py:385`, `:635`, `:678-684`) cannot overflow at `date.max`/`date.min`, because the EARLIER and overlap checks reject those cases first.
- **The same file or row booked twice.**
  - A file is skipped on its checksum only if it was **admitted** (`admission.py:152-155`); a rejected file is judged again.
  - Copies of one file in one call are grouped by checksum and judged once (`:144-147`).
  - The original checksum is used only to reject (`:358-363`), never to admit or skip, which matches threat-model item 2.
  - A changed copy of an admitted statement shares covered days with it and is rejected for overlap (`:611-614`). A FITID that collides with a synthesised `checksum:ordinal` key gives a per-file rejection, not an `IntegrityError` that would abort the call (`:615-619`).
- **Privacy, logs and output.**
  - Raw memos, names, the account identity and the producer go only to staging. Staging must be private (dir 0700, file 0600, same owner; `staging.py:165-196`).
  - Standard error carries only the file's position and a fixed reason (`cli.py:331`). The JSON report carries position, checksum, status and reason (`cli.py:333`).
  - Config errors never quote a value (`src/autobook/config.py:223-227`). Usage errors name positions, never paths or values (`cli.py:202-290`).
  - Nothing reaches a model backend, because the adapter is still a stub.
- **Ledger and boundary.** `propose` only reads the ledger, through the existing `reader` (`cli.py:146-176`). It writes no ledger file, starts no program, and imports neither `beancount` nor `ofxstatement` outside the ledger package. The new modules use only the standard library.
- **Writer lock.** Not built: `propose` relies on SQLite `BEGIN IMMEDIATE` instead. This is the settled D4 deferral to #38, recorded in `AGENTS.md`, so it is not raised here.
- **Tests cover the hostile cases, not only the normal path.** `tests/test_ofx.py` and `tests/test_admission.py` cover:
  - hostile nesting and the depth limit;
  - truncated and invalid-UTF-8 files, still scanned for holds;
  - markers hidden in invalid markup and in comments;
  - repeated or out-of-place elements;
  - non-ASCII digits, 30+ digit amounts and out-of-range amounts;
  - FITID and synthesised-key collisions;
  - copies of one file with disagreeing producers or originals;
  - nothing private on stderr or in stored reasons (`test_admission.py:2438`);
  - store permissions;
  - rollback of the whole call (`:2380`, `:2414`).
- **Gate evidence.** C4-ci passed. Its only skip is the known GnuCash-era leftover `tests/book/test_testenv_book.py` (`gnucash` not importable), which is a documented known gap. C4-verify was red without the fix (547 of 552 failed) and green with it.

**Note for future work, not a finding against this diff.** `NAME`/`MEMO` are staged verbatim with numeric references decoded (`statement_source.py:476-484`, `:775-782`). By design, this lets a counterparty put newlines, ANSI escapes or bidi-override characters (for example a memo `x&#10;AB-... a Expenses:Y`) into staging. Nothing renders them today. The review-file writer and parser (designed only, threat-model item 5) must take row structure from the parser and escape or neutralise these characters when they print memo text. That belongs to the review-file work, not this patch.

<!-- pdca:leaf-complete -->
