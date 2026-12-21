# Advisory security review: issue 246 / rules-accept-writer

**Attacker-reachable inputs this diff touches:** one. The match key (`line.key`: a merchant token taken from a counterparty memo, or a creditor ID) reaches the rules file through the candidate file. It is threat-model entry 1 ("…the rule candidate file (through a corpus export)"), and per entry 5 the hand-back's structure has to come from the parser. Everything else the command reads is outside that list. The candidate file's status, target and number edits are the user's trusted intent. The rules file is the user's own config in `$XDG_CONFIG_HOME`. Staging is private. The coa contract comes from the user's ledger. Nothing in the diff touches the ledger, the model adapter, paperless or a network path.

## Findings

No findings on the threat model's scale. Here is what I checked and why each one holds:

- **Memo text cannot forge or shift a rule (`src/autobook/pipeline/rule_accept.py:226-232`, `:235-270`, `:199-213`).** The key is written through `_toml`: JSON quoting, plus `\UXXXXXXXX` for anything in Cc/Cf/Cs/Zl/Zp.
  - I ran a 20,000-case random round-trip through `tomllib`. The pool held ASCII 0x00–0x7F, DEL, NEL, U+2028/2029, U+202E, U+FEFF, U+200B, noncharacters, private-use characters and astral characters. Every string came back unchanged, and none produced a raw newline in the TOML line.
  - Escaping is also not the only guard. Each rule's text is parsed alone and has to give exactly one rule (`(rule,) = rules.loads(...)`, `:201`). The whole of `before + added` must then load (`:219-222`).
  - The test `test_a_hostile_memo_adds_one_table_and_matches_only_itself` (`tests/test_rules_accept.py:510-537`) runs the B5 memo end to end: a quote, a newline with `[[rule]]`, U+2028, U+202E and DEL. It asserts that one table is added, that `match.pattern == literal_pattern(token)`, that no rule `x` exists, and that no unshowable character reaches the file raw. So the hostile path is covered, not just the friendly one.
- **Nothing personal on stderr (`src/autobook/cli.py:562-593`; `rule_accept.py:79-106`, `:374-383`).**
  - Every refusal is either a fixed constant or a `CandidateFileError` with a line number.
  - `RulesError` and `ContractError` text is masked. `StoreError` text holds no value. `sqlite3.Error` is masked.
  - The test harness checks the stderr of every `accept` call against `SECRETS`: tokens, the creditor ID, account roots and the hand-written rule id (`tests/test_rules_accept.py:50-58`, `:338`).
- **Staging privacy.** `rule_acceptances` and `rule_rejections` hold only IDs, integer counts, the bar string, the cutoff and timestamps (`src/autobook/staging.py` `_SCHEMA_3`), with no memo or account. The store is still created through `_connect`'s `0700`/`0600` path with the privacy check. `trial mine` reads it through `open_current` (no create, `mode=rw` URI). A store it cannot read refuses the run with a fixed reason instead of silently offering rejected candidates again (`src/autobook/pipeline/trial.py:1194-1202`, `:1336-1341`).
- **Abstention (`rule_accept.py:247-252`).** `auto` is true only when:
  - the target is the mined one,
  - coverage ≥ `min_held_out`,
  - `correct ≥ Fraction(min_precision) × coverage`.

  `min_precision` is the decimal string as written (`rule_candidates.py:115-156`), so `Fraction` is exact and no float rounding takes part. An edited target always gets `auto = false`. The key order (`created-by = "mined"` second, `target` last) means a cut-short write cannot load as a rule whose `auto` fell back to `true`. The `Rule` dataclass compares every field, including `auto`, `priority`, `held_out` and `mined_cutoff` (`rules.py:218-234`). So the replay check (`rule_accept.py:206-213`) cannot record an acceptance over a hand-written rule with the same id and `auto = true`. Adding `RulePattern.__eq__` (`rule_pattern.py:177-184`) compares pattern and flags, which is correct for that.
- **Targets (`rule_accept.py:146-167`).** Every `a` line's target, and every edited one, must be in `--coa`, open today, and not the source account. The candidate ID is recomputed from tier, source, sign, key and mined target. Recomputing defends against a mismatched ID, not against an attacker, since anyone can recompute it. That is acceptable because only the trusted user edits the file.
- **Ledger and boundary.** Nothing in the diff imports `beancount`, parses ledger text, starts a program or writes any ledger file. The writer-rule exception for `rules accept` is recorded in AGENTS.md as the brief decided it.
- **Rules-file writes.** The append-only `O_APPEND` writes, the take-back rules and the symlink-following were decided with the human (A1c, A6, A7), and the remaining windows are named in ch.14 and the threat model. Since the rules file is trusted user config rather than an attacker-reachable input, these are correctness or fitness questions for the reviewer and adversary, not security findings. I did not re-raise them.

One residual observation, which is **not a finding** because I have no concrete input that triggers it. `_rules_accept` (`src/autobook/cli.py:562-593`) does not mask `TypeError`/`ValueError`/`KeyError` the way `_decide_handed` does (`cli.py:496-500`). An unexpected exception from parsing or rule building would surface as a traceback rather than a fixed reason. I could not build a candidate line that raises one after `rule_candidates.parse` accepts it, so I am not rating it.

No NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->
