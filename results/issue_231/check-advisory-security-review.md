Attacker-reachable inputs this diff touches: the **payee/memo text** echoed as a row or candidate line's description (controlled by whoever sends the payment). It also touches the **account names** from the ledger, which only set the column widths and are the user's own. Both pass through `_fitted()` (`src/autobook/pipeline/review_file.py:654`), whose output `autobook decide` parses back.

**No finding.** The patch closes a self-inflicted refusal, where `review-file` wrote a file that `decide` rejected. It opens no new path from memo text to a booking.

What I checked:

- **Can a memo forge or shift a column through the new early return (`src/autobook/pipeline/review_file.py:663`)?** No. The return is taken for a blank description, where the line is `columns` with trailing white space removed. Any non-blank description takes the same path as before.
- **Can a memo pass as "blank" but still leave something on the line?** No. `_shown()` replaces control, format and separator characters with U+FFFD before `_fitted()` sees them (`src/autobook/pipeline/review_file.py:471`). I called `_fitted(columns, _shown(c))` for every character Python counts as white space, plus U+200B, U+FEFF, U+2800 and U+3164, with short and with over-length columns. Each either left the line ending exactly at its account or still showed a visible mark (or the character itself) in the description's place.
- **Is a cut description still marked?** Yes. ASCII, multi-byte and white-space-padded descriptions, with columns of 10 to 4200 characters, gave one description token at most. When text was cut, the line ended in `…`, so the user can still see the cut.
- **Can a longer line get past the parser's limits?** No. The 4 MiB and 8192-byte checks still run on the whole encoded file (`src/autobook/pipeline/review_file.py:771`), so an over-limit review is still refused and nothing is recorded.
- **Is the parser any looser?** No. The patch does not touch it. A posting line must still have exactly five columns (`src/autobook/pipeline/review_parser.py:322`), and row and candidate descriptions are still not read.
- **Do the tests cover the relevant cases?** Yes. They cover a split through `review-file` and `decide`, with the approved parts compared to the staged ones, a candidate's posting line through the parser, and empty, space-only and Unicode-white-space descriptions (`tests/test_decide.py:1637`, `tests/test_decide.py:1672`, `tests/test_decide.py:1697`). `gate-logs/C4-verify.log` shows these five red without the fix and green with it. The fixtures are synthetic.
- **Is the threat model edit accurate?** Yes. The new sentence (`.oss-scanner/threat_model.md:722`) matches the code and relaxes no rule or severity.

Limits of this review: I ran `_fitted()` and `_shown()` directly. I did not re-run the test suite, because `beancount` is not installed for the Python available here; for test results I rely on the frozen gate logs.

<!-- pdca:leaf-complete -->
