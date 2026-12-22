# build-notes — issue 171 (refusal scan cost + card issuers), iteration 2

Line numbers are in the worktree after the patch (base `origin/main` 12f1bee).
`src/autobook/pipeline/statement_source.py` is abbreviated `ss.py`. `admission.py` is **not
edited**. `Scanned` (`ss.py:414-420`) is **untouched**: same fields, frozen, same `==`/`hash`.

## Carry-forward from iteration 1: what changed and why

Check gave iteration 1 three implementation findings. Each one is fixed at its cause and
pinned by a test that **fails on the iteration-1 production hunk** and passes on this one.
I checked that by applying v1's `src/` hunk to the worktree and running the new tests through
`nox -R -s test-3.14`: 3 failed, the three below. Then I restored this patch; the restored
diff is byte-identical to `patch.diff`.

1. **Bodies 2+ dropped a closing balance, an account or a marker past the depth limit.**
   v1 made each later body's sign-on path a level the scan "reads", which changed what
   `_let_go` lets go of. Here, `reads` is exactly what it was on main: the sign-on path and
   its `FI` count as read levels only in the first body (`ss.py:943-947`,
   `signon = here.path > 0 and self.tops == 1`, plus `here.collect and here.path < 0` so that
   a later body's `FI` is not one). Later bodies still collect their `FI`
   (`here.collect = here.path == len(_SIGNON)`, unchanged), but their levels stay idle as on
   main. Pinned by `test_a_second_body_nested_past_the_depth_limit_hides_nothing_from_the_scan`
   (`tests/test_ofx.py:1835-1866`), which uses the adversary's two inputs verbatim.
2. **An `<OFX>` nested below the top level could become a body after a let-go.** The body
   test is now `top = parent.tag == _ROOT` computed **only when not hidden** (`ss.py:911-915`),
   and the path rule uses `(first or top)` (`ss.py:935`). A hidden element (one inside a
   let-go level) is never a top-level body. Pinned by
   `test_an_ofx_in_an_element_let_go_of_past_the_depth_limit_is_not_a_body`
   (`tests/test_ofx.py:1808-1822`), the adversary's `<FOO>`+39×`<CCSTMTRS>` input: the card is
   `(None, None)`, not `ISSUER B`.
3. **`starts` cost 8 bytes per top-level element** (the `<A/>` junk went 1.01× → 3.03×). That
   array is gone. `bounds`/`issuers` (`ss.py:666-672`) get one entry per **run of bodies of one
   issuer that holds a statement**, written at body end (`_body_ended`, `ss.py:865-872`). A file
   of top-level `<A/>` writes nothing: 1.00×/1.01× before and after (table below).
4. **T2 (threat model).** Updated `.oss-scanner/threat_model.md:137-140` (a card's issuer is
   the first sign-on of its own top-level `OFX`; a nested `OFX` is no body) and `:171-174`
   (the scan's time does not rest on 3.14's tuple-hash cache). The decision is still the
   human's at sign-off, but the as-built text now describes both changes.

## The change (`ss.py`)

**Defect 2: issuer per body.**
- `_Parse.issuer` now means "the current top-level element's first sign-on FI". `_count`
  (`ss.py:850-858`) closes the previous body (`_body_ended`), resets `issuer`, and records
  `since = len(self.entries)`, the first statement slot of the new body. The FI capture in
  `_ended` is **unchanged** (`if self.issuer is None: …`). `_end` closes the last body
  (`ss.py:847`).
- `_body_ended` (`ss.py:865-872`) appends `(since, issuer or (None, None))` to
  `bounds`/`issuers` if the body holds a statement and its issuer differs from the last run's.
  A statement's issuer is the run its slot falls in, so a body without a FI gets
  `(None, None)` and never another body's.
- `read_statements` still reads `parse.issuer` (`ss.py:1523`). An accepted file has
  `tops == 1`, so this is body 1's issuer, exactly as before.

**Defect 1: linear scan** (`scanned()`, `ss.py:1165-1210`).
- `Scanned` is no longer a dict key. Each entry read looks up its closings tuple **once**
  (`shapes.setdefault`, `ss.py:1203`). That returns the first equal tuple and its number.
- `found` is keyed by the identity for its first entry, and by `(identity, markers, number)`
  for any other. "Same as the first" is `kept.markers == markers and kept.closings is
  closings`, an identity check on the canonical tuple, so it hashes nothing. Results are
  `tuple(found.values())`: same first-occurrence order and same values as
  `tuple(dict[Scanned, None])`.
- A run of slots sharing one entry is skipped while `(entry, run)` is unchanged. Where the
  issuer run changes, the entry is read again.
- **Letting go of accounts while reading them, safely across issuers.** On main, accounts
  were popped as read. Pop-draining is unsafe now: an entry object can come back at a later,
  non-adjacent slot under **another** issuer (via `_count_marker` re-reports splitting a
  shared run), and a drained entry would lose its accounts there. So each account is
  replaced in place by the `Identity` it was read as (`ss.py:1206`). The result holds that
  object anyway. `_reissued` (`ss.py:1384-1395`) turns an account or a previous identity into
  the identity under the current issuer. The account tuples are let go of as before. Only the
  list's 8-byte slots stay until the entry is let go of. This is why `_Entry` and
  `_Found.accounts` are widened to `_Account | Identity | None` (`ss.py:532`, `:551`).

## What I tried and ruled out, with measured costs

Memory is peak/size under `tracemalloc`, each case about 1 MB, measured with the pre- and
post-fix module side by side on 3.11 / 3.13 / 3.14.

| shape | main | **this patch** | in-place + separate result list | unshare-copy at body end |
|---|---|---|---|---|
| distinct-accounts-in-one-statement (suite) | 6.54 / 6.35 / 6.39 | **6.58 / 6.38 / 6.44** | 6.77 / 6.71 / 6.75 | 6.59 / 6.40 / 6.42 |
| same, card accounts (not in suite) | 7.09 / 6.87 / 6.90 | **7.28 / 7.06 / 7.12** | 7.49 / 7.27 / 7.30 | 7.29 / 7.08 / 7.11 |
| statements-of-distinct-accounts (suite) | 5.91 / 5.77 / 6.03 | **5.90 / 5.76 / 6.02** | — | 5.90 / 5.76 / 6.02 |
| top-level `<A/>` | 1.01 / 1.01 / 1.00 | **1.01 / 1.01 / 1.00** | — | 1.01 / 1.01 / 1.00 |
| bodies alternating issuer A / none, each `<CCSTMTRS/>` | 1.16 / 1.16 / 1.16 | **1.88 / 1.88 / 1.94** | 1.94 (3.14) | 4.43 / 4.43 / 4.62 |
| bodies of a distinct ORG each | 1.11 / 1.11 / 1.11 | **2.54 / 2.45 / 2.54** | 2.54 (3.14) | 4.17 / 3.95 / 4.11 |

- **Unshare-copy** (at a body end where the issuer changes, copy any entry the body shares
  with the previous body; keep pop-drain). It is correct (oracle-clean), but every issuer
  change copies an entry: a 72-byte tuple plus a 64-byte list. That is 4.6× on the
  alternating-issuer file. Rejected.
- **In-place with a separate `found: list` + `first: dict` + `more: set`**: +0.4× on the card
  shape (7.49× on 3.11). Replaced by the dict-ordered `found` above, which saves the list's
  8 bytes per result.
- **Key tuple `(identity, markers, shape)` per account** (v1's): +64 bytes per account,
  estimated +1.7× on the suite's 6.4× distinct-accounts case. Not built.
- The remaining cost of this patch, +0.2× on a 25,000-card-account statement, is the
  retained list of 8-byte slots. That is the price of re-reading an entry under another
  issuer. "Bodies of a distinct ORG each" rises because each body's card is now a distinct
  identity, and so a distinct hold-scan result. That is the fix's intended output.
- Not done: capping or truncating the scan (out of scope), changing `Scanned` (pinned), or
  editing `admission._scan` (not needed: test (a) is green without it).

## Equivalence evidence beyond the tests (scratch runs, not shipped)

- **Issuer-blind differential fuzz** against main's module (`git show HEAD:…` exec'd in
  process): 12,000 random files of 1–4 top-level elements, with bursts of 30–45 nested
  aggregates (past the depth limit), stray closing tags and unclosed tails. The scanned list
  with org/fid projected away was identical in 12,000/12,000. Files with one top-level
  element were identical **including** the issuer. Two files from my generator first looked
  like single-body diffs, but a stray `</OFX>` had ended body 1 early. Main gave the later
  statement body 1's issuer (defect 2 itself); this patch gives `(None, None)`.
- **Per-body oracle**: I instrumented `_Parse` to record each statement's body (`tops - 1`
  at open) and each body's issuer, snapshotted the entries, and recomputed the scan by brute
  force (every slot, no draining, its body's issuer, value-dedupe). It matched `scanned()`
  exactly, order included, on 7,997 refused multi-body files with sign-ons and depth bursts.
- **Adversary inputs** c1/c2/c3: the scanned list is identical to main's.

## Criterion (b) numbers (`EodBalance.__hash__` calls, n = A = B)

| n | 3.13 main | 3.13 patched | 3.14 patched |
|---|---|---|---|
| 500 | 250,500 | 1,000 | 1,000 |
| 1,000 | 1,001,000 | **2,000** (bound 8,000) | 2,000 |
| 2,000 | 4,002,000 | 4,000 | 4,000 |

The 2n are n hashes in `_report`'s `dict.fromkeys` (unchanged) plus n in the one
`shapes.setdefault`. The test also asserts 1,000 entries, each with all 1,000 closings, so
nothing was dropped to get the count.

## Refutation questions

- **(a) Genuine red?** Yes. I ran the project runner, `engine/scripts/run-verify.sh`. Its red
  leg reverts the production hunks with `git apply -R` and re-runs both files: **7 of 661
  failed**. These were test (a) (holds: `cash_correction` on `"ISSUER A","9001"` and no
  `balance_conflict`), test (b) (`1001000 hashes of a closing balance for 1000 + 1000`, so
  it ran in the ≤ 3.13 subprocess), and five issuer-per-body tests. Green leg: 661 passed,
  0 skipped. Verdict: `PDCA-EVIDENCE: C4 PASS`. The four guard tests (nested `OFX`, nested
  `OFX` after a let-go, deep second bodies ×2) pass on main by design: they guard the
  boundary. Three of them fail on the iteration-1 hunk (see above).
- **(b) Production path?** Yes. (a) goes `autobook.cli.main(["propose", …])` → admission →
  `read_statements` → `_Parse.scanned`, with the real store and config. (b) imports the real
  `autobook.pipeline.statement_source` in a `python3.13 -I` subprocess with the worktree's
  `src` on `sys.path`, wraps the real `EodBalance.__hash__`, and calls the real
  `read_statements`. No copy of production code.
- **(c) Fixture includes the fault?** Yes. (a) configures both card sources (`Card`, org
  EXAMPLE CARD; `Card2`, fid 9001, `tests/test_admission.py:77-87`). Issuer A's identity
  maps to `Card2`, a real source, so a misattribution would be recorded and visible. The
  issuer-B card has an admitted statement on the same day with a contradicting closing and a
  `CORRECTFITID`. (b) is the brief's n×n file at n = 1,000, run under 3.13. The host has
  `~/.local/bin/python3.13`, and the test **ran** (not skipped) on both legs.

## Gates and runner notes

- `nox -R -s fmt lint types typos docs`: all green (ruff, mypy strict). ruff first flagged
  `open()` at 13 branches > 12. I moved "where this body's statements begin" into `_count`
  (`since`), which removed the branch from `open()`.
- `nox -R -s test-3.14`: **2922 passed**, 15 deselected (full suite).
- `run-verify.sh` needed one override: its `sync_deps.py` writes a lock file next to
  `.venv/.autobook-deps.json`, and the harness root is read-only to me. I ran it with its own
  `PDCA_DEPS_STAMP` pointing at a copy of that stamp in the worktree's git-ignored `.nox/`.
  The stamp matches the worktree's dependencies, so no sync happens. I also set
  `PDCA_PIP=false` so nothing could be installed. The driver's own C4 run does not need
  this.
- Housekeeping: for the 3.11/3.12 memory runs I wrote main's `statement_source.py` to
  `$TMPDIR/old_ss.py`, a sandbox temp file outside the worktree. It is a read-only copy of
  `git show HEAD:` and part of no artifact. `.nox/pdca-deps-stamp.json` and
  `.nox/c4-verify.log` are in the worktree's git-ignored `.nox/`.
- Not run: CI's 3.11/3.12/3.13 pytest legs. Test (b) uses `sys.executable` there.

## Notes for sign-off

- This changes statement admission's hold scan (INTEGRATION §4), so it is §6 NEEDS-HUMAN by
  design.
- Behaviour change, intended: in a refused file of several bodies, each card statement is
  now scanned under its own body's issuer. A second card's `cash_correction` and
  `balance_conflict` holds land on its own source, where before they went to the first
  body's card or were missed.
- Past the depth limit, a later body's sign-on levels are still idle levels, as on main.
  So a later body nested deep enough can have its FI let go of before it is read. That body
  then gets `(None, None)`. It never gets another body's issuer, and the scan never drops
  what it reported on main. This is the trade the adversary's finding asked for.
- Conflicts with #172 on `ss.py`: re-resolve `_Parse._count` / `_body_ended` / `scanned` by
  symbol.
