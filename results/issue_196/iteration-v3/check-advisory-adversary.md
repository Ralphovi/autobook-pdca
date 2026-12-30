# Adversarial review: issue 196, review-file base grammar (iteration 3)

Two refutations landed. Both are wording defects in R11 where the specification contradicts itself or the code. Everything else I attacked held.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1596-1598` (R11, *A proposed account left alone*) contradicts `:1587-1589` in the same requirement. The first says without exception that a proposed account the user did not type "is not refused at `?`, `s` or `x`, not even where it is the row's source account or the ledger no longer has it". The second says every part of a split the user writes is held to the account rule, "one left as written included", "whatever the row's status".
  - **Failing case:** a proposed split of `-3,00 EUR` with parts `1,00` and `2,00`. The first part's proposed account is one the ledger no longer has. The user leaves both accounts alone, changes the amounts to `1,50` and `1,50`, and the row is `?`.
  - **Reproduced:** the unchanged file is accepted. The edited one exits 5, "no such account in the ledger", at `?`, `s` and `x`. With the source account as the proposed part it exits 5, "the destination is the source account", again at all three.
  - **Code:** `_written_split` checks every part whatever the status (`src/autobook/pipeline/review_parser.py:562-571`). A parser that follows `:1596` accepts files the reference refuses.
  - **Fix:** limit the paragraph to a row that is not split and to a split that is still the proposed one, and add the case. C324 tests only `a`, and C335 tests a proposed source account only on a row that is not split.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1557-1561` (R11, *Reading an account back*) is false for a destination that reads `(split)`, and *Open questions* does not record the difference. The text says an account column left as written on the line of a row that is not split MUST mean the staged account.
  - **Failing case:** the second row of C322 (`:2435`) with its destination named `(split)` instead of `(none)`. `review-file` writes `(split)` and `?`, with no posting lines.
  - **Reproduced:** the unchanged file exits 5, "a split row is missing a posting line". So one such row blocks the whole review. The `(none)` and `(orphaned match)` variants are accepted.
  - **Code:** `_destinations` treats a shown `(split)` as a split before it compares it with the staged account (`src/autobook/pipeline/review_parser.py:483`, `:495`). `review-file` does not refuse the row, because `_account_column` passes the name through (`src/autobook/pipeline/review_file.py:535-541`).
  - **Severity:** low. Beancount cannot open an account with that name, so it takes a wrong `proposed_account` in staging. But R11 and C322 already cover accounts that read as placeholders, and success criterion 3 asks for each code difference to be recorded.
  - **Fix:** state the exception in R11 and record it under *Open questions*. Choose no new behaviour.

## Attempted, could not refute

- **E7** is byte-identical to what `write_review_file` returns for those five rows, in either input order.
- **Cases run against the real renderer or parser**, exit codes and line numbers included: C300 to C305, C307 to C328 and C332, C334 to C336. The outcomes match, except that I did not build the FX-gated or multi-leg variants beyond C326. C330 was run only for a file without its column comment and with an added comment. These were library-level runs with typed facts, not runs of the command.
- **Cases only read, not run:** C306, C331, C333 and C337, which need the command and a loaded ledger. `beancount` is not installed for this interpreter. The code I read agrees with them (`src/autobook/cli.py:510-541`, `:854-881`; `src/autobook/staging.py:1105-1125`). C329 describes a form that is not built yet.
- **R13's order of checks** matches `_decode`, `_blocks`, `_check_parents`, `_decision` and `_check_matches`.
- **Iteration 2's findings** are fixed: the source account and Equity at every status, a posting line under a row that is not split, the 4096-byte target, the partial standard output, the U+FFFD qualification, and the homoglyph case.

## Evidence

- The greps of criteria 1, 5 and 6 give 7, 0 and 0 on the patched tree. R1 to R6 and every case below C300 are byte-identical to the base, which I compared directly.
- `C4-verify` is unverifiable because the patch is documentation only, as the brief expects. That is not evidence against the patch. `C4-ci` passing shows that links, typos and the existing tests are fine; it says nothing about whether the new text is true.
- The criterion 7 validators are not in this bundle and have no gate log, so I did not run them. The byte comparison covers the purpose of the first three. It does not cover the 0005 anchor check, though `docs_links` reports 0 broken links (`gate-logs/C4-ci.log`).

<!-- pdca:leaf-complete -->
