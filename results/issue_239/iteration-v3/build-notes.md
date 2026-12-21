# Build notes: issue_239, reader-existing-core (iteration 3)

Base: the stack base `pdca-integration/main-rd25cefd884af` (2ec2ca9). Line numbers refer
to the patched tree in `$PDCA_WORKTREE`.

This attempt starts from `iteration-v2/patch.diff` and changes only what the round-2
carry-forward and its review names. Everything else in v2 is unchanged: the eligibility
rule, the exact summation (`_SUM_CONTEXT`), the request/answer types, the refusal of
`errors`, `identity.number_text` and the threat-model edit. The v1 and v2 build notes
still describe those parts.

## Round-2 findings and what changed

### 1. C5/T5: a plugin ID at line `-1` aborted the whole request

**Cause.** v2 put `meta["lineno"]` into `ExistingId.line`, and that field required an
integer of at least 0. A clean load whose plugin adds an ID-carrying transaction at
`data.new_metadata("<plugin>", -1, …)` therefore raised `ContractError`. Nothing came
back: no `ids`, no candidates, no screen. Beancount itself uses `-1` and `0` for
synthetic entries.

**Probe (Beancount 3.2.3).** A plugin can also give `filename=None, lineno=None` or a
non-integer `lineno` such as `"x"`. The load is still clean as long as the sort never has
to compare that line with an integer (a different date is enough). So the reviewer's
`-1` is one of a family of cases, and the fix covers the whole family, not just `-1`.

**Fix.**
- `src/autobook/contracts.py:383-405` (`ExistingId`):
  - `file` is `str | None`.
  - `line` is `int | None`, any sign, with `bool` refused.
  - The docstring says why.
- `src/autobook/book/reader.py:244-245` and `:802-812`: `_meta_file` / `_meta_line` carry
  the load's value when it is a `str` / exact `int`, and `None` otherwise. The entry
  is still listed, still a candidate and still screened.
- v2's `cast(int, …)` is removed.

**Why not "skip the entry" or "refuse the request".**
- Skipping it would make `ids` silently incomplete, which the invariant forbids.
- Refusing the request is what v2 did, and the reviewer rejected it.
- `file`/`line` only report where the entry is. The identity is the ID or the content
  hash, so a null position loses nothing that matching needs.

**Test.** `tests/ledger/test_existing.py:397` is now parametrised over four plugin
positions:

| Plugin gives | Listed as |
|---|---|
| `("<plugin>", 0)` | `("<plugin>", 0)` |
| `("<plugin>", -1)` | `("<plugin>", -1)` |
| `(None, None)` | `(None, None)` |
| `("<plugin>", "7")` | `("<plugin>", None)` |

Each case checks `ids`, the candidate and the screen, and round-trips. New parse rows
(`:700-702`): `line` `True` or `"3"`, and `file` `3`, are refused.

### 2. C5/T5 and adversary: `parse_existing` let `decimal.InvalidOperation` escape

**Cause.** `_DECIMAL_TEXT` allows an exponent of any length. `Decimal()` cannot hold one
beyond about 10^18. I probed CPython's `_decimal`: construction from text is exact in
every context, but text it cannot hold either raises (`InvalidOperation` trapped) or
becomes `NaN` (not trapped). The answer depended on the caller's context.

**Fix.**
- `src/autobook/contracts.py:654-665` (`_decimal_text`): after the pattern, it builds the
  `Decimal` under a fixed context, `_TEXT_CONTEXT` at `:121-122`, which traps
  `InvalidOperation`. The trap becomes `ContractError("not a number Decimal can hold")`.
- Text that passes builds exactly in any context, so `ExistingPosting.moves` and the
  `SearchResult` comparison can no longer raise.
- `import decimal` is added at `contracts.py:40`, from the standard library.

**Test.** `tests/ledger/test_existing.py:743`
(`test_a_number_decimal_cannot_hold_is_refused_in_any_context`):
- It puts `1E+99999999999999999999` into four places:
  - the candidate's searched net movement (the adversary's case);
  - another net movement;
  - the candidate's posting units;
  - the posting units of an `ids` entry (the reviewer's case).
- Each runs under a context that traps `InvalidOperation` and one that does not, for 8
  cases. All must give the same `ContractError`.

### 3. Adversary: the screen window's inclusive dates were untested

`tests/ledger/test_existing.py:596`:
- Adds `ID_D` on 2026-03-01 and `ID_E` on 2026-03-31, both present as debit occurrences.
- Adds an `ID_C` entry on 2026-02-28, absent. Its count goes up to 4, which also checks
  that the count is ledger-wide.

I ran the adversary's mutants. Each one makes this test fail:
- `<` instead of `<=` on `date_from` at `reader.py:870`;
- `<` instead of `<=` on `date_to`.

### 4. C3 FAIL: the export docs still said the contract is "not built"

`docs/design/architecture/05-building-block-view.md:2081-2083` now says that `export` does
not print `existing`. The reader builds it only for a request of searches and screen
windows, and `export` has no flags to give one. Printing it from `export` is out of scope
(brief: "`autobook export --contract existing`").

Other doc changes in §5.1:
- `:130-134`: a plugin entry's position, `-1` or `null`.
- `:140-142`: the claim-key rule below.
- `:150-152`: the refusal of text `Decimal` cannot hold.

I left the command table (`:1985`, "Print the reader's contracts (`coa`, `corpus`,
`existing`)") alone. That table is design for the finished CLI and lists commands that do
not exist yet.

### 5. Security review (Low, advisory): a claim key pointing at no listed ID

The reviewer did not ask for this in this round. I fixed it here because it is a
parse-consistency rule of the same kind the brief lists (counts, fingerprint, searched
movement), and it costs 12 lines.

**Fix.** `src/autobook/contracts.py:533-544` (`ExistingContract.__post_init__`): a claim
key that is not the content hash must be an ID that `ids` lists for the same `entry`. A
hand-edited document therefore cannot make a hand-written entry look like Autobook's.

**Test.** Rows at `tests/ledger/test_existing.py:698-699`:
- the claim key set to `ID_B`;
- the candidate entry's narration changed while the claim key stays `ID_A`.

**Limitation.** The converse (an ID-carrying entry whose claim key is its hash) cannot be
checked. `entry` does not carry metadata, and an entry can be byte-identical to an
ID-less copy.

## Red → green

**C4 runner.**
- Command: `engine/scripts/run-verify.sh` with `PDCA_BUNDLE=<abs bundle path>` and
  `PDCA_WORKTREE` set. The #40 harness fix is in the harness working tree.
- Green leg: ran 67, failed 0.
- Red leg (production hunks reverted): ran 67, failed 67, collection errors 0.
- Verdict: `PDCA-EVIDENCE: C4 PASS`, exit 0. The worktree was restored afterwards: the
  regenerated diff is byte-identical to `patch.diff`.

**Against v2's rejected production code.** I put v2's `src/` hunks back and kept the new
test: 15 failed and 52 passed.
- Three plugin positions: `-1`, `None` and `"7"`.
- Two claim-key rows.
- Two `line` type rows.
- All 8 unholdable-number cases.

With this patch, all 67 pass.

**Target sessions.**
- `nox -R -s fmt lint types test-3.14 typos docs` all succeed:
  - ruff format and check;
  - mypy strict on 74 files;
  - 2459 tests passed, 15 deselected by marker;
  - typos, and the docs lint and links.
- `licences` was not re-run. The patch adds no dependency: `contracts.py` gains only
  `decimal`, from the standard library.

**Commit hooks.**
- gitleaks (`gitleaks stdin --redact --ignore-gitleaks-allow`, as in
  `.pre-commit-config.yaml`) is clean on all six touched files.
- No machine-local file is touched.

## Refuting the test

- **(a) Genuine red?** Yes.
  - With the production hunks reverted, 67 of 67 fail and none of them is a collection
    error. The module imports only `contracts`, `identity` and `reader`, and reaches the
    new names inside test bodies.
  - Against v2's production code, each round-2 finding's test goes red (15 cases, above).
  - The two window-bound mutants each turn the screen test red.
- **(b) Production path?** Yes.
  - Every ledger case goes through the real path: `reader.read()` on a `tmp_path` file,
    loaded by Beancount 3.2.3, then `Reading.existing()`.
  - Plugin cases load a real plugin module, as `tests/ledger/test_export.py:300-311`
    does.
  - Parse refusals run the real `parse_existing` on a document the reader produced.
- **(c) Fixture includes the fault?** Yes.
  - The plugin fixture gives the reviewer's exact `-1` line. It also gives `None` and a
    non-integer line, and `clean()` asserts the load has no errors.
  - The unholdable-number cases inject the reviewer's and the adversary's exact text, in
    their exact fields, under both a trapping and a non-trapping caller context.
  - The screen fixture has entries on both window bounds and one just outside.

## Housekeeping

- **`$PDCA_WORKTREE/.pdca-tmp/`** is untracked and not in `patch.diff`, which lists only
  `.oss-scanner`, `docs`, `src` and `tests` paths. It holds:
  - `probe/`: the Beancount plugin-position probe;
  - `v3/`: copies of the patched sources, used to restore after the v2 comparison;
  - `verify.log`: the C4 run.

  I did not delete it, because cleanup belongs to the harness. Anything that publishes
  with `git add -A` from this worktree must not pick it up.
- **`tests/ledger/test_existing.py` is intent-to-add** (`git add -N`) in the worktree, so
  that `git diff` includes it.
- **Bundle copies.** The test is also copied to `tests/ledger/test_existing.py` and to a
  flat `test_existing.py` in the bundle. Both are identical to the one in `patch.diff`.

No external dependencies were needed.

## Decisions for the human

1. A plugin entry's position is carried as given, or as `null`, rather than refused. This
   is a change to the wire shape (`file`/`line` nullable), made before any consumer
   exists.
2. The claim-key rule (5) goes beyond the brief's listed parse checks. It is a small rule
   of the same kind. Drop it if you want the parse rules to be exactly the brief's.
3. Still open from v2: refusing any non-empty `errors` rather than dropping the field, and
   a single exact Decimal summation path.
