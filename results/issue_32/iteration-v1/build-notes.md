# Build notes — issue 32 / review-file-render

Base: `956a92c` (`pdca-integration/main-r746277a58d04`). Paths and line numbers below are
in the patched tree unless marked "base".

## Read first: #205 is not on the folded base

The brief says Do builds on a base carrying #203, #204 and #205. The worktree carries only
#203 and #204 (`git log`: `956a92c pdca-integrate: issue_204`), and no #205 ref exists
locally. `v1.md:41-43`, `:999` and `:1177-1178` still say the `unverified` part "comes
with #205".

NEEDS-HUMAN external dependency: #205 (review-file spec, R6 on `unverified` rows) — the `m` pre-marked on an `unverified` row's chosen/rebound match follows the brief's text only; it could not be checked against spec text, and the base's interim decide table (`v1.md` R4) would exit 5 on such a saved file.

```toml
[[doctor.checks]]
id    = "autobook-205"
cmd   = "! grep -q 'does not yet specify R6' \"${PDCA_WORKTREE:-${AUTOBOOK_REPO:-../autobook}}/docs/design/specs/review-file/v1.md\""
hint  = "fold or merge Ralphovi/autobook#205 before building on the review-file spec"
level = "WARN"
```

What to check when #205 lands: `_held_match` (`review_file.py:321`) marks `m` for
`approved` and `unverified`. `may_premark` (`:252`) never writes `a` on `unverified`.
Nothing creates `unverified` rows today, so the command is not affected.

## What changed

| Where | What |
|---|---|
| `src/autobook/pipeline/review_file.py:71-246` | typed rows; `repr` omits name and narration; no memo field |
| `:252` `may_premark` | the one pre-mark decision |
| `:300`, `:321`, `:354`, `:372` | offer, `held_match`, `u`, "every shown entry is on a line" |
| `:393-575` | amounts, escaping, comment lines, row/candidate/posting lines, layout |
| `:576-676` | `baselines`, row IDs, `write_review_file` (was the stub, base `:16-18`) |
| `:680`, `:710` | staging row → typed row; `review_pending` |
| `src/autobook/staging.py:268-273`, `:696` | `pending_queue` reads six more columns; the filter is unchanged (base `:665-678`) |
| `staging.py:645`, `:654` | `record_review`, with the `# deferred: #46` line |
| `staging.py:738-745` | `new_ulid()` split out of `new_proposal_id()` (base `:706-724`) |
| `src/autobook/cli.py:53`, `:146`, `:384`, `:667` | exit 1 constant, subcommand, `_review_file` (writes as `_export` does), dispatch |
| `AGENTS.md:212-217` | the writer-rule exception |
| ch.5 `:22-30`, `:1262-1325`, `:1624-1645`, `:1809` | built list, *Review file* as built, staging notes, command table |
| `.oss-scanner/threat_model.md:53-67`, `:402-416` | now describes the built code |
| `tests/test_skeleton.py:31` | `review_file` is no longer a stub |

The threat-model edit is not in the brief's *Scope*. The file's own header requires it for
any change that lands code, and the T2 gate checks it.

**Spec corrections: none.** `v1.md` is untouched.

## Judgement calls to confirm at sign-off

1. **Pre-marking is stricter than the brief's four conditions.** `may_premark` also
   refuses: not `pending`/`approved`; number of currencies unknown or more than one;
   no-create, orphaned, paused; §7 FX confirmation; trade line, trade match or
   trade-queued; settlement evidence; no destination; a create over a shown candidate.
2. **A trade line is never `a`.** 0005 §18.1 lets a clean trade create be pre-marked when
   its rule has `auto: true`. Criterion (3) says a trade line row is not pre-marked, so I
   took the cautious side. S1 (#127) or order 7 has to relax it deliberately.
3. **A `search` match alone on its line *is* `a`**, with a candidate line under it. The
   spec's E6 `b8d1c4` and C116/C117 require it. Criterion (3)'s "a row with candidate lines …
   None of these is pre-marked `a`" I read as the special rows of the batch.
4. **Row ID** = last 6 characters of the proposal ID, longer until unique. Rejected: the
   full proposal ID, which is 29 characters, and 43 on a candidate line
   (`<29>.m<12 hex>`), against 6 and 20.
5. **Escaping**: categories Cc, Cf, Cs, Zl, Zp become U+FFFD. Cf also catches zero-width
   joiners and the soft hyphen, so some emoji or non-Latin names show a U+FFFD. The name
   is display only and is never compared.
6. **Member names**: `gate_results` objects are `account`, `currency`, `result`;
   `row_revisions` is `{proposal_id: {"row_id", "revision"}}`.
7. **Deferring-evidence rows get no extra comment.** The "unrelated" offer is the evidence
   line itself (`-`, or `u` for a judgement in force), as in the spec's E2/E5.
8. **A recorded match no line stands for** (e.g. C136's edit, which keeps the
   `autobook-id`) is left unmarked with `held_match` null. It does not raise, because one
   such row must not stop the batch. The same holds if two lines carry the recorded
   identity (an edited copy): R3's "`null` where the row has none of these".
9. **From staging**, a `knn` row shows its proposed account with `confidence` as the one
   candidate score. A row with `proposed_splits` set shows `(none)`: no stored format is
   defined, nothing writes the column, and one account would not be what gets booked.
10. **A corrupt staged row refuses the whole call** (exit 2, nothing recorded): a
    non-integer amount, a bad date, a non-`AB-` ID, or non-UTF-8 text. `propose` cannot
    write any of these.

## Deviations and obligations for the PR body

- **Writer rule**: `review-file` writes staging before #38, under `propose`'s
  `BEGIN IMMEDIATE` stopgap. The human decided this at Plan. AGENTS.md is amended.
- **`out_of_scope` rows are not listed** by the command, although the spec shows them for
  `m`. Staging has no gate result, no no-create kind and no currency count. Owner: #128.
  A test pins today's behaviour. NEEDS-HUMAN per the brief: confirm the deferral.
- **No account list read** (0005 §4.2 says "read (account list)"): the file shows what
  staging records, and #194's parser checks accounts against the live chart.
- **#46**, both obligations: #194 skips the tuple comparison while `version_tuple` is
  NULL; the version gate must treat a NULL-tuple review as stale.
- **Every row from the command is `?`** until classification and gates write to staging.
- The review is committed before the file is written. If the write fails, the recorded
  review is unused and harmless.
- Renderer-owned choices (row ID, layout, comment lines, escaping, member names) are in
  ch.5 *Review file*; #196 writes them into the spec.

## Not claimed

`v1.md`'s *Conformance* section asks #32's tests to cover every case for what
`review-file` writes and records. This test file covers the brief's criteria (1)–(7) and a
few of those cases (C73, C76, C116, the held-match form, pre-marking on re-review). It
does **not** reproduce the E1–E6 files case by case. Which entries become candidates is
correlation's job (order 7), so those cases would be hand-typed input here.

## Test refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` reverted every non-test hunk:
  58 of 63 failed, 0 collection or setup errors. With the patch, 63 passed. The 5 that
  pass both ways are `test_skeleton.py`; every test in `test_review_file.py` fails without
  the fix.
- **(b) Production path?** Yes. The renderer tests call `write_review_file` and
  `may_premark`. The command tests call `cli.main`, plus one child process for the real
  descriptor 1, against a real SQLite store made by `staging.open_store`. No mock of
  review-file behaviour. Faults are injected through the clock (same-millisecond IDs), the
  store's contents and mode, a trace callback, and a failing `sys.stdout`.
- **(c) Fixture includes the fault?** Yes. Each gate failure is set on an otherwise
  passing row, and the property test crosses all gate fields, currency count, method and
  destination. The store holds the `out_of_scope`, non-pending, float-amount and
  hostile-text rows. The hostile payload holds every character criterion (7) names, and a
  fake row line.

## Gates run

`./engine/nox.sh gate` with `PDCA_WORKTREE`: fmt, lint, types, test (2199 passed, 1
skipped, 15 deselected), typos, licences and docs all succeeded. `gitleaks stdin` over each
touched file reported nothing. No push and no PR.
