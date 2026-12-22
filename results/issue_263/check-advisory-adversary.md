# Adversary: issue 263

**Verdict: could not refute the patch.** There are no NEEDS-HUMAN findings. One non-blocking remark on entry (f) comes last.

I replayed all five entries at `$PDCA_TARGET` against the real `autobook.book.reader`, on Beancount 3.2.3 and 3.2.0 (Python 3.13). The planted-pickle case ran on 3.2.3 only, and the glob case ran without Beancount. I did not re-run `nox`; for that I rely on `gate-logs/C4-ci.log`, which shows `docs` and `typos` passing.

## What I attacked

- **Red→green evidence: holds.** I ran the brief's deterministic check on `HEAD` (base) and on the patched tree. The six required phrases go from 0 to 1 each, `root-name`, `name_` and `valid_account_regexp` stay 0, the entry count goes from 10 to 15, and `load_file` in the scanner file goes from 0 to 1. This proves that the text is present, not that it is true. C4-verify's "unverifiable" is expected for a docs-only patch.
- **(a) `docs/design/architecture/14-threat-model.md:183`: true.** I replayed the exact save, restore and save order from the example by hooking `_read_regular`. The load returned `A0` and `B1` with no errors after two walks. The states on disk were only `(A0,B0)`, `(A1,B0)` and `(A1,B1)`, so the loaded pair never existed.
- **(b) `docs/design/architecture/14-threat-model.md:198` and `.oss-scanner/threat_model.md:561`: true.** I used a plugin that calls `loader.load_file`.
  - Without a cache, an encrypted `.asc` gave 0 entries and 3 errors, and a `.gpg` gave 0 entries and 5 errors. The reader's own load reported none of them.
  - With a current cache, both gave the cached entries and 0 errors.
  - `gpg` was never started, and a planted pickle did run its code.
- **(c) `docs/design/architecture/14-threat-model.md:210`: true, including "two or more links".** One upward link gave 41 matches and stopped. Two links passed 200,000 matches in about 10 s, where I cut the run off (Python 3.13 and 3.14).
- **(e) `docs/design/architecture/14-threat-model.md:214`: true.** An absolute include outside the ledger directory loaded without errors. The planned refusal matches `AGENTS.md:394-397`.
- **(f) `docs/design/architecture/14-threat-model.md:219`: true.** With a pre-image beside the owned file, `.*` and `.autobook-preimage-*` each loaded the shared entry twice with no error, and the corpus had 3 rows for 2 real entries. A plain `*` did not match the pre-image. If the directory also holds `.git`, the `.*` example is refused because `.git` is not a regular file; that depends on the directory and does not make the entry false.

## Remark (no action required)

- `docs/design/architecture/14-threat-model.md:226-230`: entry (f) names only `autobook export` as the command that can count a pre-image's entries again, and accepts the risk because "`export` writes no ledger file". `autobook propose` loads the ledger through the same reader (`src/autobook/cli.py`, `_admit` calling `_read_ledger`). By design it will also use the corpus and the match candidates (`docs/design/architecture/06-runtime-view.md:41`), and I found no planned include-pattern check for it: proposal 0005 describes that check as part of the writer's preflight. In that later state, a loaded pre-image could give an old entry double weight or make a match ambiguous, which queues the line. No sentence in the entry is false, the brief prescribes this wording, and the preflight still stops `apply` before anything is booked, so I do not score it as a defect. If the text is touched again, "`export` or `propose`" would be more complete.

## Not checked

- The brief requires the PR description to explain why item (d) is left out. That description is not drafted yet (T4 is deferred in `check-gates.json`), so confirm it at publish.

<!-- pdca:leaf-complete -->
