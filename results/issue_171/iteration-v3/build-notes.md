# build-notes — issue 171 (refusal scan cost + card issuers), iteration 3

Line numbers are in the worktree after the patch (base `origin/main` 12f1bee).
`src/autobook/pipeline/statement_source.py` is abbreviated `ss.py`. `admission.py` is **not
edited**. `Scanned` (`ss.py:413-420`) is **untouched**: same fields, frozen, same `==`/`hash`.
This iteration builds on iteration 2's patch and keeps its tests and its scan de-duplication
(the `shapes`/`found` scheme for defect 1). It changes how a body's issuer is read and how
issuers are compared.

## Carry-forward from iteration 2: the two C5/T3 findings

### 1. Depth pruning could discard a readable issuer in a later body

**Cause.** Iteration 2 tracked the sign-on's path on the *kept stack* (`parent.path`) and read
the issuer from the FI node's kept children when the FI ended. In bodies 2+ the path levels
are idle (they had to stay idle: making them read levels was iteration 1's rejected approach,
because it changes what `_let_go` lets go of and so drops closings). An idle level gets let
go of first past the depth limit. After that, the next path level opens "hidden", off the
kept stack's path, and the issuer was lost. The same happened if the FI was let go of between
`ORG` and `FID`.

**Fix: decouple reading the issuer from the let-go policy.** The path now follows the
**real nesting**, kept or let go of. `_Parse` keeps three per-body fields (`ss.py:670-672`):
`signon` (how many path levels opened in this body), `signon_at` (where the last one's name
stands, its unique `names` offset; 0 is the root's), and `signed` (the first `ORG` and `FID`
read directly in the body's FI).
- `_signs_on` (`ss.py:893-902`, called from `open` at `ss.py:950`): the element is the next
  path level iff the innermost open element, kept or let go of (`self.names[-1]`), is the last
  path level, and `name == _SIGNON[signon]`. A level opens once per body, so this equals
  main's "first of its name there" (`_ONCE`, `ss.py:213-217`).
- `leaf` (`ss.py:910-913`) records `ORG`/`FID` whose real parent is the body's FI, **before**
  the hidden early-return. Leaves in a let-go FI are now read for the issuer only, and for
  nothing else.
- `issuer` is a property (`ss.py:876-881`). `_ended`'s FI branch is removed (`ss.py:1152ff`),
  and the FI is no longer a `collect` level. `read_statements` still reads `parse.issuer`
  (`ss.py:1556`). An accepted file has one body and no let-go (a let-go is a syntax error),
  so its issuer is exactly main's.
- `_count` resets the three fields at each top-level element (`ss.py:865-867`).

**What `_let_go` lets go of is exactly main's, in every body.** `here.reads =
here.owns or here.collect or (signon and self.tops == 1)` (`ss.py:977`).
- Body 1: main's path levels are read levels, and so are these. Main's FI read via `collect`;
  this one reads via `signon`.
- Bodies 2+: on main, `first` is False for a later top-level element, so no path level is
  on the path and the FI is not `collect`. All were idle, and they are idle here.
- In body 1 the path rule gives main's path. A path level is let go of only if no idle level
  is below the new one and it is the innermost read level. Path levels sit at stack depths
  1-4 and the stack is 40 deep at a let-go, so that never happens. Without a let-go, the real
  parent equals the stack parent.

So accounts, closing balances and markers are main's. Only the issuer changes.

**Evidence (scratch runs, not shipped; scripts in the worktree's git-ignored `.nox/`):**
- **Differential fuzz vs main (issuer-blind)**: 15,000 random refused multi-body files with
  bursts of 0-45 nested wrappers (`CCSTMTRS`, `FOO`, `BANKTRANLIST`, `STMTTRN`, `SONRS`, `FI`,
  `OFX`), sign-ons before, after or around the statements, statements inside the FI between
  `ORG` and `FID`, and unclosed tails. The scanned list with org/fid projected away is
  identical to main's in **15,000/15,000** (seeds 1-5).
- **Issuer oracle**: the same files re-run with `_MAX_DEPTH` patched to 10⁹, so nothing is let
  go of and the issuer is what the nesting says. Every card's issuer in the depth-limited run
  equals the oracle's: **0 mismatches**.
- **Against iteration 2's module**: 33 of 3,000 fuzz files differ in issuer, the bug class.
  Example: a body of 45 `CCSTMTRS` and then a sign-on. Iteration 2 gives `(None, None)`; this
  patch gives the body's `ORG2/1`, which the oracle agrees with.
- Reviewer's admission case (`<OFX></OFX>` + a deep body): main and iteration 2 give
  `["card",…,null,null]`; this patch gives `EXAMPLE CARD`/`1111`, with the **same** marker and
  closing (-9900, 2026-01-31) as main.

### 2. T3: issuer equality repeated per account (work ∝ accounts × issuer prefix)

**Cause.** Iteration 2's `_reissued` compared `(account.org, account.fid) == (org, fid)` once
per account. Distinct string objects with a long common prefix make each compare O(L).
A second K·L path existed too. An issuer written again in a later body (A, B, A′) produced
string objects equal to, but distinct from, the first body's. The `found.get(identity)` lookup
then hit an equal key, and `Identity.__eq__` compared the org text once per account.

**Fix.**
- **One object per issuer value.** `_body_ended` (`ss.py:883-891`) canonicalises the body's
  issuer through `self.each_issuer.setdefault(issuer, issuer)` (`ss.py:681`, `:888`): one hash,
  plus at most one compare, of this body's own issuer text. Runs are then told apart with
  `is not`. Equal issuers are the same object, and so are their `org`/`fid` strings. Every
  `Identity` equality between them takes CPython's identity shortcut.
- **Issuer equivalence once per entry, outside the account loop** (`ss.py:1233-1237`). All
  accounts of an entry are always read, and replaced in place, together, so the first one
  tells the issuer the entry was last read under. Under this issuer (`read.org is org and
  read.fid is fid`), or for a bank's entry, which has no issuer, everything it yields is in
  `found` already, so the entry is skipped. Otherwise each account is re-made under the new
  issuer by `_read_as` (`ss.py:1419-1428`), which compares nothing.
  `_reissued` is gone.

**Measured (3.13, wall time, not a test).** Four bodies of one statement with K card
accounts, alternating issuers `X…X1` / `X…X2` with a common prefix of length L:

| K | L | iteration 2 | this patch |
|---|---|---|---|
| 20,000 | 2,000,000 | 3.60 s | 0.47 s |
| 20,000 | 4,000,000 | 6.35 s | 0.47 s |
| 40,000 | 2,000,000 | 7.10 s | 0.94 s |
| 20,000 | 20 | 0.46 s | 0.47 s |

This patch is flat in L and linear in K (the tags parsed). Iteration 2 grows with K·L.

**The test for this is structural.** `test_an_issuer_written_in_several_bodies_is_read_as_one`
(`tests/test_ofx.py:1908`) asserts that a third body's issuer, equal to the first's, is
**the same object** (`third.org is first.org`, `third.fid is first.fid`). That is the property
that makes every later comparison O(1). It is red on iteration 2 (distinct objects) and on
main (wrong issuers). I could not count string comparisons: `str.__eq__` cannot be patched,
`str.strip()` returns a plain `str` from a subclass, and the brief rules out timing tests. So
this test, plus the table above, is the evidence.

### Rejected alternatives, with costs

- **Keep later bodies' FI (or sign-on levels) from being let go of** (make them read levels).
  This is iteration 1's approach. It changes `_let_go`'s choice, and the adversary showed it
  drops closings and markers that main reports. Rejected.
- **`sys.intern` the issuer strings.** It needs no dict of our own, but it grows a table as
  long-lived as the process, from hostile input. `ss.py:163` and the threat model ("tag names
  are never interned") rule that out. The per-parse dict goes with the parse.
- **Compare issuer values once per entry, without interning.** This fixes `_reissued`'s loop
  but not the second path: on A, B, A′, each of the K `found.get` lookups hits an equal key
  and `Identity.__eq__` compares org text. K·L remains.
- **Memory cost of the intern dict** (tracemalloc peak ÷ size, ~1 MB files, 3.11 / 3.13 / 3.14):

  | shape | main | iteration 2 | this patch |
  |---|---|---|---|
  | 25,000 card accounts in one statement | 7.23 / 7.03 / 7.07 | 7.28 / 7.06 / 7.12 | 7.28 / 7.06 / 7.12 |
  | top-level `<A/>` | 1.01 / 1.01 / 1.00 | 1.01 / 1.01 / 1.01 | 1.01 / 1.01 / 1.01 |
  | bodies alternating issuer A / none | 1.17 / 1.16 / 1.16 | 2.00 / 1.96 / 2.07 | **1.47 / 1.47 / 1.47** |
  | bodies of a distinct ORG each (~85 B/body) | 1.10 / 1.10 / 1.10 | 2.42 / 2.32 / 2.40 | **3.17 / 3.09 / 3.16** |

  - Repeated issuers now share one tuple, so the alternating shape costs less.
  - Every-body-distinct costs about +0.7×, which is the dict entry per issuer. That is still
    "a few times its size" (`ss.py` module docstring). The suite's memory bounds
    (`tests/test_ofx.py:1581-1709`) are green and not retuned.

### Pre-existing, out of scope: admission's per-hold identity text

`admission._scan` calls `item.identity.text()` (JSON, which includes org/fid) once per
scanned item (`admission.py:441-442`), and each hold row stores that text. A single-body file
of K card accounts with an L-long ORG costs K·L there **on main too**. This is the size of the
output staging records, not a re-read, and the brief keeps `admission.py` unedited. If the
reviewer raises it, a tracking issue is the right home.

## Tests added this iteration (all red on iteration 2's code and on main)

- `test_a_later_body_nested_past_the_depth_limit_keeps_its_own_issuer`
  (`tests/test_ofx.py:1871-1905`) has 3 params: the body's `OFX` let go of before the sign-on
  (the adversary's case), `SONRS` let go of before the FI, and FI let go of between `ORG` and
  `FID` (the adversary's second variant). Each gives `[(A,1111),(B,2222)]`, and the same body
  alone gives `[(B,2222)]`.
- `test_an_issuer_written_in_several_bodies_is_read_as_one` (`tests/test_ofx.py:1908`), above.
- `test_a_card_whose_sign_on_is_let_go_of_past_the_depth_limit_is_held_under_its_issuer`
  (`tests/test_admission.py:2790`) is the reviewer's admission case, end to end through
  `cli propose`. An empty top-level `OFX`, then a body nesting the issuer-B card 38
  statements deep before its sign-on. The holds are exactly `balance_conflict` and
  `cash_correction` on the issuer-B identity.

I checked the redness by swapping in iteration 2's `ss.py`: all 5 new tests failed. With
main's `ss.py`, all criterion tests and new tests failed. The tree was restored and checked
byte-identical with `cmp`.

## Criterion (b) numbers (`EodBalance.__hash__` calls, n = A = B = 1,000)

The 3.13 subprocess counts 2,000 calls on this patch (bound 8,000) and 1,001,000 on main. The
C4 red leg shows exactly that: `1001000 hashes of a closing balance for 1000 + 1000`.

## Refutation questions

- **(a) Genuine red?** Yes. I ran the project runner, `engine/scripts/run-verify.sh`, against
  a scratch bundle holding this `patch.diff` (see "Gates" below). Green leg: **666 ran, 0
  failed**. Red leg (production hunks reverted with `git apply -R`): **12 of 666 failed**.
  These were criterion (a), criterion (b) (1,001,000 hashes, so it ran in the ≤ 3.13
  subprocess, not skipped), the 3 new depth-limit issuer params, the interning test, the new
  admission test, and five of iteration 2's issuer-per-body tests. Verdict: `PDCA-EVIDENCE:
  C4 PASS`. The tree afterwards is byte-identical to `patch.diff`.
- **(b) Production path?** Yes.
  - The admission tests go `autobook.cli.main(["propose", …])` → admission →
    `read_statements` → `_Parse` → `scanned()`, with the real store and config.
  - The `test_ofx` tests call the real `read_statements` (`_refusal`).
  - Criterion (b) imports the real module in a `python3.13 -I` subprocess with the
    worktree's `src` on `sys.path`.
  - No copy or mock of production code.
- **(c) Fixture includes the fault?** Yes.
  - The depth-limit tests nest 38-39 statements, so the body's sign-on levels really are let
    go of. I probed n = 36…39: the old code loses the issuer in each.
  - The admission tests configure both card sources (`tests/test_admission.py:75-89`) and
    admit issuer B's statement, so a wrong or missing issuer shows up as a misplaced or
    missing hold.
  - Criterion (b) uses the brief's n × n file under a real 3.13.

## Gates and runner notes

- `nox -R -s fmt lint types typos docs`: all green (ruff format, ruff, mypy strict).
- `nox -R -s test-3.14` (full suite): **2927 passed**, 15 deselected (2922 + 5 new).
- `run-verify.sh` needed the same overrides as iteration 2. The harness root is read-only
  to me and `sync_deps.py` writes a lock next to its stamp, so I ran it with
  `PDCA_BUNDLE=.nox/bundle` (a copy of `brief.md` and this `patch.diff`),
  `PDCA_DEPS_STAMP=.nox/pdca-deps-stamp.json` (a copy of the venv stamp) and `PDCA_PIP=false`.
  Log: `.nox/c4-verify.log`. The driver's own C4 needs none of this.
- Not run: CI's 3.11/3.12/3.13 pytest legs. The issuer oracle did run under `python3.11 -I`
  (2,000 files, 0 mismatches), and criterion (b) ran under 3.13.
- Scratch files, all in the worktree's git-ignored `.nox/` and in no artifact: `probe*.py`,
  `fuzz.py`, `cmp_v2.py`, `oracle.py`, `mem.py`, `t3.py`, `old_ss.py` (main's module),
  `v2/` (iteration 2's module), `mine_ss.py`, `bundle/`, `c4-verify.log`,
  `pdca-deps-stamp.json`.
- External dependencies: only `python3.13`, which the brief declares. Nothing undeclared.

## Notes for sign-off

- This changes statement admission's hold scan (INTEGRATION §4), so it is §6 NEEDS-HUMAN by
  design.
- Behaviour change, intended: in a refused file of several bodies, each card is scanned under
  its own body's sign-on. This now holds even where that sign-on is nested past the depth
  limit. A body with no FI on its sign-on path gets `(None, None)`, never another body's. An
  `OFX` that is not a top-level element is no body.
- T2: `.oss-scanner/threat_model.md:137-141` and `:172-176` describe both behaviours as built.
  Whether that update is wanted is still the human's decision.
- Conflicts with #172 on `ss.py`: re-resolve `_Parse._count` / `_signs_on` / `leaf` /
  `_body_ended` / `scanned` by symbol.
