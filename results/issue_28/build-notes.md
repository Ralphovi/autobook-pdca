# Build notes — issue 28 / bill-matcher (iteration 5)

Target: `Ralphovi/autobook @ main`. The patch is cut against the folded base `74d265b`
(`main` `7f84b1d` plus #27), the `$PDCA_WORKTREE` HEAD. Every `path:line` below refers to the
worktree with the patch applied.

## Start condition and #27's API

`src/autobook/pipeline/paperless.py` and `tests/fakes/paperless.py` are both on the base.
#27's API matches the brief's description:

- `Bill`: `paperless.py:143-153`;
- `BillQueryResult(bills, skipped)`: `:155-160`;
- `PaperlessReader.bills(*, document_types, created_from, created_to, total_field)`:
  `:172-187`;
- `FakePaperless(documents, *, document_types=…)`: `tests/fakes/paperless.py:32-53`;
- `SyntheticDocument(…, original_checksum=…)`: `tests/fakes/paperless_world.py:28-44`.

There is no difference to report. This patch changes nothing in #27's code or in the fake.

## What this iteration changes, and why

I started from iteration 4's patch (`iteration-v4/patch.diff`, the previous attempt the
carry-forward points to). It applies cleanly to the base. Every gating row passed on it:

- C4-ci;
- C4-verify, 26 of 31 red;
- C4-testenv-collect;
- T2 (touch).

No finding was raised against the production rules. The adversary and the security review
both confirmed rules 1–6 for every input the reader returns. So `match_bills`,
`read_and_match_bills` and the records are unchanged, apart from the module docstring. The
carry-forward asks for three fixes, and the reviewer's T2 FAIL adds a fourth. Each is below.

### 1. T5 — the boundary test now detects renamed dynamic imports

**Defect.** v4 recognised a dynamic import by how its callee was spelled (`_called`:
`import_module` or `__import__`). So `from importlib import import_module as load;
load("autobook.book")` produced no finding.

**Fix: refuse the means, not the call shape** (`tests/test_bill_matcher.py:537-605`).

- `IMPORTERS` (`:540`) and `_refused` (`:558-563`): an import statement that resolves to
  `importlib`, `imp`, `builtins`, `__builtin__`, `pkgutil`, `runpy` or `zipimport` (or a
  submodule of one) is refused. The name it is bound to does not matter, because the import
  itself is the violation.
- `RUN_TIME_IMPORTS` (`:543-545`) and `_spelled` (`:566-574`): `__import__`, `__builtins__`,
  `import_module`, `importlib`, `exec`, `eval` and `compile` are refused as an `ast.Name`, as
  an `ast.Attribute` attribute, and as an exact string constant. That covers
  `load = __import__`, `b.__import__` and `getattr(x, "__builtins__")["__import__"]`. The
  string match is exact, so prose that merely mentions these words passes. A self-test
  covers that.
- The ledger rule and the full dotted-name resolution are unchanged (`_full_names`,
  `:548-555`). Criterion (10)'s "fails on any `importlib.import_module`/`__import__` call"
  is a subset of the new rule.
- Self-tests, in the same test body as before, after the frozen-row and result-shape
  assertions (`:608`):
  - the reviewer's exact source, pinned to its exact problem list (`:635-639`);
  - 16 sources that must be caught (`:640-658`), the brief's four included;
  - 6 that must pass (`:659-667`), including `from autobook.pipeline.paperless import Bill`.

**Evidence (a probe, not a shipped test).** I appended one line to the real module's source
and ran v4's walk (the previous test file, still in the bundle at the time) and the new walk
on it:

| injected route | v4 walk | new walk |
|---|---|---|
| `from importlib import import_module as load` + call (the T5 case) | `[]` | 2 problems |
| `import importlib as loader` + `loader.import_module(...)` | caught | caught |
| `load = __import__` inside a function | `[]` | caught |
| `getattr(collections, '__builtins__')['__import__'](...)` | `[]` | caught |
| `exec('import autobook.book')` | `[]` | caught |
| `from pkgutil import resolve_name as find` + call | `[]` | caught |
| the unmodified module | `[]` | `[]` |

**Known limit** (stated in the walk's docstring, `:583-586`). A syntax walk reads names,
not values. An importer reached through a string built at run time (`"__imp" + "ort__"`) or
through another module's internals (`dataclasses.sys.meta_path` plus the loader API) is
beyond it. No static walk closes that in Python, and code like that stands out in review.

**Alternatives ruled out**, with costs:

- *An allowlist of the module's imports* (about 8 lines plus a set to maintain). It closes
  every import-statement route, but every new stdlib import, such as `import itertools`,
  would fail a test whose criterion is "nothing from `autobook.book`". It still would not
  close attribute chains like `dataclasses.inspect.importlib`. So it adds brittleness and
  leaves the remaining gap open.
- *Alias tracking* (about 40 lines: a per-scope symbol table that resolves `load` to
  `importlib.import_module` at each call). It follows `as` aliases, but not assignments
  (`f = importlib.import_module`) or containers. It is strictly weaker than refusing the
  import, and costs about five times the lines.

### 2. The residual wording (the adversary's two [impl] findings) — docs only

- **The linked copy missing from the read.** I used the adversary's wording: "missing from
  a batch's read for any reason (deleted, retyped to an unconfigured type, its total no
  longer readable, or its `created` date moved out of the range)". It is in ch.5
  (`05-building-block-view.md:493-497`) and the threat model (`threat_model.md:254-257`).
  - I also added "or has since been given a new checksum". A probe gave documents 10
    (checksum B, linked) and 11 (checksum A) → `('linked', 11, 1)`. It has the same root
    cause, and staging closes it the same way, by storing the linked checksums.
- **"Copies that disagree can only make a row ambiguous"** is now limited to the documents
  the two queries return. That wording is in four places:
  - ch.5, `:472-476`;
  - threat model, matcher bullet, `:67-71`;
  - threat model, input 7, `:138-142`;
  - the module docstring, `bill_matcher.py:12-21`.
- **New residual bullets**, in ch.5 (`:487-511`) and the threat model (`:248-270`):
  - a disagreeing copy that is not read (P1 and P2);
  - a skipped competing bill (the reviewer's second probe);
  - the checksum split (item 3).

Every claim was probed through the fake, using the test module's `read` and
`read_two_states` helpers:

| case | result |
|---|---|
| linked copy 11 skipped (empty total) | `('linked', 10, 1)`, skipped `missing_total: 1` |
| linked copy 11 retyped to `Privat` (unconfigured) | `('linked', 10, 1)` |
| linked copy 11 present | `('none', None, 0)` |
| P1: copy 21 `42.91` (no currency) | `('linked', 20, 1)`, conflicts 0, skipped `no_currency: 1` |
| P1: copy 21 `EUR42.91` (readable) | `('ambiguous', None, 1)`, conflicts 1 |
| P2: copy 21 created 200 days earlier | `('linked', 20, 1)` |
| P2: plus one row posted on that date | `('ambiguous', None, 1)` |
| competitor `EUR42.900` | `('linked', 7, 1)`, skipped `too_many_decimals: 1` |
| competitor readable | `('ambiguous', None, 2)` |

### 3. The reviewer's T2 FAIL: the checksum split

The threat model claimed only two cases. The reviewer's probe reproduces. Bill 3 and
credit note 7 share checksum A in S1 and checksum B in S2:

- each stable read gives `out`/`in` `('ambiguous', None, 1)`, conflicts 1;
- the mixed read gives `('linked', 3, 1)` and `('linked', 7, 1)`, conflicts 0.

Nothing in the data the matcher sees ties 3 to 7, so this cannot be closed in code within
the brief's two-query constraint. It is now the fifth residual, in ch.5 (`:509-511`) and
in the threat model (`:267-270`).

I recorded only what the matcher does. The *Known gaps* entry (`threat_model.md:248-253`)
says:

- each case is High once #41 writes links;
- the brief's two residuals are deferred to staging (build step 3);
- closing the other three needs more from #27's reader (which documents it skipped, or one
  consistent read), and "where that goes is not decided yet".

**I did not decide scope.** The C5 question, whether to reopen scope for a consistent read
or accept the residual, stays with the human (`deferred-findings.json`).

### 4. Small accuracy fixes

- ch.5 *Package layout* (`05-building-block-view.md:19-22`) now lists `bill_matcher` among
  the built blocks that export a real API. v4 missed it. It mirrors `IMPLEMENTED` in
  `tests/test_skeleton.py:25`.
- ch.6 §6.4 step 2 (`06-runtime-view.md:210-217`): "(it changed between the queries)"
  becomes "(by both queries, or as two different records, because it changed while it was
  read)". This matches ch.5's rule 1, and the step now points to ch.5's residuals.

## Unchanged from v4

**Production code** (`src/autobook/pipeline/bill_matcher.py`):

| What | Where |
|---|---|
| records | `BankRow` `:129`, `MatchConfig` `:173`, `BillForm` `:218`, `BillMatch` `:235`, `BillMatching` `:251`, `BillMatchReport` `:268` |
| rule 1, grouping by checksum or ID, transitively | `_invoices` `:302-327` |
| rule 1, conflicts and consumed | `_invoice` `:330-350` |
| rule 2, fit and window | `_fit` `:356-364`, `_in_window` `:367-370` |
| rule 2, candidates (a consumed consistent invoice dropped, a conflicting one kept) | `_candidates` `:373-403` |
| rules 3–6 | `_pairs` `:406-434` |
| query range, overflow-safe (ordinals, clamped) | `_created_range` `:474-488` |
| entry points | `match_bills` `:491-524`, `read_and_match_bills` `:527-568` |

It follows the brief's peers:

- the `Sign` convention: `contracts.py:69-73`;
- frozen records that check themselves, with the check as a module function:
  `contracts.py:106-128`, `classifier.py:107-133`.

**Tests** (`tests/test_bill_matcher.py`), by criterion:

| criterion | test |
|---|---|
| (1) | `:297` |
| (2) | `:308` |
| (3) | `:321` |
| (4) | `:344` |
| (5) | `:352` |
| (6) | `:369` |
| (7) | `:380` |
| (8) | `:398` |
| (9) | `:477`, with `mixed_batch` `:417` |
| (10) | `:608` |
| (11) | `:673`, `:712`, `:726`, and the counts in each (12) test |
| (12a)–(12g) | `:739`, `:750`, `:760`, `:780`, `:806`, `:820`, `:836` |

Beyond those, `:846` covers one document given as two records, and `:862` and `:884` check
the inputs.

## Refuting my own test

**(a) Genuine red? Yes.** `engine/scripts/run-verify.sh` reverted the non-`tests/` hunks,
which puts the stub back:

- 26 of 31 failed, each with `AttributeError` inside its body;
- there were 0 setup errors and 0 collection errors;
- with the patch, 31 of 31 pass;
- the 5 that pass red are `tests/test_skeleton.py`.

For the T5 change itself:

- the new assertion at `:636` is false under v4's walk, which returns `[]` (probe above);
- the real-module assertion at `:632` fails whenever the module carries any of the six
  injected routes.

**(b) Production path? Yes.**

- The tests call `bm.read_and_match_bills` and `bm.match_bills` over #27's real
  `FakePaperless`.
- `Recording` (`:202`) and `TwoStates` (`:232`) only choose which fake answers. They
  re-implement nothing.
- The walk parses the production module's own source, `Path(bm.__file__)` (`:632`).

**(c) Fixture includes the fault? Yes.**

- The documents include the disagreeing copies, the retyped documents and the used-up
  conflicting invoice (12g).
- The two-state reader really changes documents between the two queries.
- The walk's self-test includes the reviewer's exact failing source.

## Gates and hooks run (the project's runners)

- `./engine/nox.sh gate -r` (fmt, lint, mypy --strict, test-3.14, licences, typos, docs):
  all succeeded. Before that, `./engine/nox.sh fmt -r -- --fix` reformatted one line I had
  written over 96 columns. There is no other formatter change.
- `./engine/scripts/run-verify.sh`: `C4 PASS — red without the fix (26 of 31 failed),
  green with it`.
- `./engine/scripts/check-threat-model-touch.sh`: the threat model was updated alongside
  `bill_matcher.py`.
- The commit hooks (`.pre-commit-config.yaml`): `gitleaks stdin --redact
  --ignore-gitleaks-allow` found every changed file clean. No machine-local file is in the
  patch.
- **C4-testenv-collect was not run here, deliberately.** It builds the shared compose
  project `autobook-pdca-l${PDCA_LANE:-0}`. `PDCA_LANE` is unset in this session and the
  driver runs 3 lanes, so a run here could clobber another bundle's lane. Check runs it in
  the right lane. The test module imports exactly what v4's did, and v4's collect passed
  with 728 tests. Docker was up, so this is not a missing dependency.

## Left for the human (the deferred findings, not build work)

These are held in `deferred-findings.json`, and none of them is touched here:

- the prior-art corroboration (C1, T5);
- the C5 choice between a consistent read and accepting the residual;
- the options the adversary raised about the invariant and #27's API (accept the residuals,
  name the skipped checksums in `BillQueryResult`, or have #29 or #41 downgrade on
  `skipped`);
- the plan-review notes on the brief.

The brief also leaves two questions open for sign-off: the exact-match and
confirmed-correspondent policy, and whether mutable paperless data is acceptable for D3 and
D4.

No external dependency was missing. Everything the binding host red→green needs was present.
