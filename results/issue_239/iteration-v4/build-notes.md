# Build notes: issue_239, reader-existing-core (iteration 4)

Base: the stack base `pdca-integration/main-rd25cefd884af` (`2ec2ca9`), the worktree's
`HEAD`. Line numbers refer to the patched tree in `$PDCA_WORKTREE`. `patch.diff` applies
cleanly to `2ec2ca9`, checked against a scratch index.

This attempt starts from `iteration-v3/patch.diff`, applied unchanged. It then changes
only what the round-3 carry-forward names: the human's two findings, plus the optional
cost label. Everything else in v3 is as it was: eligibility, exact summation, positions,
the refusal of text `Decimal` cannot hold, the claim-key rule, the refusal of `errors`
and the threat-model edit. The v1 to v3 build notes still describe those parts.

Compared with v3, nine code lines change, in three files: 4 in `contracts.py`, 3 in
`reader.py` (one of them the import) and 2 in `identity.py`. The rest of this round's
delta is comments, docstrings, one docs bullet and tests.

## 1. C5/T5: a plugin transaction with no flag or narration aborted the request

**Cause.** There were two layers, and both refused a value Beancount's own types allow.
In Beancount 3.2.3, `data.Transaction` declares `flag: Optional[Flag]` and
`narration: Optional[str]`.

- `ExistingEntry` (v3) required a non-empty `flag` and a `narration` that is text.
  `_existing_entry` hid this with `cast(str, …)`. Building `ids` raised `ContractError`,
  so the whole request failed: no ids, no candidates, no screen.
- `identity.encode` (on main) raised `TypeError` for a `None` flag or narration. So even
  with the contract fixed, `_candidates` and `_screen` could not hash the entry.

**Probe.** I wrote a plugin that adds one balanced, ID-carrying transaction and varies
one field at a time. Each was run with `reader.read`, then `Reading.existing`:

| Plugin gives | Before (v3) | Now |
|---|---|---|
| flag `None` | clean load; `existing` raises `ContractError` | listed, matched, screened |
| narration `None` | clean load; `existing` raises `ContractError` | listed, matched, screened |
| flag `""` | clean load; `existing` raises `ContractError` (must not be empty) | listed, matched, screened |
| narration `""`, flag `"XY"`, tags/links `None` | already worked | unchanged |
| an unbooked `CostSpec` cost | clean load; `existing` raises `TypeError` | unchanged; see Decision 1 |
| flag `42` (not `str`) | clean load; `existing` raises `ContractError` | unchanged: outside Beancount's types, refused loudly |
| units `None`, or `Amount(None, …)` | `read()` itself raises inside Beancount's balance check | not a clean load, so out of reach |
| narration `42` | `read()` raises building `corpus` | not a clean read, so out of reach |

An empty flag counts as unset too, and v3 refused it the same way. So the fix covers
every flag and narration value Beancount's types allow (`None` or any `str`), not just
the `None` the reviewer named.

**Fix.**
- `src/autobook/contracts.py:342-364` (`ExistingEntry`): `flag` and `narration` are
  `str | None`, checked with `_optional_text`, like `payee`. The docstring says why.
  The wire format needs no change: `_entry_document` already writes them as they are, so
  `None` becomes JSON `null`, and `_parse_entry` passes them through.
- `src/autobook/book/reader.py:882-896` (`_existing_entry`): passes `entry.flag` and
  `entry.narration` through. Both `cast`s and the `cast` import (`:62`) are removed;
  that import line is now as it is on main.
- `src/autobook/book/identity.py:78-83` (`encode`): a `None` flag or narration is encoded
  as JSON `null`, as a `None` payee already was. The docstring at `:19-22` lists it.

**Why `ENCODING` is not bumped (`identity.py:53-55`, `:78-80`).** The bump rule is that
a hash recorded under one layout is never compared with one computed under another.
- Every entry that could be hashed before still encodes to the same bytes.
  `tests/ledger/test_identity.py:110` (`test_the_encoding_is_pinned`) is unchanged and
  green.
- The change only gives a hash to entries that previously raised, so no recorded hash
  can change.
- `null` and `""` are different JSON values, so no two entries collide.
- Bumping would invalidate every hash recorded under `autobook-entry/1` for no reason.

The code comment at `:78-80` says this, so a reviewer does not have to work it out.

**Test.** `tests/ledger/test_existing.py:426-473`,
`test_a_plugin_transaction_with_no_flag_or_narration_is_listed`, is parametrised over:
- flag `None`;
- narration `None`;
- both `None`;
- both `""`.

`with_plugin` (`:341-387`) gains `flag=` and `narration=` (`:347-348`, `:374-376`).

For each case the test checks that the load is clean (`clean()`), and then:
- **listing:** `ids` holds the entry with its flag and narration as loaded;
- **matching:** it is the one candidate, with claim key `ID_A`;
- **screening:** the debit screen holds one occurrence, `(ID_A, fingerprint, 1)`;
- **round trip:** `parse(serialise(c)) == c`, and the same through JSON.

After that, it loads again and checks that the candidate's content hash is
`identity.content_hash` of the loaded entry. It also pins the encoded flag, payee and
narration fields, so `None` is `null` and `""` is `""` (`:468-473`). The encoding check
comes after `existing` on purpose. Against v3's code the test then fails inside
`existing`, with the finding's own error, not at the test's own `encode` call. I
checked this; see Red → green.

## 2. Pinning `ExistingPosting.moves` (`contracts.py:336-339`)

v3's test (`test_only_a_non_zero_posting_moves_an_account`) had `+100` and `−100` in the
Girokonto. So `> 0` or `< 0` instead of `!= 0` both still found a moving posting, and
both mutants survived.

`tests/ledger/test_existing.py:625-653` adds `entry(autobook_id=ID_B)`. That entry has a
single negative posting in the Girokonto and a single positive one in Lebensmittel. The
test asserts:
- `one_way.moves(GIRO)`: kills `> 0`;
- `one_way.moves(FOOD)`: kills `< 0`;
- `not one_way.moves(ZWEIT)`: no posting there.

The `+100`/`−100` checks stay. The screen assertion now names IDs: `ID_B` is in the
debit screen, and the net-zero `ID_A` is in neither screen. That keeps "a net of zero is
neither a debit nor a credit".

## 3. Optional: the cost label (`reader.py:916`, `label=cost.label`)

The A3b security leg is now `1.5 ACME {64.00 EUR, "lot-1"}`
(`tests/ledger/test_existing.py:225`). The test asserts
`ExistingCost("64.00", "EUR", 2026-03-02, "lot-1")` (`:244-247`), so dropping the label
fails it.

## 4. The `CostSpec` comment (`reader.py:901-903`)

v3's comment said "a loaded entry has a Cost". The probe shows that is false for an
entry a plugin adds. The comment now says what happens and why: an entry with a
`CostSpec` makes the request fail, because the hash has no encoding for an unbooked lot.
It is neither left out nor given a guessed lot. Only the comment changed; the code did
not (Decision 1).

## 5. Docs

`docs/design/architecture/05-building-block-view.md:147-155`: the `entry` bullet of §5.1
says that `flag`, `payee` and `narration` are `null` where the entry has none, as an
entry a plugin adds may. I also re-wrapped v3's awkward line break ("beyond its limits.
An / account component"). Chapters 5 and 6, and the proposal, say only which fields
the hash covers (`:180`; `06-runtime-view.md:273`). That stays true, so they are not
touched.

## Red → green

**C4 runner.** I ran `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` set to this bundle
and `PDCA_WORKTREE` set. The #40 fix, which builds the `-m` selector from the markers
the target registers, is in the harness working tree, so the runner ran real tests.
- Green leg: ran 71, failed 0.
- Red leg (production hunks reverted): ran 71, failed 71, collection errors 0.
- Verdict: `PDCA-EVIDENCE: C4 PASS`, exit 0.
- Afterwards the worktree diff was byte-identical to `patch.diff`.

**Against v3's rejected production code.** I put v3's `src/` back, kept this test, and
ran the same runner on a throwaway bundle: 4 failed, 67 passed. The four failures are
exactly the new cases, and each fails inside `Reading.existing` with the finding's
error:
- `ContractError: flag: expected a string, got NoneType` (flag `None`, and both `None`);
- `ContractError: narration: expected a string, got NoneType`;
- `ContractError: flag: must not be empty` (both `""`).

The `moves` and label assertions pass on v3, which is correct: v3's code was right
there. Those assertions guard against mutants, below.

**Mutants.** Each was applied to the patched tree and run through the runner's green
leg, then the tree was restored. Each one fails the intended test:

| Mutant | Fails |
|---|---|
| M1: `identity` writes a `None` flag as `""` | the two `None`-flag cases (the encoding check) |
| M2: `identity` refuses a `None` narration again | the narration-`None` and both-`None` cases |
| M3: `moves` is `> 0` | `test_only_a_non_zero_posting_moves_an_account` |
| M4: `moves` is `< 0` | `test_only_a_non_zero_posting_moves_an_account` |
| M5: `label=None` | `test_security_and_sub_cent_legs_are_carried_as_exact_text` |
| M6: `ExistingEntry` refuses an empty flag | the both-`""` case |

v3's own test (`iteration-v3/test_existing.py`) under M3, M4 and M5 ran 67 and failed 0.
That is the T5 gap the human named, now closed.

**Target sessions.** I ran `./engine/nox.sh fmt lint types test-3.14 typos docs -R`
against the worktree. All six succeed:
- ruff format: 75 files already formatted;
- ruff check: all checks passed;
- mypy strict: 74 files;
- tests: 2463 passed, 15 deselected by marker;
- typos: ran, not skipped;
- docs lint and links.

`licences` was not re-run: there is no new dependency.

**Commit hooks.**
- gitleaks (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, as in
  `.pre-commit-config.yaml`) is clean on all six touched files and on `patch.diff`.
- No machine-local file is touched.

## Refuting the test

- **(a) Genuine red?** Yes.
  - With the production hunks reverted, 71 of 71 fail, with 0 collection errors. The
    module imports only `contracts`, `identity` and `reader`, and reaches every new name
    inside test bodies.
  - Against v3's production code, all four new cases fail, inside `existing`, with the
    finding's errors.
  - Mutants M1 to M6 are each caught.
- **(b) Production path?** Yes.
  - Every ledger case goes through `reader.read()` on a `tmp_path` file, loaded by
    Beancount 3.2.3, then `Reading.existing()`.
  - The new cases load a real plugin module, as `tests/ledger/test_export.py:300-311`
    does (`monkeypatch.syspath_prepend`, `monkeypatch.delitem(sys.modules, …)`).
  - The encoding check calls the production `identity.encode`/`content_hash` on the
    entry the load produced.
- **(c) Fixture includes the fault?** Yes.
  - The plugin adds exactly the failing transaction: a balanced, ID-carrying entry
    with no flag, no narration, both, or both empty.
  - `clean()` asserts the load has no errors. That is the reviewer's premise, "a clean
    load".
  - The `moves` fixture has the single negative posting the human asked for.

## Housekeeping

- `$PDCA_WORKTREE/.pdca-tmp/` is untracked and not in `patch.diff`, which lists only
  `.oss-scanner`, `docs`, `src` and `tests` paths. It holds:
  - `probe/`: the plugin-field probe;
  - `v4/`: runner logs, the mutant scripts, source backups, the v3 comparison tree and a
    scratch index.

  I did not delete it, because cleanup belongs to the harness. Anything that publishes
  with `git add -A` from this worktree must not pick it up.
- `tests/ledger/test_existing.py` is intent-to-add (`git add -N`) in the worktree, so
  that `git diff` shows it.
- The test is also copied to `tests/ledger/test_existing.py` and to a flat
  `test_existing.py` in the bundle. Both are identical to the copy in `patch.diff`
  (md5 `ecf0a733…`).

No external dependencies were needed, so there is no NEEDS-HUMAN item from Do.

## Decisions for the human

1. **A plugin's unbooked `CostSpec` still makes the request fail.** Beancount's `Posting`
   type admits `Cost` or `CostSpec`. A plugin that adds a `CostSpec` posting loads
   cleanly, and `existing` then raises `TypeError` (`identity._cost`, `reader.py:904`).
   - That is loud, never silent: the invariant's "never silently incomplete" holds. The
     entry is not visible through `existing`, though, so the request fails.
   - Not fixed here, because it needs a design decision:
     - how the hash encodes an unbooked lot, including Beancount's `MISSING`;
     - a new contract shape (`ExistingCostSpec`) that #36 and child-2 would have to
       handle.

     The round was scoped to two findings.
   - Estimated cost, if wanted:
     - `identity._cost`: one more list form, e.g. `["spec", per, total, currency, date,
       label, merge]`; about 12 lines plus the `MISSING` decision.
     - `contracts.py`: an `ExistingCostSpec` dataclass (about 20 lines), a parse branch
       on the key set (about 15) and serialising (about 10).
     - `reader.py`: one branch (about 8 lines).
     - Tests: about 40 lines.
     - Docs: about 4 lines.
     - In all, about 110 lines.

     The cheaper alternative is a test that pins the loud refusal (about 20 lines), so
     that a later change cannot quietly drop such entries.
2. **`identity` is extended without bumping `ENCODING`** (reasoning in section 1). If you
   would rather bump it on any change to `encode`, that is one line plus the pinned
   value in `test_identity.py:114`.
3. **An empty flag is accepted**, as Beancount's types allow; v3 refused it. If you want
   it refused, a load whose plugin sets one would again fail the whole request.
4. Still open from v3: the claim-key parse rule beyond the brief's listed checks; and
   refusing a non-empty `errors` rather than dropping the field.
