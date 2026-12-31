# Adversarial review: issue 208, held-match-exception-at-decide

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` and `v1.md` is `docs/design/specs/review-file/v1.md`, both in the patched target.

**Result:** one refutation, of low severity. The decisions raised in the earlier rounds hold up.

## Finding

- NEEDS-HUMAN [impl] — **§8.2 does not cover a held row left at `?` with its account typed over, so §10.3 withdraws a match that the specification keeps** (`0005:1577-1580`, `0005:1785-1789`). Low severity. §8.2 keeps the match for "a file that leaves the row **as written**, or leaves it out", and names `a`, `s`, `x` and an `m` on another line as the other decisions. **Failing case:** a review holds the match on Q. The user types another account over the row's account column, leaves the row line at `?` and adds no `m`. The row is then neither "as written" nor left out, and it carries none of the four marks. By 0005 the file does not keep the match, so §10.3's withdrawal applies ("an `m` that this file no longer carries"): the row returns to `pending` and Q is released. The specification decides on the marks alone: under a held match "the row line `?` with no `m`" decodes to `match` (`v1.md:746`, `v1.md:752-760`), and the decide table records that `match` with Edited `any` (`v1.md:814`), so the match stays `approved`. The brief's criterion 1 has the same gap ("saved unchanged, or without the row"). **Fix:** replace "leaves the row as written" with the specification's condition, for example "a file that leaves the row at `?` with no `m` under it, or leaves it out".

## Evidence

- The text check goes from red to green: `grep -c 'identical copies'` on 0005 prints `0` at the base commit and `1` on the patched tree (`0005:1583`). It proves only that the phrase is there, not that the rule is right. C4-verify is UNVERIFIABLE, as the brief expected, and C4-ci checks spelling, links and code, not this wording. No row in `check-gates.json` claims more than that.
- I re-ran `lint_docs.py`, `docs_links.py`, `adr_index.py` and `typos` on the two changed files, and all passed. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log` (exit 0).
- Scope matches criterion 5: only the two named files change, and every hunk in 0005 is inside §8.2, §10.3's batch paragraph or §18.1's *How a queued row is decided*.

## Attempted, could not refute

- **Retry on an `applied` row:** `0005:1580-1581` limits the refusal to a row not yet applied, which agrees with `v1.md:948-952` and C206.
- **`x`, `s`, `a` or another `m` after the entry changed:** the refusal now covers only "a file that keeps the match" (`0005:1579-1582`), which agrees with C122.
- **A changed copy with the same `autobook-id` on its own line:** "exactly one line" (`0005:1575`) means the match is not held, as in `v1.md:1014-1029` and C226.
- **An entry of another identity on the shared line:** it is not counted (`0005:1585`), as in C209.
- **An `unverified` row the file leaves out:** the claim that it has a new revision (`0005:1792-1794`) is supported by §10.4, which increments the revision when `resolve` leaves a row `unverified` (`0005:2377`).
- **A settlement row once the copy is gone:** `0005:1781-1783` now says the match is checked with §18.1's screens and no longer promises that it is accepted.
- **Predicate and claim checks:** `0005:1580-1585` does not repeat them, but `0005:1566` excepts only the count, so both still apply at `decide`.
- **Threat model:** the added clause (`.oss-scanner/threat_model.md:870-873`) agrees with §8.2. It leaves out that the row must still be `approved` with the match, which fits the "short clause" that criterion 4 asks for.

## Notes, no action required

- Criterion 1 read literally refuses "an edit of any of them". The patch does not: if the user edits only one of two identical hand-written entries, the edited one gets a new identity, one entry of the match's identity remains, and the file is accepted. The patch follows `v1.md:952-960`, and criterion 1 itself allows "at least one and no more than shown", so I do not count this as a defect.
- *A held match* (`0005:1574-1590`) is much longer than the "sentence or two" the brief's notes ask for. Its length comes from the cases earlier rounds asked for.

<!-- pdca:leaf-complete -->
