# Adversarial review — issue_245 `rule-candidates-mine` (`autobook trial mine`)

I couldn't re-run anything here: the sandbox has no `beancount` or `sklearn`, so
`autobook.cli` and `autobook.pipeline.mining` don't import. I judged the red→green claim from
the frozen `gate-logs/C4-verify.log`. That log settles it, so the gap needs no human item.
Everything else below comes from reading the target source at `$PDCA_TARGET`.

## Refutation attempts that failed (the fix held)

- **The evidence (red→green):** I tried to break it and couldn't. `gate-logs/C4-verify.log`
  shows 77/77 passing with the fix and 74/77 failing without it. The 3 that pass red are
  pre-existing `tests/test_skeleton.py` tests. Both `test_each_bar_is_required` cases fail red
  (log lines 3047-3048). The tests call the production path in-process: `cli.main(argv)` at
  `tests/test_rule_candidates.py:290`. Every exit-2 refusal compares the whole of standard
  error to a fixed message (`tests/test_rule_candidates.py:309`) and then runs a positive
  control. So argparse's own exit 2 on an unknown subcommand can't pass any of them.
- **B1a's test discriminates.** Under the joint numbers from `_scored`, the pattern line in
  `tests/test_rule_candidates.py:437` would read 4/4. The test asserts 8/4/`0.5000` and lists
  the four Power rows as `#` comments. `standalone` (`src/autobook/pipeline/rule_candidates.py:186-228`)
  scores each candidate in a one-candidate `mining.RuleSet` with `apply_candidates`. That is
  `_scored`'s logic (`src/autobook/pipeline/mining.py:599-637`) restricted to one candidate.
  The same `flags` and `imported` values go to both `mine` and `Exclusions`
  (`src/autobook/pipeline/trial.py:1203-1231`).
- **Framing and injection (B4/B5):** I couldn't break framing. `_quoted` escapes every
  character in `_UNSHOWABLE` (Cc/Cf/Cs/Zl/Zp), including lone surrogates. The parser reuses
  `review_parser._decode`, which splits on `\n` only. In `_LINE` the alternatives of the
  quoted-string group are disjoint, so there is no catastrophic backtracking. The check value
  binds the id, the measured columns, the cutoff and both bars
  (`src/autobook/pipeline/rule_candidates.py:258-262`, `:377-383`).
- **B6 for existing files:** this holds. A path, a symlink, a hard link or a symlinked parent
  directory all resolve through `stat()` and are compared with `samestat`
  (`src/autobook/pipeline/trial.py:1158-1174`). No other production code loads the rules file
  or opens a non-default store, so the guarded set matches what production uses.
- **B7 privacy:** I couldn't get any private text onto standard error. `rules.load` turns
  every I/O, TOML and UTF-8 failure into `RulesError`
  (`src/autobook/pipeline/rules.py:278-310`), and `_run` replaces that text with a fixed
  message. Rules-file flag words pass the same `is_flag_word` check that `Exclusions` applies,
  so a valid rules file can't make `mine` refuse.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/trial.py:1165-1167`: the B6 guard only checks
  files that already exist. If `--out` names a guarded path that doesn't exist yet, the
  command writes there. Concrete case: no `rules.toml` yet, and
  `trial mine … --out "$XDG_CONFIG_HOME/autobook/rules.toml"` with no `--rules`. `out.stat()`
  fails, the guard returns, `_held_by_rules(None)` sees no default file, and the candidate file
  is created at the default rules path. The same happens at `staging.default_path()` when
  `$XDG_DATA_HOME/autobook/` exists but the store doesn't. The next load then fails loudly (the
  file isn't TOML, or isn't a database), so nothing is silently corrupted. The brief's "a
  missing `--out` target stays as `_check_out`/`_ReportFile` handle it today" arguably allows
  this, so it's a scope call. Two other things depend on it:
  `docs/design/architecture/05-building-block-view.md:1617` ("so under no other path or link
  either") claims more than the code does, and child-2 will rely on this guard when it starts
  writing the rules file. Options: also refuse a match of the resolved path name, or keep the
  inode-only rule and narrow the doc sentence.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/rule_candidates.py:309-315` (pinned by
  `tests/test_rule_candidates.py:625-634`): one candidate that won't fit the framing fails the
  whole run. That is the rubric's *failure granularity* class: a per-row problem halting the
  batch. The match column is never shortened, and each escaped character costs 6 bytes. A
  recurring normalised token of about 1,360 characters the normaliser keeps (U+202E and DEL
  survive it; see `tests/test_rule_candidates.py:663-664`), or about 8,100 plain characters,
  pushes its line past `MAX_LINE_BYTES` = 8192. Then `trial mine` exits 2 and writes no
  candidates at all. SEPA/OFX memo lengths (140/255) make this hard to reach from bank data.
  But the corpus is built from ledger narrations, which have no length limit. The builder
  chose to refuse the whole file on purpose. Whether to skip the one candidate and say so
  instead is a policy decision, not a slip.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/trial.py:1222-1226`: B3 suppresses a candidate
  only when its id is already in the rules file. Concrete case: a hand-written rule
  `id = "zeta"` with source `Assets:Checking`, sign `out`, pattern `^ZETA(?!\w)` and target
  `Expenses:Food` doesn't stop `trial mine` from offering the same rule as `mined-<id>`.
  child-2's `rules accept` could then add a duplicate. A normaliser change that alters a token
  likewise re-offers an accepted rule under a new id. This follows the brief's B3 exactly, so
  whether to match on content (source, sign, key) as well is a scope question for child-2.
- Note, not blocking: `_parse_line` (`src/autobook/pipeline/rule_candidates.py:377-405`) doesn't
  check that the id is 16 lower-case hex digits, or that it equals `candidate_id` recomputed from
  the line's own columns, as v1 did. An edited id is still rejected through the check value. The
  only way past is a deliberately recomputed check, which the docstring already rules out of
  scope ("not a signature"). It is equivalent for B4, so I'm not raising it as an item.

<!-- pdca:leaf-complete -->
