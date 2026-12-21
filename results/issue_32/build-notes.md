# Build notes — issue 32 / review-file-render (iteration 3)

Base: `956a92c` (`pdca-integration/main-r746277a58d04`). Paths and line numbers below are
in the patched tree unless marked "base".

This iteration starts from iteration 2's patch (`iteration-v2/patch.diff`), applied
unchanged. It then fixes the carry-forward's I1–I4 and the optional D3. Everything the
sign-off said to keep stays as built: the row-ID form, the layout, the escaping, the
v1.md:373-377 FX-provisional rule, all-`?` command output, and the #128 `out_of_scope`
deferral. `unverified` pre-marking still follows the brief, pending #205/#211. The
patch is not split (sign-off: "do NOT split").

## Iteration 3: what the carry-forward asked for, and what changed

| Finding | Fix | Where | Test |
|---|---|---|---|
| **I1** (T5): covered settlement evidence renders `-` when `deferring_evidence` is unset, so an unchanged save ends the judgement | `_allows_u` now finds settlement-evidence lines from the row's `settlement` screens, whatever `deferring_evidence` says. Those screens are what the review records in `shown.settlement`, and `decide` takes R5's judgement lines from that record (`v1.md:1130-1134`, *judgement lines*). The guard `if row.deferring_evidence:` is gone. | `review_file.py:397-406` | `test_a_judged_line_of_shown_settlement_evidence_keeps_its_u` (`tests/test_review_file.py:796`): offer `full`, the line recorded in `shown.settlement`, row `?`, line `u`; the same line not judged is `-` |
| **I2**: each pre-mark bar needs a single-cause case | New parameters, each on a row that is otherwise `a`: `out_of_scope` (gates passed, `multi_currency=False`), `fx_ground`, `trade_queued`, and `settlement_screen_on_the_confirmed_line` (a `search` match alone on its line, with the line's entry in a `settlement` screen and `deferring_evidence` unset) | — (tests only) | `tests/test_review_file.py:353-366`. Mutation-checked: see *Test refutation* (a) |
| **I3** (C5): escaping can change the shown currency on an `a` row | `_column(row.currency) == row.currency` is part of the shown-as-proposed condition | `review_file.py:303` | `currency_with_space` (`"EU R"`, `tests/test_review_file.py:337`) |
| **I4**: a destination that equals a placeholder is `a` | `_shown_as_proposed` refuses an account in `_PLACEHOLDERS` = `(none)`, `(split)`, `(orphaned match)`. These are now named constants, and `_account_column` and the candidate `(split)` columns use them too. The rule covers each destination, each split posting account and the source account, which is shown on a split's `.0` line. | `review_file.py:71-75`, `:319-324`, `:298-299`, `:522-528` | `destination_reads_none`, `destination_reads_split`, `destination_reads_orphaned`, `split_account_reads_split`, `source_reads_none` (`tests/test_review_file.py:339-350`); `"(none)"` added to the property test's destination domain (`:384`) |
| **D3** (optional): name the proposal ID in the exit-2 message | `review_pending` builds the typed rows one by one. A staged row that cannot become one raises `UnshowableRowError(proposal_id)`, raised `from None` so no message that quotes the row survives. The message names the ID only when it matches `^AB-<ULID>$`. Otherwise, and for any other `TypeError`/`ValueError`, it stays "a staged row cannot be shown; nothing was recorded". `ReviewRow` now checks that its text fields are `str`, so a `BLOB` name fails at construction (attributed) and not later inside rendering (unattributed). | `review_file.py:225-230`, `:749-777`; `cli.py:401-406` | `test_a_row_that_cannot_be_shown_is_named_by_its_proposal_id` (`tests/test_review_file.py:1206`). The existing no-leak test still covers the malformed-ID case (`"GEHEIMNAME"` as `proposal_id` never appears). |

Docs touched in this iteration:

- ch.5 *As built*: the exit-2 message names the proposal ID (`05-building-block-view.md:1268-1270`);
  the currency and placeholder rule (`:1283-1287`); and a new paragraph on `u` and
  `shown.settlement` (`:1295-1298`).
- Threat model *Review file*: the placeholder and currency refusals (`.oss-scanner/threat_model.md:409-412`).
- No spec (`v1.md`) change in this iteration. I1 *follows* the spec (R5 *Keeping and
  replacing it*, "Which lines allow `u` does not depend on the judgement"). It does not
  correct it.

### Choices in these fixes

- **I1: I removed the cause, not a symptom.** One option was to keep `deferring_evidence`
  as the gate and make the record agree with it, by leaving `shown.settlement` out
  unless the flag is set. I rejected that. `shown` is what the review *showed* (R3,
  `v1.md:557`), and every entry a screen found must be on a line and in the record
  (`_check_shown`, `review_file.py:411`). Hiding it would break R3. The other option,
  deriving the line set from the record, is what `decide` does. So the renderer now uses
  the same source. `deferring_evidence` still has two uses: it bars `a`, and it gives the
  offer `full` to a row whose typed input carries the flag without a screen.
- **I4 covers the source account too.** The finding named the destination. A source
  account that reads `(none)` is shown on a split's `.0` posting line, so a row with
  such a source is not one to approve silently. Cost: none in practice. A Beancount
  account cannot begin with `(`.
- **D3 keeps the message free of row content.** A malformed ID could be anything a corrupt
  store holds, so it is never echoed. `post_date` errors are raised inside the base's
  `staging.pending_queue` (`staging.py:708`, `datetime.date.fromisoformat`), before any
  row is attributed, so they keep the generic message. I did not move that parse: it is
  base code that `propose`'s tests cover, and the generic message is still correct.
- **The `orphaned` bar in `may_premark` is redundant, and I kept it.** `ReviewRow` refuses
  an orphaned row without a match (`review_file.py:242-243`), and `_held_match` names
  no line for an orphaned claim. So the "unconfirmed match" bar always bars the row first,
  and deleting `or row.orphaned` leaves the suite green (checked). No single-cause test
  can exist for it. I kept it as explicit defence, so the bar does not rest on
  `_held_match`'s internals, and said so in a comment (`review_file.py:285`). The
  alternative is to delete the line (−2 lines). That is equally safe today, but if
  `_held_match` ever named a line for an orphaned row, the row could be pre-marked.

## Read first: #205 is not on the folded base (unchanged since iteration 1)

The brief says Do builds on a base carrying #203, #204 and #205. The worktree carries only
#203 and #204 (`git log`: `956a92c pdca-integrate: issue_204`), and no #205 ref exists
locally. `v1.md` R6 still says "`unverified` rows. Specified with #205" (`v1.md:1180-1181`).

NEEDS-HUMAN external dependency: #205 (review-file spec, R6 on `unverified` rows) — the `m` pre-marked on an `unverified` row's chosen/rebound match follows the brief's text only; it could not be checked against spec text, and the base's interim decide table (`v1.md` R4) would exit 5 on such a saved file.

```toml
[[doctor.checks]]
id    = "autobook-205"
cmd   = "! grep -q 'Specified with \\[#205\\]' \"${PDCA_WORKTREE:-${AUTOBOOK_REPO:-../autobook}}/docs/design/specs/review-file/v1.md\""
hint  = "fold or merge Ralphovi/autobook#205 before building on the review-file spec"
level = "WARN"
```

What to check when #205 lands: `_held_match` (`review_file.py:354`) marks `m` for
`approved` and `unverified`. `may_premark` (`:265`) never writes `a` on `unverified`.
Nothing creates `unverified` rows today, so the command is not affected.

## What changed (whole patch)

| Where | What |
|---|---|
| `src/autobook/pipeline/review_file.py:78-259` | typed rows; `repr` omits name and narration; no memo field; text fields must be `str` |
| `:265` `may_premark`, `:319` `_shown_as_proposed` | the one pre-mark decision |
| `:333`, `:354`, `:391`, `:411` | offer, `held_match`, `u`, "every shown entry is on a line" |
| `:429-613` | amounts, escaping, comment lines, row/candidate/posting lines, layout |
| `:615-713` | `baselines`, row IDs, `write_review_file` (was the stub, base `:16-18`) |
| `:719`, `:749`, `:760` | staging row → typed row; `UnshowableRowError`; `review_pending` |
| `src/autobook/staging.py:696` | `pending_queue` reads six more columns; the filter is unchanged (base `:665-678`) |
| `staging.py:645`, `:654` | `record_review`, with the `# deferred: #46` line |
| `staging.py:738-760` | `new_ulid()` split out of `new_proposal_id()` (base `:706-724`) |
| `src/autobook/cli.py:53`, `:146`, `:384`, `:671` | exit 1 constant, subcommand, `_review_file` (writes as `_export` does), dispatch |
| `AGENTS.md:212-217` | the writer-rule exception |
| ch.5 `:22-30`, `:1262-1336`, the staging notes, the command-table row | built list, *Review file* as built, staging, command table |
| `docs/design/specs/review-file/v1.md:372-377`, `:554` | the one spec correction (iteration 2: `held_match` null for a `search` match on an `fx_offered` line, 0005 §7) |
| `.oss-scanner/threat_model.md:53-67`, `:402-421` | now describes the built code |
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
   - a split from below the rules tier;
   - an account the file would show other than as proposed;
   - a §7-provisional `search` match;
   - (new) a currency the file would show other than as recorded;
   - (new) an account that reads as a placeholder.
2. **A trade line is never `a`.** 0005 §18.1 lets a clean trade create be pre-marked when
   its rule has `auto: true`. Criterion (3) says a trade line row is not pre-marked, so I
   took the cautious side.
3. **A `search` match alone on its line *is* `a`**, with a candidate line under it. The
   spec's E6 `b8d1c4` and C116/C117 require it. That holds only where the line is not
   `fx_offered`, and only where no settlement evidence is shown.
4. **Row ID** = last 6 characters of the proposal ID, longer until unique. Rejected: the
   full proposal ID. It is 29 characters, and 43 on a candidate line, against 6 and 20.
5. **Escaping**: categories Cc, Cf, Cs, Zl and Zp become U+FFFD, as does white space in a
   column before the description.
6. **Member names**: `gate_results` objects are `account`, `currency`, `result`;
   `row_revisions` is `{proposal_id: {"row_id", "revision"}}`.
7. **Deferring-evidence rows get no extra comment.** The "unrelated" offer is the evidence
   line itself (`-`, or `u` for a judgement in force), as in the spec's E2/E5.
8. **A recorded match no line stands for** is left unmarked, with `held_match` null.
9. **From staging**, a `knn` row shows its proposed account with `confidence` as the one
   candidate score. A row with `proposed_splits` set shows `(none)`.
10. **A corrupt staged row refuses the whole call** (exit 2, nothing recorded). It is now
    named by its proposal ID where that is well-formed (D3).

## Deviations and obligations for the PR body

- **Writer rule**: `review-file` writes staging before #38, under `propose`'s
  `BEGIN IMMEDIATE` stopgap. The human decided this at Plan. AGENTS.md is amended.
- **`out_of_scope` rows are not listed** by the command, although the spec shows them for
  `m` (`v1.md:81-87`). Staging has no gate result, no no-create kind and no currency
  count. Owner: #128. `test_an_out_of_scope_row_is_not_listed_until_staging_can_show_it`
  pins today's behaviour. NEEDS-HUMAN per the brief: confirm the deferral.
- **No account list read** (0005 §4.2 `:236` says "read (account list)"): the file shows
  what staging records, and #194's parser checks accounts against the live chart.
- **#46**, both obligations: #194 skips the tuple comparison while `version_tuple` is
  NULL; the version gate must treat a NULL-tuple review as stale.
- **Every row from the command is `?`** until classification and gates write to staging.
- **Spec correction** (iteration 2): R1/R3 `held_match` is `null` for a `search` match on
  an `fx_offered` line (0005 §7).
- The review is committed before the file is written. If the write fails, the recorded
  review is unused and harmless.
- The renderer-owned choices (row ID, layout, comment lines, escaping, member names) are in
  ch.5 *Review file*. #196 writes them into the spec.

## Not claimed

`v1.md`'s *Conformance* section asks #32's tests to cover every case for what
`review-file` writes and records. This test file covers the brief's criteria (1)–(7) and a
few of those cases (C73, C76, C116, the held-match form, pre-marking on re-review, the
§7-provisional match, and now R5's `u` on shown settlement evidence). It does **not**
reproduce the E1–E6 files case by case.

## Test refutation

- **(a) Genuine red? Yes, at three levels.**
  - **The whole fix reverted.** `engine/scripts/run-verify.sh` (with `PDCA_BUNDLE` and
    `PDCA_WORKTREE` set) reverted every production hunk. Result: 80 of 85 failed, with 0
    setup or collection errors (`PDCA-EVIDENCE: C4 PASS — red without the fix (80 of 85
    failed), green with it`). The 5 that pass both ways are `test_skeleton.py`.
  - **Only this iteration's fix reverted.** I put back iteration 2's `review_file.py` and
    `cli.py` and kept the new test file. Exactly 9 failed and 71 passed. The 9 are:
    - `currency_with_space` (I3);
    - `destination_reads_none`, `destination_reads_split`, `split_account_reads_split`
      and `source_reads_none` (I4);
    - the property test, through its new `"(none)"` value;
    - `test_a_judged_line_of_shown_settlement_evidence_keeps_its_u` (I1);
    - the two D3 parameters.

    `destination_reads_orphaned` stayed green on iteration 2, because `(orphaned match)`
    contains a space and the existing escaping check already refuses it.
  - **Each pre-mark bar deleted, one at a time (I2).** Each of these mutations turned
    exactly its single-cause case red:
    - `or row.out_of_scope` → `[out_of_scope]`;
    - `or row.fx_ground` → `[fx_ground]`;
    - `or row.trade_queued` → `[trade_queued]`;
    - `or row.trade_match` → `[trade_match]`;
    - `clearing_destination` → `[trade_line]`;
    - `paused` → `[paused]`;
    - the `deferring_evidence` half of `_has_evidence` → `[settlement_evidence]`;
    - the screen half → `[settlement_screen_on_the_confirmed_line]`, plus the I1 test;
    - the status bar → `[skipped]`, `[unverified]`;
    - `multi_currency` → `[currencies_unknown]`, `[multi_currency]`;
    - the `!= source` test → `[destination_is_source]`, `[split_to_source]`;
    - the source shown-as-proposed check → `[source_with_space]`, `[source_reads_none]`;
    - the kNN check → `[knn_candidate_with_tab]`;
    - the currency check → `[currency_with_space]`;
    - the placeholder check → the four I4 cases;
    - `queue_reason` → `[queue_reason]`.

    The one exception is `or row.orphaned`, which is redundant (see *Choices*). The
    file was restored byte for byte after each mutation (checked against `patch.diff`).
- **(b) Production path? Yes.** The renderer tests call the production `may_premark` and
  `write_review_file`. The command tests call `cli.main(["review-file"])` against a real
  SQLite store in `tmp_path`. Nothing is mocked. The D3 test seeds a real staged row
  with a float amount or a `BLOB` name.
- **(c) Fixture includes the fault? Yes.** Each case sets one faulty field on a row that
  otherwise passes every gate (`_row`'s default is pre-marked `a`;
  `test_the_passing_row_is_pre_marked`). The I1 fixture has the actual failing shape: a
  `settlement` screen holding the judged entry, `unrelated=True` on its line, and
  `deferring_evidence` False, which the test asserts. The D3 fixture is a corrupt
  staged row beside a good one, read through the real `pending_queue`.

## Gates run

- `./engine/nox.sh gate` with `PDCA_WORKTREE`: every session succeeded:
  - fmt;
  - lint (ruff 0.14.2);
  - types (mypy --strict);
  - test (2221 passed, 1 skipped, 15 deselected);
  - licences, typos and docs.
- One lint finding came up on the way and is fixed: PLR0911 on `cli._review_file`. The
  D3 branch is folded into the existing `(TypeError, ValueError)` handler, with no extra
  return.
- `engine/scripts/check-threat-model-touch.sh`: PASS.
- No push and no PR.
