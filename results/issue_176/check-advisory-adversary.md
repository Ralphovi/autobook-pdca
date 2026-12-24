# Adversarial review: issue 176, skip-malformed-paperless-metadata (iteration 5)

**I tried to refute the evidence, the fix and the sign-off conformance, and could not.** There are no NEEDS-HUMAN findings. The two notes at the end need no action.

I worked on a scratch copy of the pre-fix base plus `patch.diff`, which matches the target source. I ran only the three bundle test files, not the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.

## Refutation attempts that failed

- **Red→green proof.** It reproduces: 250 pass with the patch, and 18 of 250 fail with only the `src/` hunks reverted, with no collection errors. That matches `gate-logs/C4-verify.log`. The patched files also pass on Python 3.11 and 3.13. The client tests run the real `PaperlessClient` over the loopback server, not a copy of it.
- **Weak tests.** I made eleven single mutations of the production code, and every one turned at least one test red:
  - the brief's own (B1) mutation in `_invoices`, now caught by `tests/test_bill_matcher.py:868`;
  - `forms_in_range` removed at `src/autobook/pipeline/trial.py:781`, which was the iteration 2 finding;
  - each of its two date bounds dropped, and each made exclusive (`src/autobook/pipeline/bill_matcher.py:516`);
  - `parse_constant` removed, a non-200 status turned into a skip, and the skip left uncounted (`src/autobook/pipeline/paperless.py:568`, `:566`, `:497`);
  - `already_linked` no longer carried from month to month, and metadata asked for before the total is judged.
- **The single read changes a monthly result.** I compared `linkage` with a version that reads paperless once per month, as the base did. Over 400 random synthetic worlds the two reports were identical every time (230 paired and 51 ambiguous rows in total). The worlds had shared checksums, both document kinds, malformed documents and rows across six months.
- **The sign-off's narrower rule is not met.** It is. An array, a string, `null`, a missing key, `""`, a number and a boolean are skipped and counted. An HTML page, an empty or truncated body, and `NaN` or `Infinity` stop the read with `PaperlessError` (`src/autobook/pipeline/paperless.py:568`). The `answer-metadata` abort row is kept (`tests/test_paperless.py:1020`).
- **Stale citations in the threat model** (the iteration 1 finding). All four line numbers at `.oss-scanner/threat_model.md:940-942` that this patch changed are exact on the patched source.

## Notes, no action needed

- **The `NaN` case is a new abort, not today's behaviour.** The sign-off says such a body stops the read "as it does today". On the base, `json.loads` accepts `NaN`, so a body with a valid checksum and a `NaN` elsewhere was matched. The three `nan`/`infinity` tests are red before the fix for that reason. The patch does what the sign-off asked for; only the "as today" premise is wrong.
- **One kind of valid JSON still stops the read.** A body with an integer literal of 5000 digits raises `PaperlessError`, because Python limits integer conversion and `json.loads` raises `ValueError` (`src/autobook/pipeline/paperless.py:568`). By the wording at `docs/design/architecture/05-building-block-view.md:957`, a numeric `original_checksum` of that size should be skipped. It fails loudly and I know of no way paperless would send it, so it is not worth a rebuild.

<!-- pdca:leaf-complete -->
