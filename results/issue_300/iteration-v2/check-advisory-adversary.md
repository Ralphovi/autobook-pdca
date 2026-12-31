# Adversarial review: entry-format v1 (iteration 2)

**Result: I could not refute the specification.** One gate red and one stale sentence need a human. Neither is a defect in `v1.md`.

## Findings

- NEEDS-HUMAN [human] — **The C4 red comes from the new file being untracked, not from a broken link.** The gate reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker resolves links against `git ls-files` only (`.github/docs-check/docs_links.py:29`, "it must be a tracked file"), and in the target `docs/design/specs/entry-format/v1.md` is `??`.
  - I reproduced the red in the target (186 links, 1 broken). In a scratch copy with only `git add` of that file, the result is 198 links in 45 files, 0 broken, and `docs/tools/lint_docs.py` is OK.
  - `gate-logs/C4-ci.log` shows every other session green, tests included (3196 passed).
  - Another Do round cannot fix this: the previous round was already rebuilt for the same red. The gate has to run with the new file in the index. I did not run the full `nox -s gate` with it tracked, so one such run is still needed before accepting criterion 5.
- NEEDS-HUMAN [human] — **The architecture document still says this specification does not exist** (`docs/design/architecture/05-building-block-view.md:2273-2276`: the exact bytes "get a specification under `docs/design/specs/` when the writer is built"). After this patch that is out of date. Criterion 5 of the brief allows exactly two changed files, so the builder may not fix it here. Decide between a follow-up and widening the scope by one line. Low severity.
- Note, no action required: `docs/design/specs/entry-format/v1.md:284-285` says that where the undone entry stood at the end, "the file then ends with a blank line". That fails if the user deleted the blank line before the entry: header, E1 directly after it, undo E1, and the file ends with the last `option` line. R10's table still gives the right separator (one LF), and lines 37-39 already exclude user edits, so no byte rule or vector is affected.

## Refutation attempts that failed

- **Rules against vectors (criterion 3b).** I wrote my own renderer from *Requirements*. H1, H2, E1 to E11 and A1 to A7 all match byte for byte. For H3 and H4 I checked only that the files load, not the read or rewrite result.
- **Vectors against Beancount (criterion 3).** Loaded with Beancount 3.2.3 from PyPI, included from a main file with renamed roots. E1 to E11 load without an error, and date, flag, payee, narration, metadata, accounts and amounts equal the input. The A1 to A7, H3 and H4 files also load without an error, the CRLF ones included. H2 was only parsed on its own. I used Beancount's loader directly, not the project's reader.
- **Inputs meant to break R5.** Every code point from U+0000 to U+10FFF except surrogates in one narration, U+0000 alone and leading, 300 line breaks, 200,000 characters, leading and trailing spaces, a trailing backslash in both texts, and an empty document URL. Each loaded as one transaction without an error, with payee and narration equal to the input.
- **The two points sent back last round in the specification.** E10 now has only non-zero parts (4 and 1 cents), and the zero case is a separate two-posting vector, E11. R10's sentence on an entry appended after an undo is now limited to an undone entry at the end of the file.
- **References.** Every relative link and `#fragment` in `v1.md` resolves to an existing heading, and no reference is unused or undefined.
- **Red on the base.** `docs/design/specs/entry-format/v1.md` is absent from the base commit, as the brief states. C4-verify `unverifiable` (exit 77) is the outcome the brief expects for a docs-only patch.

<!-- pdca:leaf-complete -->
