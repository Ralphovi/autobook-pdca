# Build notes — issue #171 (refusal-scan-cost-and-card-issuers), iteration 4

Target: Ralphovi/autobook @ main, base `12f1bee` (worktree `autobook.pdca-wt-l0`).
Line numbers are post-patch in `src/autobook/pipeline/statement_source.py` unless marked
"base:"; hunk headers in `patch.diff` give the base ranges.

Files changed (all in `patch.diff`):

- `src/autobook/pipeline/statement_source.py` (+225 −47): the fix, all in `_Parse` and its
  scan state. `Scanned` (`:414-420` base) is untouched.
- `tests/test_admission.py` (+29): criterion (a).
- `tests/test_ofx.py` (+299): criterion (b), plus regression tests for the per-body
  issuer and for three more super-linear scan paths I found (below).
- `.oss-scanner/threat_model.md` (+14 −2): the T2 update the v1 review asked for.
- `src/autobook/pipeline/admission.py`: **not edited**. No test needed an edit there.

## 1. What the fix does

### Defect (2): a card takes the issuer of its own body

- Base read the issuer once per file, from the first FI on the sign-on path, at that
  FI's end (base: `:1096-1098`). It kept that path as `_Open.path` on the kept stack
  (base: `:579`, `:631`, `:902-909`).
- The patch tracks the sign-on per body (`_Parse.__init__`, `:673-683`):
  - `signon` is how many levels of `_SIGNON` have opened.
  - `signon_at` is where the last one's name stands in `names`.
  - `signed` holds the first ORG and FID read directly in that FI.
- A path level must open directly in the previous one (`_signs_on`, `:917-927`). That
  is checked against `names`, the array of every open element, kept or let go of past
  the depth limit. It is never checked against the kept `stack`. So:
  - Letting levels go past the depth limit can neither lose a body's sign-on (the v2
    finding) nor promote a nested `OFX` into a body (the v1 finding).
- ORG and FID are read in `leaf()` before its hidden-level early return (`:937-944`):
  - only the first of each, directly in the path FI;
  - same rules as base's `_Node.text`: stripped, and empty or blank means None.
- Each element at the top level is a body:
  - `_count` (`:873-885`) ends the previous body and resets the sign-on.
  - `_end` (`:870`) ends the last one.
- `_body_ended` (`:896-904`) records runs, not one issuer per statement:
  - `bounds` holds where each run starts (an `array("q")`) and `issuers` holds the
    run's issuer.
  - A new run starts only where the issuer changes.
  - A body holding no statement records nothing.
- `scanned()` walks the runs alongside the entries (`:1228-1316`). A run of statements
  that share one entry (via `_report`'s neighbour sharing) is read again only when a
  card's issuer changes inside the run.
- `_read_as` (`:1495-1505`) re-issues an identity that was already read, under the new
  issuer. A bank identity carries no issuer, so it is returned as is.
- What `_let_go` lets go of is unchanged in every body (v1 finding, "drops data"):
  - The first body's path levels are still read levels.
  - A later body's are not (`here.reads = … or (signon and self.tops == 1)`, `:1007`),
    exactly as in base.
  - A later body's issuer is still read, because the ORG/FID read does not depend on
    the level being kept.
- `read_statements` is unchanged. It still uses `parse.issuer` (`:1626`), which is now a
  property (`:889-894`).

### Defect (1): the scan is linear on every interpreter

- Base hashed one `Scanned` per account (base: `:1130-1150`). On ≤ 3.13 that re-hashed
  the shared closings tuple every time: A·B.
- Now each statement's closing balances are read **once per read of the entry**
  (`number_of`, `:1256-1266`):
  - The balances are packed as `(amount, ordinal, hash(currency))` into an
    `array("q")`. Amounts fit: `_CENTS_MIN/_MAX` is int64 (`:203-204`).
  - The number is `hash(bytes)`, i.e. siphash with Python's random seed.
  - A `shapes` dict keyed by that number keeps the first-read balances tuple. That tuple
    becomes the canonical object for its content.
  - If two shapes ever share a number, `number += 1` probes to the next free number or
    to the shape's own. So the number↔shape mapping is exact, never "equal by hash".
- `add()` (`:1268-1285`) dedupes per account in O(1):
  - The first entry for an identity is keyed by the `Identity` itself, which the result
    holds anyway.
  - Any later entry for that identity is keyed by `(identity, markers, number)`.
  - An entry with no account is keyed by its `number` (or by `(None, True, number)` when
    marked).
  - "Same closings" is the identity check `kept.closings is closings`, because closings
    are canonical.
  - Keys of different types never compare equal, so all of this is exact.
  - Result order is first-found order, as base's `dict[Scanned, None]` was. The
    single-body fuzz confirms this (below).
- Accounts are let go of as they are read, as in base (`accounts.pop()`), except when
  the next slot holds the same entry. In that case the accounts are replaced in place by
  their identities, so the entry can be read again under another issuer (`:1304-1311`).

### Three more super-linear paths in the same scan, found and fixed

The brief's invariant is "the hold scan of a refused file is linear in the file's size on
every supported interpreter". While measuring, I found three more ways to break that on
base, all inside `_Parse`:

1. **Crafted hash collisions.** An int's hash is the value mod 2**61−1. In int64 there
   are about 4 amounts per residue class, so 6 balances give 4**6 statements whose
   `Scanned` hashes are equal. Base's dict then compares every one with every other.
   - Base, 3.13: 4,096 statements (1.8 MB) cost 11,201,227 `EodBalance.__eq__` calls in
     2.68 s; 2.3 s on 3.14.
   - Fixed by the siphash-of-bytes numbering: 4,095 calls in 0.27 s.
2. **Re-report per marker.** A statement let go of past the depth limit was re-reported
   by `_count_marker` for **every** later marker that counts at once. Each re-report
   rebuilds its B balances.
   - Base: m=4,000 markers × B=1,000 balances gave 4,037 reports and 4,002,000 hashes in
     1.15 s, on 3.13 and 3.14 alike.
   - Fix: `_count_marker` returns once `found.markers` is set (`:821-834`). This is
     exact: a statement is let go of only as `stack[len-2]` under a kept statement, or
     as `stack[len-3]` under a statement with the new level inside it (`_let_go`,
     `:1015-1045`). After that, no kept level has `found` equal to it, so only its
     markers can still change.
   - Now: 38 reports, 2,000 hashes, 0.013 s.
3. **Long currencies (the v3 finding).** Equal closings tuples with separately read,
   long, equal currency strings compared those strings once per balance (B·L).
   - `_text` (`:907-915`) keeps texts longer than `_SHORT = 32` (`:275-278`) as one
     string per parse. Those are currencies (`_ended` `:1198`, `_report` `:1211`) and
     issuer ORG/FID (`_body_ended`).
   - Shorter texts compare in ≤ 32 bytes as they are.
   - Why 32: OFX 1.0.2 writes ORG and FID as A-32 and CURDEF/CURSYM as A-3, so only
     junk gets stored, and each stored text costs more than 32 bytes of file.

## 2. Carry-forward, finding by finding

| Iteration | Finding | Addressed by | Test that fails on that iteration's patch |
|---|---|---|---|
| v1 | later bodies' path levels became read levels, which changed `_let_go` and dropped data | read levels unchanged: `(signon and self.tops == 1)`, `:1007`; issuer read independently of kept levels | (no data drop: single-body fuzz is byte-equal to base, and multi-body is "blind-equal" to base, see §4) |
| v1 | nested `OFX` became a body after pruning | `_signs_on` checks `names[-1]` (every open element), never the kept stack | `test_an_ofx_below_the_top_level_is_no_body` (**fails on v1**: CARD-0002 read under ISSUER B) |
| v1 | T2: threat model needs updating | `.oss-scanner/threat_model.md:137-140` (issuer per body), `:172-181` (scan cost) | n/a (advisory gate) |
| v2 | depth pruning discarded a later body's issuer | ORG/FID read before `leaf()`'s hidden return, keyed on `names` | `test_a_later_body_reads_its_issuer_where_its_sign_on_is_let_go_of` (**fails on v2**: issuer (None, None)) |
| v2 | issuer comparison per account cost accounts × prefix length | issuers are compared per run (`_body_ended`) and per read entry (`read[1] == issuer`), never per account; texts are ≤ 32 chars or canonical | covered by construction; `found.get(identity)` compares canonical or short org/fid |
| v3 | equal closings with long, separately read currencies were compared per balance (B·L) | `_text` canonicalises long currencies at `_report`/`_ended` | `test_a_long_currency_read_again_is_one_string` (**fails on v3**) |
| v3 adversary | the test counted only `__hash__`, so an `__eq__` O(A·B) would pass | criterion (b) also asserts `__eq__ ≤ 4·(A+B)`; flood test counts `__eq__` | `test_closing_balances_that_hash_alike_are_not_compared_with_one_another` (**fails on v1, v2, v3 and base**) |

Running the new tests against the three rejected patches (each rebuilt from
`iteration-vN/patch.diff` onto base `src/`, run on 3.14):

- **v1:** 4 failures: below-the-top-level, hash-alike, first-marker-only, long-currency.
- **v2:** 4 failures: later-body, hash-alike, first-marker-only, long-currency.
- **v3:** 3 failures: hash-alike, first-marker-only, long-currency.

Not addressed here, deferred by the driver as needing human judgment, so not build work:

- A missing `</FI>` (or an unclosed aggregate before `</OFX>`) in body 1 makes the
  parser nest the later bodies inside body 1. Base does this too; I reproduced it with
  `<ACCTID>1</OFX>` giving `tops == 1`. Body boundaries then follow the parser's
  nesting, which the invariant explicitly accepts ("nested `<OFX>` is no body"). It is
  parser-level and #172's scope.
- The prior-art checks.

## 3. Rejected alternatives, with their costs

All memory figures are tracemalloc peak ÷ file size for a ~1 MB file, measured with the
scratch script `mem.py`.

1. **First design (the version before this trim), with a `_Shape` wrapper (slots
   `closings` and `digest`), a per-scan `currencies: dict[str, int]` for dense currency
   numbers, `_text` for every text, and in-place identities always.**
   - This was linear, but on `statements-of-distinct-curdef-and-closing` (13,000
     statements, each with its own CURDEF and one closing) it measured 7.34–7.47 on
     3.13, 7.71 on 3.12 and **8.09 on 3.14**. That is over the 8× bound
     `test_a_large_junk_file_is_refused_in_memory_proportional_to_its_size` enforces.
     Base measures 4.99 / 5.16 (3.13 / 3.14).
   - I cut it down one structure at a time, measuring each step on 3.13:
     - drop the currency dict and use `hash(currency)`: 6.62–6.99;
     - drop the `_Shape` objects (≈83 B per distinct shape: a 48 B object plus a 32 B
       digest int) and number the shapes instead: 6.47 (3.14: 6.69, 3.11: 6.57);
     - canonicalise only texts > 32 chars: 6.05 (3.14: 6.27);
     - key account-less entries by number instead of a 64 B tuple: 5.35 (3.14: 5.49);
     - pop accounts on the last read: **5.12** (3.14: 5.22, 3.11: 5.22).
2. **Rely on 3.14's tuple-hash cache.** This is not interpreter-independent. The brief
   rules it out, and 3.11–3.13 stay at n²+n.
3. **Key per-account dedupe on `(identity, markers, closings)` with `closings` compared
   by `==`, without canonical shapes.** Tuple `==` has no length early-out
   (`tuplerichcompare`). A statement with A accounts, each of which already has an entry
   with a closings tuple sharing a long prefix, costs A·B per statement. Repeating that
   statement brings back the quadratic cost. So canonical shapes are required for O(1)
   per account.
4. **Use Python's own `hash(closings)` as the shape key.** It is floodable through the
   int hash (alternative-path 1 above): 11.2M `__eq__` calls at 4,096 statements.
5. **Canonicalise every currency and issuer, not only those > 32 chars.** This costs
   +0.41× of the file on distinct-CURDEF files: 5.77 vs 5.35 on 3.13, 5.91 vs 5.49 on
   3.14. It buys nothing, because ≤ 32-char strings already compare in bounded time.
6. **`sys.intern` instead of a per-parse dict.** Attacker-chosen strings would be
   retained for the process lifetime, across files. Rejected.
7. **Build shapes in `_report`, during the parse.** This puts a shape table into every
   parse, accepted files included. In my earlier measurement it cost about 1.5× more
   peak than building it in `scanned()`.
8. **Use packed bytes as an exact key.** That keeps 24 B per balance, plus the dense
   currency-numbering dict needed for exactness: about +0.47× on
   `distinct-closing-balances-in-one-statement` (20,000 balances × 24 B), and +0.48× for
   the currency dict on distinct-currency files.
9. **Always keep in-place identities.** The list slots (8 B per account) stay alive to
   the end of the scan: 6.38 vs base 6.21 on `distinct-accounts-in-one-statement` (3.13).
   Popping on the last read (as base did) gives 6.21.
10. **Store issuers per body as two flat lists instead of a list of tuples.** This would
    save 48 B per run. The current cost is ≤ ~1.1× extra, and only on files made of
    minimal bodies whose base cost is ~1.1×:
    `bodies-of-an-empty-card-{alternating,distinct}-issuer` measure 1.87 / 2.20 vs base
    1.10 (3.13). It stays far under the overall maximum, so I kept the simpler form.

## 4. Evidence

### Red→green: the harness's own C4 gate

I ran `engine/scripts/run-verify.sh` with:

- `PDCA_BUNDLE` pointing at a scratch copy (`.nox/bundle`: brief.md + this patch.diff),
- `PDCA_WORKTREE` set to the worktree,
- `PDCA_DEPS_STAMP` set to a copy of the venv stamp,
- `PDCA_PIP=false`.

Result:

```
host: pytest exit 1; ran 662, failed 7  (red leg: production hunks reverted)
PDCA-EVIDENCE: C4 PASS — red without the fix (7 of 662 failed), green with it
```

The seven reds are exactly the new tests that bind against base:

- criterion (a),
- each-body, later-body,
- criterion (b): **1,001,000** hashes, the brief's figure,
- hash-alike: 702,357 `__eq__`,
- first-marker-only: 1,002,000 hashes,
- long-currency.

**Criterion (b) ran in both legs, not skipped.** A JUnit run of the green leg in the same
environment (instance `.venv`, 3.14, `PYTHONPATH=src:engine/scripts/lib`,
`-p pdca_offhost_markers`) gave 662 cases, `skipped []`, and
`test_the_scan_reads_a_closing_balance_once_however_many_accounts_share_it passed`. It
went through `shutil.which("python3.13")` = `/home/eddie/.local/bin/python3.13`. The test
also asserts in-band that the subprocess was < 3.14. After the run, the tree was
byte-identical to the patch.

Criterion (a) on base: the holds are `[('cash_correction', '…"EXAMPLE CARD","1111"]', [])]`,
with no balance conflict. Body 2 was scanned under issuer A, as the brief reproduces.

### Cost probes (scratch `probe.py` and `rereport.py`; counts, not timing, are the claim)

| shape | interpreter | base | patched |
|---|---|---|---|
| brief file, n=1,000 (A=B=n) | 3.13 | 1,001,000 `__hash__` | 1,000 |
| brief file, n=2,000 | 3.13 | 4,002,000 | 2,000 |
| brief file, n=4,000 | 3.11 | n/a | 4,000 |
| crafted collisions, 4,096 statements × 6 balances | 3.13 | 11,201,227 `__eq__`, 2.68 s | 4,095, 0.27 s |
| same, no account | 3.13 | 11,208,774, 1.95 s | 4,095, 0.24 s |
| crafted collisions | 3.12 | n/a | 4,095, 0.28 s |
| re-report, 4,000 markers × 1,000 balances | 3.13 | 4,037 reports / 4,002,000 hashes, 1.15 s | 38 / 2,000, 0.013 s |
| two equal statements apart, 8,000-char CURDEF, 8,000 balances | 3.13 | 8,000 `__eq__`, each a memcmp of 8,000 chars | 8,000, each an identity check |

### Memory (peak ÷ file size; 3.13 / 3.14 / 3.11)

| shape | base | patched |
|---|---|---|
| statements-of-distinct-accounts | 5.90 / 6.18 / 6.04 | 5.90 / 6.18 / 6.04 |
| distinct-accounts-in-one-statement | 6.21 / 6.23 / 6.40 | 6.21 / 6.24 / 6.40 |
| distinct-closing-balances-in-one-statement | 4.07 / 4.14 / 4.07 | 4.07 / 4.14 / 4.07 |
| statements-of-one-distinct-closing | 5.36 / 5.55 / 5.47 | 5.46 / 5.58 / 5.58 |
| statements-of-one-distinct-closing-and-account | 4.75 / 4.93 / 4.89 | 4.75 / 4.93 / 4.89 |
| statements-of-distinct-curdef-and-closing | 4.99 / 5.16 / 5.09 | 5.12 / 5.22 / 5.22 |
| closings-of-distinct-cursym | 4.89 / 4.84 / 4.99 | 4.89 / 4.84 / 4.99 |
| one-account, distinct closing | 4.67 / 4.84 / 4.74 | 4.67 / 4.84 / 4.74 |
| one-account, distinct curdef+closing | 4.44 / 4.61 / 4.51 | 4.44 / 4.62 / 4.51 |
| one card, distinct closing, marked | 3.33 / 3.43 / 3.37 | 3.33 / 3.43 / 3.37 |
| one card, distinct closing, alternating issuer | 3.12 / 3.21 / 3.16 | 3.50 / 3.63 / 3.54 |
| distinct 33-char curdef + closing | 4.09 / 4.21 / 4.18 | 4.31 / 4.43 / 4.39 |
| distinct closing, one 40-char curdef | 4.17 / 4.27 / 4.24 | 3.47 / 3.57 / 3.47 |
| bodies-of-a-card-each (base yields 1 entry, patched 7,000: the fix) | 1.07 | 2.31 / 2.42 / 2.49 |
| empty statements / empty bodies / bodies of an empty statement | 1.51 / 1.01 / 1.32 | same |

The worst patched shape is 6.40, the same as base's worst. The existing 1581–1709 memory
tests are untouched and green. Three of these shapes are added as guards under the same
8× bound (`SCAN_FILES`, `tests/test_ofx.py:2016-2047`), by calling the existing test
function rather than editing or retuning it. That includes the distinct-CURDEF shape that
broke 8× in the first design.

### Differential fuzz (scratch `fuzz.py`; not shipped)

The fuzz generates random multi-body junk files mixing:

- sign-ons with ORG/FID present, missing, empty or repeated;
- a stray FI or a second SONRS;
- closed and unclosed junk nested 36–44 deep inside SIGNONMSGSRSV1, SONRS and FI,
  including between ORG and FID;
- nested statements, OFX nested in a statement, non-OFX top-level elements;
- wrappers 30–45 deep, unclosed statements and bodies, markers, closings with CURRENCY.

Each file is compared three ways:

1. Against base:
   - "Blind" compares the entry list with issuers stripped, in first-found order: must
     be equal.
   - Single-body files compare the full list in order: must be equal.
   - The verdict and reason must be equal.
2. Against an oracle: the patched parser with `_MAX_DEPTH = 10**9`. Any issuer mismatch
   counts as a diff.
3. In a "closed" mode where every body is a top-level element: the combined scan must
   equal the union of each body scanned alone (`body + "<A></A>"`).

On the final code:

- seeds 31 (3.13, 4,000 files), 33 (3.11, 3,000) and 35 (3.14, 3,000): blind 0,
  single 0, verdict 0, oracle (issuer) 0;
- closed seeds 32 (3.13, 4,000) and 34 (3.12, 3,000): the same, and union == combined
  on every multi-body file.

Earlier versions ran about 40,000 more files, all with 0 diffs. The `oracle_content_only`
cases (3–5 per seed) are depth-limit content differences that base has identically (a
statement whose account is nested past the limit). Blind equality with base holds for
them.

### Gates and suites

- `nox -R -s fmt lint types typos docs`: all successful. I ran ruff format, ruff check
  and mypy --strict over every touched file.
- Full suite, `nox -s test-3.14`, `test-3.13` and `test-3.12`: **2,923 passed** each.
- `test-3.11`: 2,922 passed and 1 failed:
  `tests/ledger/test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]`.
  It **fails identically on base** (`PYTHONPATH` = an unpatched copy of `src`), so it
  predates this patch and has nothing to do with it (ledger export, plugin stderr).
- `test_ofx.py` + `test_admission.py`: 662 passed (650 existing + 12 new). That includes
  the "FI inside the statement establishes nothing" case (`tests/test_admission.py:748-757`;
  the brief cites `:749-752`).

## 5. Refuting my own tests

- **(a) Genuine red? Yes.**
  - With the production hunks reverted (C4 red leg), 7 of the 662 tests fail. That
    includes criterion (a): the hold is under issuer A ("1111") and there is no
    `balance_conflict`. It also includes criterion (b): 1,001,000 > 8,000.
  - The tests also fail on each rejected iteration's patch, each one for its own
    finding (§2).
  - `test_an_ofx_below_the_top_level_is_no_body` and
    `test_closing_balances_whose_numbers_are_alike_are_still_told_apart` pass on base by
    design. They guard the v1 regression (it fails on v1) and the fix's own exact
    collision path. The three `SCAN_FILES` memory cases are guards too.
- **(b) Production path? Yes.**
  - Criterion (a) drives `autobook.cli.main(["propose", …])` against a real store and
    the real admission (`World.propose`, `tests/test_admission.py:199-223`).
  - The `test_ofx.py` tests call `read_statements` on the real parser.
  - Criterion (b) runs the parser that the test process itself imported
    (`Path(_source().__file__).parents[2]`, i.e. the worktree `src`, reverted in the red
    leg) in a `python3.13 -I` subprocess. It counts by wrapping the production
    `EodBalance.__hash__` and `__eq__`.
  - The collision test only swaps the module's `hash` for bytes, to force every shape
    onto one number. No logic is stood in.
- **(c) Fixture includes the fault? Yes.**
  - (a): one file holds both complete bodies, the issuer-B body carrying the
    `CORRECTFITID` record and the −99.00 closing on 31 January. The admitted issuer-B
    statement (−30.00, same day) is in the store. Both card sources are configured
    (`tests/test_admission.py:77-87`).
  - (b): the brief's n×n file has a CURDEF, so no balance is dropped. It runs on an
    interpreter that doesn't cache tuple hashes, asserted in-test (`(major, minor) <
    (3, 14)`). On 3.14 the parent picks `python3.13` from PATH, and only skips, with the
    doctor row named, if no ≤ 3.13 interpreter exists.

## 6. Notes for the human

- This change is to statement admission's hold scan, so per the brief it is a §6
  NEEDS-HUMAN item by design. No external dependency was missing: `python3.13` was
  present and used.
- Remaining assumption: the shape numbers rely on Python's randomized hash, as the name
  table already does (`threat_model.md:170-171`). If `PYTHONHASHSEED` is fixed, crafted
  inputs could share dict buckets. That is the same caveat the threat model already
  states for tag names, now stated for the numbers too. Correctness never depends on the
  hash: equal numbers are always checked balance by balance.
- `Scanned` is unchanged: three fields, frozen, same `==` and hash. The output is
  ordered by first occurrence, matching base for every single-body file (fuzz).
- The memory tests in `tests/test_ofx.py` (the 1581–1709 range on base) are not edited
  or retuned. The new guards call the existing test function.
- Commit hooks: the target's `.pre-commit-config.yaml` is a secret guard. It blocks
  machine-local files (none of the four patched paths match its pattern) and runs
  gitleaks on the staged blobs. Run per file with the hook's own flags
  (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`), gitleaks reports no
  leaks in any of the four. Formatting and linting are the nox
  `fmt`/`lint`/`types`/`typos`/`docs` sessions, all green (§4).
