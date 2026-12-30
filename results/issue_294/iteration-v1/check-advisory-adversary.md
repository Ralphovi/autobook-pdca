# Adversarial review: issue 294, review-spec-user-splits

I could not refute the core of the patch. I found one narrow gap in the display conditions and one consequence the human should confirm.

**What I ran.** The patch ships no test, so there is no pytest red→green to repeat (`gate-logs/C4-verify.log`, exit 77, as the brief expects). I ran the parser-side cases by calling the target's `parse_review_file` directly on synthetic rows. I did not run `nox` or the CLI (no `beancount` in this sandbox). For `nox -s gate` I rely on `gate-logs/C4-ci.log`, which shows it passing.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1942`: the display conditions check each part, but not that there are **at least two parts**. R10 requires two in a split the user writes (`v1.md:1881`). Failing case: the user has edited the earlier Autobook entry so that its source side is two postings (−600,00 and −400,00 EUR) against one loan posting of 1000,00 EUR. It still has three postings and its `autobook-id`, so 0005 §12 selects it. On a row of −1010,00 EUR every listed condition can hold, and the file shows `.0` and a single `.1` of 1000,00 EUR. Saved at `?` it aborts. With `.1` corrected to 1010,00 EUR and `a` it aborts again; I ran this, and the parser says "a split needs two parts or more" (`src/autobook/pipeline/review_parser.py:578`). So the first way out at `v1.md:1964` fails here unless the user also adds a posting line. This is the trap the condition was written to prevent. It is narrow, since it needs a hand-edited entry. Fix: add "it has at least two parts" to the conditions, and preferably a clause in C356.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1968` and C354 (`v1.md:2960`): for the loan instalment, the case the feature exists for, correcting the amounts and marking `a` **does not approve the row** once destination searches run. The principal part goes to a liability, which counts as one of the user's own accounts, so a changed amount changes the search (R3). I ran both variants of C354: without `shown` the create is approved; with `shown` for `Passiva:Darlehen:Haus`, `approval` is `None` and the row stays `pending`. The variant that approves needs a review record without that search, although R2 has a split's legs into own accounts searched. In practice each such instalment therefore needs two reviews, while 0005 §8.1 says only "the user corrects the amounts and saves". The patch states this correctly and it follows from the existing R3, so it is not a builder error. But neither question 59 nor 60 (`v1.md:3506`, `v1.md:3515`) lists it as something to confirm. Please decide whether two passes are acceptable.

## Minor, no decision needed

- `v1.md:1925`: "MUST show the previous split **only** on a queued row for which all of this holds" says where it may appear, not that it must appear there. Only C352 requires it to be shown at all.
- C356 (`v1.md:2962`) gives the account column for its first two files but not for the third, the `approved` row. A test can check that the `previous_split` comment is absent and the status is `?`, but not what the row shows. The brief puts re-review display of other splits out of scope.

## Attempted and not refuted

- **Red on the base:** the base text has no `previous_split` and no C348. C347 was already taken there, so numbering from C348 is right although the brief says C347.
- **C348 to C351:** each exits 5 at the line the case names: `.0` for all three changes to it, `.1` for the zero part, and the row line for the one-cent miss, the closed account and the account that allows USD alone. C318 unchanged is accepted, so these do not fail for an unrelated reason.
- **C353:** aborts at the row line at `?`, `s` and `x`, and also at `a`.
- **C354 and C355:** the parser outcomes match the text, for both C354 `a` variants and for C355 at `a` and `?`. I did not run C354's deletion variant.
- **C352 and C356:** these describe output nothing builds yet, so they can only be checked by reading. The "as built" claim holds: the renderer rejects an unbalanced split (`src/autobook/pipeline/review_file.py:271`).
- **C331's list:** it includes every new case that refuses a file (C348 to C351, C353).
- **The §8.1 exception:** it stands beside the quoted sentence (`v1.md:1351`), as the brief requires.

<!-- pdca:leaf-complete -->
