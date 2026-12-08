# Adversarial review — issue_160 (ofx-parser-and-admission-core), round 7

Scope: the iteration-6 carry-forward (malformed closing tags, NAME/MEMO kept exactly, `--producer` not UTF-8, threat model), plus a fresh attempt at the whole-or-nothing invariant. All `path:line` references are to `$PDCA_TARGET`, which has the patch applied. `beancount` and `pytest` are not installed here, so I could not run `propose` end to end. Instead I ran `autobook.pipeline.statement_source` directly with `python3 -I`, since it uses only the standard library, together with the bundle's own `ofx_builder`. I judged the CLI and store paths by reading the code. The frozen `gate-logs/` cover the gated legs.

## Refutation attempts (none succeeded)

- **Malformed closing tags (C5, carry-forward 1)**, `src/autobook/pipeline/statement_source.py:641-644`, `:648-657`, `:673-679`. I tried 28 mutations of a well-formed file:
  - `</MEMO/>`, `</STMTTRN />`, `</MEMO/\n>`, `</OFX/>`, `</BANKTRANLIST/>`, `</LEDGERBAL/>`;
  - `</MEMO x>`, `</ MEMO>`, `</>`, a doubled `</MEMO>`, `</FOO>` with nothing open;
  - `<NAME>…</FITID>`, `<FOO>x</FOO/>` (an element of no profile, through the leaf-pair lookahead), `<FOO>\n<BAR>y</BAR>\n</FOO/>`;
  - `</MEMO\x00>`, `</MEMO >`, `</MEMO\x0c>`, `<MEMO\x0b>`, `<MEMO/>text`, `<![CDATA[…]]>`.

  Every one is refused with "does not parse as OFX", and the scan still keeps the closing balance. `</MEMO \n>` is the only variant accepted, and it is valid SGML. `<`, when followed by `>`, a digit, a space or `=`, stays text. That matches the profile rule the brief carried forward (iteration 5, item 2). Could not refute.
- **NAME/MEMO kept exactly (T5, carry-forward 2)**, `statement_source.py:757-766` (`_value`, `_LAYOUT` at `:155`), `:1021-1023`.
  - I compared closed and unclosed reads for 15 endings: space, NBSP, tab, leading space, CR LF inside the value, `"abc  \n"`, U+2028, U+3000, FF, VT, U+0085, NBSP only, and spaces only. All read the same.
  - An unclosed leaf loses exactly one line break and its `[ \t]` indent. An NBSP indent is kept (`x \n ` stays as written).
  - Nothing downstream trims. The only `.strip()` in `admission.py` or `staging.py` is on schema SQL (`staging.py:208`), and `staging.py:408-409` stores `line.name` and `line.memo` as read.

  The remaining difference: `<MEMO>abc\n  <NAME>` reads `abc`, while `<MEMO>abc\n  </MEMO>` reads `abc\n  `. That is SGML's own ambiguity, not a defect. The `test_ofx.py:95-105` test now asserts exact equality in both forms. Could not refute.
- **`--producer` not UTF-8 (carry-forward 3)**, `src/autobook/cli.py:221-245`. `_utf8` catches lone surrogates from `os.fsdecode` before anything is stored. The error says `--producer N is not UTF-8` (position only) and exits 2 through `_propose` (`cli.py:287-291`), so there is no traceback. The check comes after the names-no-FILE and repeat checks, and those messages also name only positions. A valid non-ASCII producer is still stored (`tests/test_admission.py:1977-1984`). Could not refute.
- **Threat model (carry-forward 4)**, `.oss-scanner/threat_model.md:47-64`. "Designed only / stub" for the store, `statement_source` and `admission` is replaced with what is built. The text matches the code: 0700/0600, refusal of another owner (`staging.py:184-190`) and of another schema version, and one `BEGIN IMMEDIATE` (`staging.py:217-230`). Could not refute.
- **Structural fuzzing of the whole-or-nothing invariant**, `statement_source.py:620-671`. 16,000 random insertions of 1 to 3 snippets (records, closing tags, correction markers, balance and list aggregates, `CURRENCY`/`CURSYM`, unknown elements, comments, stray text), at tag boundaries, in closed and unclosed files.
  - No accepted file ever had fewer parsed lines than `<STMTTRN>` start tags, lost a correction marker, or dropped its one `LEDGERBAL`.
  - A second run (6,000 mutants, 843 accepted) changed line data only where text went into a value: a `TRNAMT`/`DTPOSTED` that no longer parses, which `_content` rejects at `admission.py:460-466`, or a NAME/MEMO/FITID whose text was edited. No record was dropped or merged.
- **D4 single transaction**, `cli.py:305-314` and `staging.py:217-230`. The ledger load, a plugin's `SystemExit`, `KeyboardInterrupt` and `sqlite3.Error` all happen inside `store.transaction()` and roll back. The report goes out only after the commit. I found no path that commits per file.
- **Red→green evidence**, `gate-logs/C4-verify.log:10-18`, `:57766-57768`. Green: 503 passed. Red: 498 of 503 failed. The 5 tests that pass in the red leg are the last 5 in run order, which suggests `tests/test_skeleton.py`; I did not confirm their names, because the log shows only failure names. There are no setup or collection errors, so the inside-the-function-body imports hold.

  This is not a refutation, only a limit of the evidence: the red leg reverts all production code to the stubs. It shows the suite fails against the stubs, not that each iteration-6 regression test would fail against the iteration-6 code. My direct parser probes above fill that gap for carry-forward items 1 and 2. Items 3 and 4 I checked by reading the code (`cli.py:221-245`; `threat_model.md:47-64`), not by running them.

## Verdict

I tried to refute the four iteration-6 fixes and the whole-or-nothing invariant, by mutation, fuzzing and code reading, and could not. I raise no NEEDS-HUMAN item. My verdict on the end-to-end `propose` paths is based on reading the code, because `beancount` is not installed here. That is only a toolchain limit, the gated C4 legs ran them green, and it is not a doubt about the fix.

<!-- pdca:leaf-complete -->
