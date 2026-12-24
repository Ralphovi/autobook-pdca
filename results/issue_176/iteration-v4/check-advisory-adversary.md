# Adversarial review: issue 176, round 4

**Result: I tried to refute the fix and could not.** No implementation defect found. One scope question for the human.

I ran the three bundle test files in a scratch copy of the target: 246 passed. I did not re-run the red leg on the reverted source; for that I read `gate-logs/C4-verify.log`. Instead I broke the fix one place at a time (below).

## For the human

- NEEDS-HUMAN [human] — **The patch changes how the linkage backtest reads paperless, which the brief does not ask for.** `src/autobook/pipeline/trial.py:764` and `:779-784` now read the bills once and match every month on that read, instead of one read per month plus a survey. That adds a public function (`forms_in_range`, `src/autobook/pipeline/bill_matcher.py:501`), a public field (`BillMatchReport.forms`, `:289`) and a rewritten method section (`docs/design/architecture/05-building-block-view.md:1956`). The brief's *Scope* names the reader, the two test checks and the listed texts only. The change came from an auto-iterated round-1 finding, and the brief records no human approval of it. It does close a real gap: without it, a document skipped only in a later month's read is not counted. I found no fault in it: the old and new `linkage` gave identical reports on 400 random synthetic worlds with a paperless that does not change (168 pairs, 60 ambiguous rows, 354 metadata skips). Decide whether it belongs in this PR or in its own.

## What I attacked, without success

- **Bodies that could slip through or abort the batch** (`src/autobook/pipeline/paperless.py:554-568`). An empty body, `null`, a bare string, a boolean checksum, a raw control character and a 5000-digit integer each skip that document only. JSON with a BOM or in UTF-16 is read correctly. A checksum of `" "` is accepted, but the `_str` rule is unchanged and the brief lists only `""`, so this is not a finding.
- **Errors that must still stop the read (A3).** Three mutations each turned tests red: every non-200 status skips, only a 404 skips, and `PaperlessUnreachableError` is swallowed. The last is caught by `tests/test_paperless.py:1127`, the others by the unchanged status test.
- **Skip counts.** Counting only the bill query, reading metadata before judging the total, and removing the `NaN` rule (`paperless.py:566`) each turned tests red. So did removing the skip from the fake.
- **The findings of rounds 1 and 2.** Reading once per month again fails `tests/test_linkage.py:348`. Passing all forms to every month fails `tests/test_linkage.py:393`. Making either end of the range exclusive fails `tests/test_bill_matcher.py:734`.
- **The finding of round 3.** The texts now say that a counted document can still be matched, and tests pin it in both the matcher and the report. I found no remaining claim to the contrary in the changed texts.
- **(B1) and (B2), which the red leg cannot prove.** The brief's own mutation (skip a form whose document already has a credit-note form) now fails `tests/test_bill_matcher.py:868`. With the added row left unpaired, the guard at `:193` fails all three cases with "the mixed read pairs no row".
- **Threat-model citations.** `paperless.py:437`, `:344`, `trial.py:972` and `:1395` all point at the right lines.

## Limit of the gate evidence

- **"Red without the fix (20 of 246 failed)" proves less than it sounds, but the conclusion holds.** Some reds come from a name that does not exist before the fix, not from wrong behaviour. For example, `tests/test_bill_matcher.py:734` fails on the missing `forms` attribute. `tests/test_linkage.py:393` is not among the 20: it guards the new single read and passes on the old code. The mutations above cover both.

<!-- pdca:leaf-complete -->
