# Adversarial review: review-file-spec-open-rules

All paths are in `$PDCA_TARGET`; `v1` is `docs/design/specs/review-file/v1.md`.

## Refuted

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:929-930`: **L4 now accepts `u` on the row's own entry when the review is older than the edit that lost it.** L4 says a line holds a possible entry "where the loaded ledger holds one with an identity in the line's `entries`". The line of the lost entry holds only the old identity, which by definition no longer resolves. So it holds no possible entry, and neither bullet of L4 (`:913`, `:915`) reaches it.
  - **Case 1, a match:** U3 is written, the user edits F's narration, and U3 is saved with `u` on F's own line, `9a0b1c.m3c5e7a9b1d24`. Before this patch it exits 5 ("on every line"). Now it is accepted: F is in `shown.settlement` and the offer is `full` (C193 says only L4 stops this file).
  - **Case 2, a create:** U4 is written, the user removes D's `autobook-id`, and U4 is saved with `u` on D's line. The outcome is the same.
  - **Why it matters:** the file records the row's own entry as unrelated to the row. If the user then undoes the edit, identity and fingerprint match again and the judgement covers the own entry. R5 makes `-` on that line end no coverage (`:1528-1538`), so the user cannot clear it while the row is `unverified`. It also contradicts L4's own reason ("does not guess", `:917`) and question 52 (`:3284`).
  - **Why the cases miss it:** C196 (`:2871`) saves the old U3 with `u` on Z's line only, and C195 (`:2870`) tests D's line only in a review written after the removal.
  - **Suggested fix:** also refuse `u` on a line whose recorded `entries` hold the own entry's identity, whether or not the ledger still holds it. R5 already uses that test for `-` (`:1528-1536`). Add the two stale-review files to C195 and C196. Criterion 1 of the brief says `u` aborts "only" on a line with a possible entry, so sign-off should know that this clause goes slightly past its wording.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:873-874`: **the decide table does not list the new case C248.** The *Cases* column holds "the cases that show it". C248 (`:2912`) shows two rows: `unverified` with an edit gives exit 5 (`:873`, which lists C174, C175, C243), and `unverified` `create` with Same `yes` is a reapproval (`:874`, which lists C13, C45, C46, C179). Add C248 to both.

## Note, no action asked

- `docs/design/specs/review-file/v1.md:3374` and `:3427-3428` still leave gaps open "for a follow-up before #299", although the brief treats #299 as built. The text is older than this patch, and the brief keeps question 57 and this paragraph for #342.

## Attempted, could not refute

- **Evidence:** the three strings the brief names ("L4 is revised with it", "must be answered before D3", "does not have the exception yet") are in the base and gone after the patch. I re-ran `docs/tools/lint_docs.py` and `docs_links.py`: both pass. I did not re-run `nox -s gate`; its log (`gate-logs/C4-ci.log`) shows success. That gate checks form and links, not whether the rules agree, so it says nothing about the first finding. C4-verify is unverifiable (exit 77), as the brief expects for a docs-only patch.
- **C195 and C196 as written:** the outcomes agree with the table in recovery R6 (`docs/design/specs/recovery/v1.md:702-732`), the file rule for a create only included.
- **Stored destination:** R4 (`v1:1275-1285`), R11 (`v1:2030-2036`) and recovery R5 agree, and C248 has its three parts.
- **Order of the checks:** the seven steps (`v1:758-775`) agree with R13, C236, C249 and C250. The *Left open* item is gone.
- **Document hint:** no form is left as a rule, the length hazard is on record (`v1:2142-2146`), questions 44 to 49 are withdrawn, and nothing in `docs/`, `src/` or `tests/` still points to them.
- **Notes on the code:** questions 41, 43, 58 and 62 to 65 agree with `src/autobook/pipeline/decide.py`, `src/autobook/pipeline/review_file.py` and `src/autobook/cli.py` where I checked them, and chapter 5 names the same questions.

<!-- pdca:leaf-complete -->
