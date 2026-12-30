Attacker-reachable inputs this diff touches: **none at runtime** (two Markdown files, no code). By contract, the specification carries OFX-derived text and amounts (`payee`, `narration`, `amount_cents`, `closing_balances`), the OFX identity behind a source hold, the paperless `document_url`, concurrent ledger edits, and the user's saved decisions. I reviewed it as the contract #37 will build.

**No finding.** No NEEDS-HUMAN item from this lens. All paths below are on the target; `v1.md` is `docs/design/specs/apply-in/v1.md`.

What I checked, against *What must hold* in `.oss-scanner/threat_model.md`:

- **Approval and exact write.** Only rows marked `a` are written (`v1.md`, R5). W54 compares date, accounts, amounts and currencies after the load, and W61 the balance movement. A `postings` list whose first posting disagrees with `amount_cents` passes W17, which reads only `postings`, but W54 rolls it back. No wrong amount survives.
- **Booked twice after a crash, refusal or re-run.** I tried this case: a user deletes an applied entry, re-applies the same file, and that batch is refused after its decisions were recorded. The review-file specification makes the same decision on an `applied` row a no-op (`docs/design/specs/review-file/v1.md`, R4 decide table), so `was_applied` is still true on the next run and W12 excludes the row again. `already_in_ledger` never marks a row applied (R9).
- **Transfers and `unverified` rows.** W33 to W35 search claim-blind or bounded only while the reconciled period is unchanged. W37 to W40 also count rows that already left the batch, so a queued side does not let the other book alone. W23 keeps its hold when the claimed identity is lost.
- **Partial batch and conflicts.** A failure in step 6 or 7 rolls back the batch or ends in `conflict`; it never settles row by row (R6, R11). Nothing is `created` or `matched` unless the outcome is `applied`. W06 repeats the symbolic-link check before every exchange back, and W51, W52 and W77 check the content and metadata around it.
- **Pre-image hashes.** `preimages.sha256` must be the hash a check saw, never one taken later (R8), so a displaced save cannot become the baseline.
- **Money.** Integer cents beside a currency, never a float or boolean. Decimal text is used only for reporting unevidenced postings.
- **Privacy.** The refusal message for a malformed document must name the field and must not repeat a value (R11), so no payee, narration or amount reaches a log that way. The paperless URL source refuses embedded credentials already (`src/autobook/pipeline/paperless.py:372`).
- **Examples.** I parsed all 42 JSON blocks. None holds a float, every create's postings sum to zero and start with the row's own account, amount and currency, and each `apply-out` lists the rows of its `apply-in`. The names are synthetic, and I found no IBAN-shaped string.

Considered and not raised:

- **One file can stop `apply` for every account.** A statement with a correction marker, for an account that was never configured, can record a hold that maps to no account, and `apply` then exits 2 (`v1.md`, R4 *The `hold` object*). It fails closed, is disclosed as open question 13, and `brief.md` records that the human decided to keep it.
- **Raw control characters in `narration`.** The entry format already decides how they are written (`docs/design/specs/entry-format/v1.md:185-192`), and which text becomes the payee or narration is deferred to #106.
- **Tests.** The patch ships none, because there is no code to exercise. The checks of R6 need their hostile cases when #37 builds the writer.

The failed `C4-ci` gate is not a security matter: the `docs` session reports `apply-in/v1.md` as a broken link while that new file is untracked. One `test-3.14` failure on the first attempt passed on the second.

<!-- pdca:leaf-complete -->
