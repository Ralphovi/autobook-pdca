# Adversarial review: issue 208, held-match exception at `decide`

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` and `v1.md` is
`docs/design/specs/review-file/v1.md`, both in the patched target.

## Findings

- NEEDS-HUMAN [impl] — **The refusal in §8.2 is not limited to a file that keeps the match, so it also refuses the user's `x`, `s`, `a` or a new `m`** (`0005:1574-1579`). The sentence says "On a row not yet applied, the file is refused (exit 5) … where a further copy exists, where an entry of that identity has another review fingerprint …, or where the row (an `unverified` one included) is no longer `approved` with that match". It sets no condition on what the file decides for the row.
  **Failing case 1:** a review holds the match on Q. The user adds one more copy of Q, or edits Q, then marks `x` on the row in that file. By `0005:1574-1578` it exits 5. By the specification it is accepted and the row is `rejected`: the count and fingerprint checks cover only "a `match` decoded from a held match" (`v1.md:950-960`, `v1.md:1058-1060`), and `x` decodes to `reject` (`v1.md:763`, table row `v1.md:818`). C122 (`v1.md:2294`) shows this for a marked match: `x`, `s`, `a` and another `m` are all accepted after Q was edited, because "G2 checks the entry a file matches, not the one it gives up".
  **Failing case 2:** the held row has become `unverified`, and the same file carries `x` on it. `0005:1578` refuses the file, while `0005:1759-1763` and `v1.md:824` record a staging-only rejection.
  The wording also blocks a way out that the held-match comment must offer the user (`x` on the row, `v1.md:1044-1048`). Round 2 asked for this sentence to be narrowed "to decisions that record"; the patch exempted `applied` rows but not the other decisions.
  **Fix:** begin the sentence with the condition, for example "On a row not yet applied, a file **that keeps the match** is refused (exit 5) …", and say that `a`, `s`, `x` or an `m` on another line is decided as on any other row.

- NEEDS-HUMAN [impl] — **Low severity: §8.2 calls a match "held" in a case the specification says is not held, and the unchanged file is then refused** (`0005:1567-1569`). The new text holds a match whenever the review shows the entry "on one line with another entry". The specification adds a condition: exactly one line shows the recorded identity (`v1.md:1008-1009`, "and no other line of kind `m` shows it" at `v1.md:1038`).
  **Failing case:** the match is on entry A, which Autobook created. The user adds a verbatim copy of A, and a second copy that keeps the `autobook-id` but has another narration. A and the verbatim copy share one line; the changed copy has its own. By 0005 the match is held, and the unchanged file is refused at once, because "an entry of that identity has another review fingerprint" (`0005:1576`). By `v1.md:1014-1029` the match is not held: `held_match` is `null`, and the unchanged file is accepted and withdraws the match. So under 0005 a review can be refused for something it showed itself, which this amendment is meant to prevent.
  **Fix:** add "and no other line shows an entry of its identity" to the condition. This fits in the same edit as the finding above.

## Evidence

- **Red→green holds, as a text check only.** I ran the brief's own check on both trees: `grep -c 'identical copies'` on 0005 prints `0` on the base and `1` on the patched file. The round 2 defect (phrase split over a line break) is fixed. The check only proves that the phrase is present; it passes with both findings above in place.
- **C4-verify is UNVERIFIABLE because the patch ships no test** (`gate-logs/C4-verify.log`). The brief expects this for a docs-only change, so I do not count it against the fix.
- **C4-ci passing says nothing about the wording.** `gate-logs/C4-ci.log` shows all eight sessions green. I re-ran `typos` on the two changed files, `lint_docs.py` and `docs_links.py`, all clean. I did not re-run the full `nox -s gate`.

## Attempted and not refuted

- **Retry on an `applied` row** (round 1): `0005:1574` and `:1580-1582` now agree with C14 and C206.
- **Omitted `unverified` row** (round 2): `0005:1784-1787` now agrees with §8.2 and with G2's refusal (`v1.md:934-943`).
- **Settlement account after the copy is removed** (round 2): `0005:1775-1778` now says the match is checked with §18.1's screens, and no longer promises acceptance.
- **Another identity with the same fingerprint on the line** (round 1, C209): `0005:1540-1542` and `:1573-1574` keep it out of the count.
- **Relaxation leaking past `decide`:** none found. `0005:1579-1580`, `:1850-1853`, `:1974-1976` and `:3651-3655` still require one entry at apply, in the read-back and in recovery.
- **The batch and "a stored approval is never a substitute"** (`0005:1770-1788`): the text ties the kept match to the review the file names, and does not read as an exception.
- **Threat model** (`.oss-scanner/threat_model.md:870-873`): agrees with §8.2 on count and fingerprint, and is limited to `decide`.
- **Scope:** only the two expected files changed, and the hunks in 0005 stay inside §8.2, §10.3's batch paragraph and §18.1's *How a queued row is decided*.

<!-- pdca:leaf-complete -->
