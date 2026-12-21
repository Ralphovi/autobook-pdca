# Build notes — issue 32 / review-file-render (iteration 2)

Base: `956a92c` (`pdca-integration/main-r746277a58d04`). Paths and line numbers below are
in the patched tree unless marked "base".

This iteration starts from iteration 1's patch (`iteration-v1/patch.diff`), applied
unchanged. It then fixes the five implementation-level findings in the carry-forward. The
four `may_premark` findings were reproduced first: each one's case is now a test that
fails against iteration 1's `review_file.py` (see *Test refutation* (a)).

## Iteration 2: what the carry-forward asked for, and what changed

| Finding | Fix | Where | Test |
|---|---|---|---|
| C5: a lone EUR/GBP `search` match pre-marked `a`, `held_match` = `search` | Where the match is `search` and its line has `fx_offered`, `_held_match` names no line. The row is then `?` (the existing "unconfirmed match" bar), and `a` on it decodes as a create. 0005 §7 (`0005-beancount-ledger.md:1218-1240`) says such an entry is "never matched automatically… the user confirms it with `m`… `a` on the line is then a create bound to exactly the candidates shown". | `review_file.py:345-354` | `test_a_search_match_on_a_line_section_7_offers_stays_for_m` (`tests/test_review_file.py:710`) |
| Empty-string destination is `a`, shown as `(none)` | A destination (or split posting account) must be truthy. | `review_file.py:281-285` | `empty_destination`, `empty_split_account` (`tests/test_review_file.py:282-290`), and `""` in the property test's domain (`:331`) |
| kNN split row is `a` | Barred when `splits` is set and the method is not `rule`. AGENTS.md: "Splits are rules-tier only". | `review_file.py:278` | `knn_split`; a split dimension in the property test |
| `a` while the shown account differs from the proposed one | Every destination, split account, the source account and each kNN candidate account must equal `_column(account)`. `_column` is the same escaping the file applies, so the check is against what the file actually prints. | `review_file.py:281-285` | `destination_with_space`, `destination_with_newline`, `split_account_with_space`, `source_with_space`, `knn_candidate_with_tab`; `"Ausgaben:Foo Bar"` in the property domain |
| Golden fixture: `PAYPAL` merchant pre-marked `a` by kNN | The description is now `KLETTERHALLE NORD`, an invented merchant with no flag. The golden bytes changed only in that column. | `tests/test_review_file.py:112`, `:136` | the golden test |

Also changed:

- **ch.5** *As built* pre-mark paragraph (`05-building-block-view.md:1279-1290`). It now
  says "named (not empty)". It also names the shown-as-proposed rule, the rules-tier-only
  split, and the provisional §7 match. Iteration 1's text ("the destination is known",
  which the adversary cited) was looser than the code.
- **Threat model** *Review file* entry (`.oss-scanner/threat_model.md:409-411`): one
  sentence on the three new refusals.
- **Spec correction (R1/R3, `held_match` for a `search` match):** `v1.md:372-377` and the
  R3 member table at `:554`. On the base the spec said "`review-file` MUST record
  `held_match` for every `search` match that a line of kind `m` stands for alone". That
  covered a line whose `fx_offered` is `true`, so `a` would decode as a **confirm** of an
  entry §7 says is never matched automatically. The spec is wrong on its own candidate
  topic there, so per the brief I corrected it. Now `held_match` is `null` where that line
  has `fx_offered` `true`, and `a` is §7's create over the candidates shown. This is the
  only spec change. Nothing outside the six topics was added.

### Choices in these fixes

- **The kNN candidates and the source account count toward "shown as proposed".** The
  finding named the destination, split postings and kNN candidates. I added the source
  account too, because it is printed on the split `.0` posting line. A row whose shown
  source differs from staging is not one to approve silently. Cost: rows are `?` where an
  account holds white space or a control character. A valid Beancount account never does.
- **I fixed C5 in `held_match`, not only in `may_premark`.** Barring `a` alone, and
  leaving `held_match` = `search`, would still let a user's typed `a` decode as a confirm
  (spec R4 table `v1.md:740`, "`confirm`: `a` on the row line where `held_match` is
  `search`"). So the record would still bind a §7-provisional entry without `m`. Naming no
  line fixes the mark and the decode together, in 4 changed lines
  (`review_file.py:348-354`). The bar in `may_premark` follows from it through the
  existing `unconfirmed` check (`:287-290`).
- A `chosen` match on an `fx_offered` line is still named and pre-marked `m`. That is the
  user's own earlier `m`, seen again (R4). The test asserts this.

## Read first: #205 is not on the folded base (unchanged from iteration 1)

The brief says Do builds on a base carrying #203, #204 and #205. The worktree carries only
#203 and #204 (`git log`: `956a92c pdca-integrate: issue_204`), and no #205 ref exists
locally. `v1.md:41-43` and its later "comes with #205" notes still stand.

NEEDS-HUMAN external dependency: #205 (review-file spec, R6 on `unverified` rows) — the `m` pre-marked on an `unverified` row's chosen/rebound match follows the brief's text only; it could not be checked against spec text, and the base's interim decide table (`v1.md` R4) would exit 5 on such a saved file.

```toml
[[doctor.checks]]
id    = "autobook-205"
cmd   = "! grep -q 'does not yet specify R6' \"${PDCA_WORKTREE:-${AUTOBOOK_REPO:-../autobook}}/docs/design/specs/review-file/v1.md\""
hint  = "fold or merge Ralphovi/autobook#205 before building on the review-file spec"
level = "WARN"
```

What to check when #205 lands: `_held_match` (`review_file.py:327`) marks `m` for
`approved` and `unverified`. `may_premark` (`:252`) never writes `a` on `unverified`.
Nothing creates `unverified` rows today, so the command is not affected.

## What changed (whole patch)

| Where | What |
|---|---|
| `src/autobook/pipeline/review_file.py:71-246` | typed rows; `repr` omits name and narration; no memo field |
| `:252` `may_premark` | the one pre-mark decision |
| `:306`, `:327`, `:364`, `:382` | offer, `held_match`, `u`, "every shown entry is on a line" |
| `:403-585` | amounts, escaping, comment lines, row/candidate/posting lines, layout |
| `:586-685` | `baselines`, row IDs, `write_review_file` (was the stub, base `:16-18`) |
| `:690`, `:720` | staging row → typed row; `review_pending` |
| `src/autobook/staging.py:696` | `pending_queue` reads six more columns; the filter is unchanged (base `:665-678`) |
| `staging.py:645`, `:654` | `record_review`, with the `# deferred: #46` line |
| `staging.py:738-745` | `new_ulid()` split out of `new_proposal_id()` (base `:706-724`) |
| `src/autobook/cli.py:53`, `:146`, `:384`, `:649` | exit 1 constant, subcommand, `_review_file` (writes as `_export` does), dispatch |
| `AGENTS.md:212-217` | the writer-rule exception |
| ch.5 `:22-30`, `:1262-1330`, the staging notes, the command-table row | built list, *Review file* as built, staging, command table |
| `docs/design/specs/review-file/v1.md:372-377`, `:554` | the one spec correction (above) |
| `.oss-scanner/threat_model.md:53-67`, `:402-420` | now describes the built code |
| `tests/test_skeleton.py:31` | `review_file` is no longer a stub |

The threat-model edit is not in the brief's *Scope*. The file's own header requires it for
any change that lands code, and the T2 gate checks it.

## Judgement calls to confirm at sign-off

1. **Pre-marking is stricter than the brief's four conditions.** `may_premark` also
   refuses these:
   - a status other than `pending`/`approved`;
   - an unknown number of currencies, or more than one;
   - no-create, orphaned and paused rows;
   - a §7 FX confirmation;
   - a trade line, a trade match or a trade-queued row;
   - settlement evidence;
   - no destination, or an empty one;
   - a create over a shown candidate;
   - (new) a split from below the rules tier;
   - (new) an account the file would show other than as proposed;
   - (new) a §7-provisional `search` match.
2. **A trade line is never `a`.** 0005 §18.1 lets a clean trade create be pre-marked when
   its rule has `auto: true`. Criterion (3) says a trade line row is not pre-marked, so I
   took the cautious side.
3. **A `search` match alone on its line *is* `a`**, with a candidate line under it. The
   spec's E6 `b8d1c4` and C116/C117 require it. Since this iteration that holds only where
   the line is not `fx_offered`.
4. **Row ID** = last 6 characters of the proposal ID, longer until unique. Rejected: the
   full proposal ID. It is 29 characters, and 43 on a candidate line (`<29>.m<12 hex>`),
   against 6 and 20.
5. **Escaping**: categories Cc, Cf, Cs, Zl and Zp become U+FFFD. Cf also catches
   zero-width joiners and the soft hyphen, so some emoji or non-Latin names show a U+FFFD.
   The name is display only and is never compared.
6. **Member names**: `gate_results` objects are `account`, `currency`, `result`;
   `row_revisions` is `{proposal_id: {"row_id", "revision"}}`.
7. **Deferring-evidence rows get no extra comment.** The "unrelated" offer is the evidence
   line itself (`-`, or `u` for a judgement in force), as in the spec's E2/E5.
8. **A recorded match no line stands for** is left unmarked, with `held_match` null. It
   does not raise.
9. **From staging**, a `knn` row shows its proposed account with `confidence` as the one
   candidate score. A row with `proposed_splits` set shows `(none)`.
10. **A corrupt staged row refuses the whole call** (exit 2, nothing recorded). `propose`
    cannot write such a row.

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
- **Spec correction**: R1/R3 `held_match` is `null` for a `search` match on an
  `fx_offered` line (0005 §7).
- The review is committed before the file is written. If the write fails, the recorded
  review is unused and harmless.
- The renderer-owned choices (row ID, layout, comment lines, escaping, member names) are in
  ch.5 *Review file*. #196 writes them into the spec.

## Not claimed

`v1.md`'s *Conformance* section asks #32's tests to cover every case for what
`review-file` writes and records. This test file covers the brief's criteria (1)–(7) and a
few of those cases (C73, C76, C116, the held-match form, pre-marking on re-review, and now
the §7-provisional match). It does **not** reproduce the E1–E6 files case by case.

## Test refutation

- **(a) Genuine red?** Yes, at two levels.
  - **Whole fix reverted.** `engine/scripts/run-verify.sh` reverted every production
    hunk: 67 of 72 failed, with 0 collection or setup errors (`PDCA-EVIDENCE: C4 PASS`).
    With the patch, all passed. The 5 that pass both ways are `test_skeleton.py`.
  - **This iteration's fix reverted.** I put iteration 1's `review_file.py` back and kept
    the new test file. Exactly the 10 new cases failed: the 8 new gate-failure
    parameters, the property test, and the §7-provisional test. The other 57 passed. With
    this iteration's file restored, all pass.
- **(b) Production path?** Yes. The renderer tests call the production `may_premark` and
  `write_review_file`, and the command tests call `cli.main` against a real SQLite store.
  The new tests use the same `_row`/`_render` helpers over the production dataclasses.
  Nothing is mocked.
- **(c) Fixture includes the fault?** Yes. Each case sets one faulty field on a row that
  otherwise passes every gate (`_row`'s default is pre-marked `a`;
  `test_the_passing_row_is_pre_marked`). Those faulty fields are an empty destination, an
  empty split account, a kNN split, white space or a newline in an account, and an
  `fx_offered` sole line with a `search` match. The property test crosses
  `""`/`"Ausgaben:Foo Bar"` and the split shape with all gate, currency and method values:
  3⁵·3·4·5·2 = 29,160 rows.

## Gates run

- `./engine/nox.sh gate` with `PDCA_WORKTREE`: fmt, lint, types, test (2208 passed,
  1 skipped, 15 deselected), licences, typos and docs all succeeded.
- One lint finding came up on the way and is fixed: PLR0911, too many returns in
  `_held_match`. The §7 check was folded into the existing `search` return.
- `engine/scripts/check-threat-model-touch.sh`: PASS.
- No push and no PR.
