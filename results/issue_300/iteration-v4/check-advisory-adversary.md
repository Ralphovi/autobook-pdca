# Adversarial review: entry-format spec v1 (#300)

**Result:** no wrong byte, vector or measured claim found. Two items need a human. Neither is fixed by another build round.

- NEEDS-HUMAN [human] — **The red C4-ci gate is a harness fault, and another Do round cannot clear it.** `gate-logs/C4-ci.log:304` reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker takes its file list from `git ls-files` (`.github/docs-check/docs_links.py:291`), and the gate runs with the new file untracked (`?? docs/design/specs/entry-format/`).
  - I ran the same script against a scratch copy of the index with `git add -N` on that one file: `198 relative links in 45 Markdown files, 0 broken`, exit 0. With the real index it exits 1.
  - Every other session passed in both frozen attempts: fmt, lint, types, test, licences and typos. `typos` walks the file system, so it did cover the untracked file.
  - The carry-forwards of rounds 1 to 3 all name this failure as an implementation finding. It is not one: any patch that adds a document and links it fails the same way.
  - Decision needed: have the harness index new files before the gate, or run `nox -s gate` once with the file indexed and sign off on that. I did not run the full gate myself.

- NEEDS-HUMAN [human] — **The R9 span breaks the ledger when undo meets an entry the user extended after its last posting.** `docs/design/specs/entry-format/v1.md:261` ends the span at the LF of the last posting line and calls it "what undo removes". 0005 §10.5 says an entry the user edited "is still removed" (`docs/design/proposals/draft/0005-beancount-ledger.md:2402`).
  - Failing case: E1 with the line `    note: "user"` added under its last posting. That file loads cleanly. With the R9 span taken out, the `note` line is orphaned and Beancount 3.2.3 reports `syntax error, unexpected INDENT`. An indented comment line in the same place fails the same way.
  - R9 leaves finding and removing the span to #39, but it fixes the span's end itself, so #39 cannot remove the extra line without departing from R9.
  - Tagged `[human]` because the brief dictates this definition (criterion 1). Possible answers: say that R9 defines the span *as Autobook wrote it* and leave edited entries to #39, or extend the span over the indented lines that follow. No vector changes in either case.

## Attempted to refute; could not

- **Rules against vectors (criterion 3b).** I wrote a renderer from the *Requirements* section and ran it on the inputs in the document. H1, H2, H4, E1 to E11, A1 to A7, S1 and S2 match byte for byte, and all five H3 readings match (`docs/design/specs/entry-format/v1.md:312` onwards).
- **Vectors against Beancount (criterion 3).** I loaded every entry and every resulting file with a freshly installed Beancount 3.2.3, through an `include` with matching root names. There were no load errors, and each of E1 to E11 loads with exactly its stated date, flag, payee, narration, metadata, accounts and amounts. This used plain Beancount, not the project's reader.
- **R5 escaping.** I put 12 hostile texts in turn into the payee, the narration and the document URL, among them a trailing backslash, U+0000, U+001A, a BOM, a noncharacter, 300,000 characters and 100 line breaks. All came back unchanged.
- **Measured claims.** The escape behaviour in R5 and the list of characters that stop `bean-format` (open question 8) are both correct as written.
- **R10 edge cases.** A file ending in a lone CR, and one ending in an unterminated line of spaces after an entry, both load correctly after an append. The round 1 defect in the after-undo sentence is fixed.
- **Contradiction with 0005.** The passages quoted from §10.1, §10.2, §10.5 and §11.1 are accurate, and #106 and #107 are left open as required.
- **Red to green.** `C4-verify` is UNVERIFIABLE because the patch ships no test, which the brief expects. It is not evidence against the patch.

<!-- pdca:leaf-complete -->
