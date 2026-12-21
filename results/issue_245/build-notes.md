# Build notes — issue 245, `autobook trial mine`

Line numbers are those of the patched worktree on the brief's base (`stack-base`,
`pdca-integration/main-rd25cefd884af` at `11ebab9`).

## For sign-off: judgement calls

1. **A missing `--out` target is not guarded**, as B6 words it. So with no rules file yet,
   `--out ~/.config/autobook/rules.toml` writes the candidate file there. Nothing is lost,
   but the next run refuses that file as rules.
2. **The default rules file is guarded even when `--rules` names another**
   (`trial.py:1158-1175`). This goes a little past "the rules file"; it is one list entry.
3. **One very long merchant token refuses the whole run.** The file keeps the review
   file's 8192-byte line limit (the brief cites it), so a token of several thousand
   characters (fewer if much of it needs escaping) cannot be written. It fails closed:
   exit 2, `--out` untouched (tested with 10,000 characters). Skipping the candidate would break "every
   candidate is written". The other limit is 4 MiB per file, which the disagreeing-row
   comments could reach on a very large history.
4. **The ID is inside the check value** (B4's wording). v1 left it out and recomputed it
   on parse. `parse` here does not recompute it.
5. **v1's `--cutoff` is dropped**, as the brief says. The brief asks you to confirm.
6. **The status letters `a` / `x` / `?` are the contract child-2 consumes.** Nothing acts
   on `a` or `x` yet. The file's help comment describes them (`rule_candidates.py:92`).
7. **`.oss-scanner/threat_model.md` is updated too.** The brief names only ch.14, but that
   file says every change that lands code updates it, and the T2 gate looks for it.

## What changed, and why

- `src/autobook/pipeline/rule_candidates.py` (new): the contract child-2 consumes.
  `parse_bars` `:150`, `candidate_id` `:164`, `rule_id` `:178`, `standalone` `:186`
  (B1a), `render` `:283` (parses its own output), `parse` `:322`.
  - Standalone scoring uses only `mining.RuleSet`, `apply_candidates` and `Exclusions`.
    `mining.py` is not edited. It sits here, not in `trial.py`, so child-2 can reuse it.
  - Framing reuses `review_parser._decode`, and escaping reuses `review_file._UNSHOWABLE`
    and `_column`. `review_parser` already imports those private names, and a second copy
    of the framing rules could drift.
  - Columns are padded only up to 40 characters (`:81`). v1 padded to the widest value, so
    one long match lengthened every line towards the limit.
- `src/autobook/pipeline/trial.py`: `add_backtest_arguments` `:864` takes help texts for
  `--out` and `--json`; `add_mine_arguments` `:901`; `_ReportFile.write` `:1066` also
  takes bytes and sets `0600`; the B6 guard `:1158`; rules loading `:1177`; `_run_mine`
  `:1191`; refusals `:1307-1316`. `"rows"` joins `_MINING` `:985`, so an empty corpus says
  where it was refused.
- `src/autobook/pipeline/rules.py:245,324`: `Rules.flag_words`. `mine` takes words, and a
  loaded file kept only the compiled matcher.
- `src/autobook/cli.py:188,195`: the `mine` subparser.
- `tests/test_skeleton.py:34`: the new module goes in `IMPLEMENTED`. The full gate failed
  without this.
- Docs: `0005-beancount-ledger.md:255`, ch.5 (`05-building-block-view.md`, package layout,
  "Built so far", and the new text ending at *The candidate file*, `:1624`),
  `14-threat-model.md:76-78`, `.oss-scanner/threat_model.md:363`.

## Ruled out

- **Dropping the `_check_out` call for `mine`** (backtest does not make it). The brief
  asks for `--out` to behave as `_check_out` does.
- **Passing `RulesError` text on**: it quotes the rule ID (`rules.py`, `_rule` and
  `_rules`).
- **Sorting candidates by coverage** as v1 did: B1a says the order is unchanged.
- **Editing `mining.py`'s docstring**, which still cites `trial mine` as #179: the brief
  puts `mining.py` out of bounds.

## Refuting the test

**(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` against `patch.diff`: 74 of 77
failed with the production hunks reverted (all 73 in `test_rule_candidates.py`, plus one
in `test_skeleton.py`), and all passed with them. A missing subcommand fails almost
anything, so each guard was also broken on its own with the rest of the patch in place:

| Broken | Failing tests |
|---|---|
| no `--out` guard | 15 (both B6 tests) |
| joint scores instead of standalone | 1 (B1a) |
| no rules-file suppression | 1 (B3) |
| rules-file flags not passed to `mine` | 1 (flag test) |
| ID left out of the check value on parse | all 73 |
| no escaping | 2 (B5 and the writer test) |
| no parse of own output | 1 |
| no `fchmod` | 1 (B1) |
| `RulesError` text passed on | 15 (B7) |

**(b) Production path?** Yes. The command tests go through `autobook.cli.main`, reading
real corpus, coa and rules files, with the real normaliser and `mining.mine`. Parser tests
call `rule_candidates.parse` on files the command wrote. One test builds a `Candidate` and
an `IndexRow` directly and calls `render`: the normaliser turns line breaks into spaces,
so no memo can put U+2028 in a key.

**(c) Fixture includes the fault?** Yes. The B1a corpus is the adversary's two-destination
merchant. B5 uses the memos the brief lists, and asserts that U+202E, DEL and the quote
survive normalisation into the tokens. B6 makes real symlinks and hard links. B7 uses real
bad files: a malformed field, a duplicated ID, bad TOML, mode 0644, mode 0000, a
directory, a dangling link.

## Gates run here

`engine/nox.sh gate` in the worktree: fmt, lint, types, 2613 tests on 3.14, licences,
typos and docs all passed. `test_rule_candidates.py` and `test_skeleton.py` also passed on
3.11. The T2 touch check passed. The testenv collect check was not run; it runs at Check.

No external dependency was missing.
