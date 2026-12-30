# issue_319: `propose` classifies the pending rows (attempt 4)

Base: `origin/main` at `57a9443`. Line numbers are those of the patched tree unless marked
*base*. The patch starts from attempt 3, whose code the review judged right but for one
regression.

The brief's third carry-forward block breaks off after "Three clauses …:". I read the full
list in `iteration-v3/check-advisory-adversary.md`, where the brief points.

## The findings carried forward

| Finding | Answer |
|---|---|
| `propose … >&-` fails if a ledger plugin writes to descriptor 1 | Fixed in `cli.py:844`, `:862`. Test: `test_propose_classify.py:1406`, five ways of closing descriptors |
| Hold 4 is untested for a **kNN** proposal | `:1101` (three `KAPPA SEND` lines approved to `Assets:Pound`, then a new one) |
| `confidence` NULL for a rule is untested where kNN knows the line too | `:581` (a rule, a split rule, two rules that disagree) |
| `normaliser_version` after a changed profile is untested | `:720` (alone, and with a row the new profile lets a rule decide) |

### The regression: cause and fix

The review blamed the store being opened later. That is only the trigger. `_stdout_kept`
(base `cli.py:786`, `:813`) did nothing when descriptor 1 was closed on entry, so the next
file opened took its place. In attempt 3 that was `libffi.so`, which the numpy import
leaves open (read through `/proc/self/fd/1` during the load). The plugin's write was
refused and the load failed. On the base, SQLite happened to fill descriptor 1 first.

The fix opens descriptor 1 when it is closed, before anything else can take it. The rest of
`_stdout_kept` then treats it like any other. The store still opens after `load_inputs`, as
iteration 1 asked.

I ran 8 sets of closed descriptors against 6 plugin behaviours, on the base and on this
patch. All 48 `propose` cases now exit 0 with the row staged. The base fails 14 of them,
all with standard error closed. Attempt 3 failed 12, all with standard output closed; 6 of
those fail on the base too.
`export` keeps its exit codes; a plugin's words now go to standard error, where on the base
they could land in a file the plugin had open.

Rejected alternatives:

- **Open the store first again** (1 line moved): brings back iteration 1's finding, a
  refused input that upgrades the store.
- **Open `/dev/null` for writing**, as the review suggested (same size): the report, or
  `export`'s contracts, would vanish with no error for a caller whose `sys.stdout` is on the
  closed descriptor. It is opened for reading, so the write still fails and is reported.
- **Only point descriptor 1 at standard error** (saves the new 16-line helper, but needs a
  special case where `/dev/null` itself lands on descriptor 1): `export` would then print its
  contracts to standard error and exit 0 for that same caller. Reasoned, not run.

## What I changed beyond the findings

Each earlier round found clauses that could be broken with the suite still green, so I went
through the changed code clause by clause.

- `config.py:153`: a `[knn]` number of more than 4300 digits, or a value nested too deeply,
  ended in a traceback (exit 1). It is now a `ConfigError` (exit 2). `[knn]` holds the first
  numbers of this file. The message cannot name the key, as the TOML reader fails first.
- `staging.py:854`: the currency query has one "admitted" filter instead of one per column.
  The second could not be tested, since a rejected statement never records a balance.
- `disposition.py:241`: a redundant early return is gone (2 lines).
- New tests: each compared column altered alone (`:860`), a failed classification rolling
  back the admission (`:874`), versions on every kind of row (`:632`), stale mined rules
  (`:939`), a near but not equal memo (`:495`), two held sources in one split (`:1121`).
- Docs: `>&-` in ch.5, and that a rule's `auto` and the ambiguity flag are not recorded
  either (for #46).

## The patch as a whole

- `cli.py`: `_propose` (`:448`, base `:441`) reads the inputs (`:465`), then opens the store
  (`:466`). `_admit` (`:490`, base `:469`) admits and classifies in one transaction.
  `_report` (`:522`) holds the old report text.
- `pipeline/disposition.py` replaces the stub: `load_inputs` (`:90`), `_classifier_version`
  (`:123`), `disposition_rows` (`:138`; takes the rows as an argument for #279, writes
  nothing), `_columns` (`:214`), `_hold` (`:241`).
- `config.py:121`, `:179` (base `:55`, `:132`): the `[knn]` table.
- `staging.py:387`, `:404`, `:829`, `:854`, `:1245`: the columns, the reads, `classify_row`.
- `pipeline/rules.py:283`: `read()`, so the digest and the rules come from the same bytes.
- `tests/test_skeleton.py` (`IMPLEMENTED`), docs, docstrings.

## Refuting the test

- **(a) Genuine red?** Yes. `run-verify.sh`: 215 passed with the fix; 140 failed with the
  production change reverted (all 139 tests of the new module and one in
  `test_staging.py`), with no import error. Against attempt 3's `cli.py` and `config.py`, 10
  of the new cases fail: the four with descriptor 1 closed, and the six for the unreadable
  configurations.
- **(b) Production path?** Yes. Every case goes through `cli.main` or a subprocess, with the
  real reader, engine, index and SQLite store. The stale-rule test wraps `rules.classify`
  and calls the real one, because no column shows its effect. The version test raises two
  constants with `monkeypatch`.
- **(c) Fixture includes the fault?** Yes: descriptors really closed, a plugin really
  writing to descriptor 1, a rejected USD statement, a stale review file, a refused UPDATE,
  a version 4 store (a current one with version 5's only table dropped). Statuses and match
  sources no command produces yet are set with SQL.

**Mutation pass.** 124 single changes to the production code, each run against the new
module: none survives. The list is mine, so it shows what I thought of, not completeness.

**Gate.** `nox -s gate` passes every session on the final tree, 3659 tests, on Python 3.14
only. For 3.11 to 3.13 I only checked that the files compile and that the three parser
errors behind the refusals are the same. `gitleaks` finds nothing in the 13 files. The
verifier ran with `PDCA_DEPS_STAMP` pointing at a copy, because the instance is read-only
here.

## Judgement calls to check at sign-off

1. **A removed source keeps its stored proposal**, even if a rule changes meanwhile. The
   ledger is read for the configured sources only, so classifying again would drop a kNN
   proposal, which case 10 forbids.
2. **`tests/test_staging.py` is changed**, which the brief does not list. Two tests pinned
   "`propose` writes no classification".
3. `correlator._MULTI_CURRENCY_SOURCE` is imported although private: the brief wants that
   exact text and forbids editing `correlator.py`.
4. An older store can still be upgraded by a `propose` that fails **later** (a ledger that
   does not load). That is the base's behaviour, documented in ch.5.
5. `_stdout_kept` is shared, so the descriptor fix also reaches `export`, `review-file` and
   `decide`.

## For the human

- **State in the PR body:** until the next child lands (#232), a line already in the ledger,
  and both sides of a transfer, can get `create`, and a row approved meanwhile stays
  approved. An open review becomes stale for every row that gets a proposal, on purpose.
- kNN learns transfers the user approved in review (`decide.corrected_rows` keeps them; the
  `corpus` leaves them out). Hold 4 catches those into another currency only.
- The status text in `README.md:18` was out of date before this change (it does not mention
  `propose`). I left it alone.
- No undeclared external dependency came up. My probes, the mutation script and its log are in
  the worktree under `.pdca-work/`, outside the patch.
