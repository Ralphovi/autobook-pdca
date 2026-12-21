Bash was unavailable in this run (apply-seccomp failed before any command could start). The review was done with Read, Grep and Glob.

# Plan review: rule-candidates-mine-accept

`notes.json` and `sources/` were not in the sandbox. Only `brief.md` and `dependency-state.json` were there. So I could not check the problem statement against the tracker thread, or look for an ignored comment in it. Every finding below rests on the brief and the target source.

- NEEDS-HUMAN — **The target does not contain #195, but the brief needs it.** The brief says `Repo + branch target: Ralphovi/autobook @ main` and "Builds on #195 (COMPLETE, PR #241 open), folded on the integration base". A3 and the scope both rely on "#195's `handback.check`/`handback.read`". The target checkout has no `handback` module anywhere under `src/autobook`. `cli.py:458-461` (`_decide`) still does "A plain read" with `open(args.review_file, "rb")`. `dependency-state.json` says 195 is `COMPLETE`, but its PR is not merged. If Do branches from plain `main`, the A3 group-readable case cannot be built. The brief should name the integration base (the branch or the fold of #241) as the target, not `main`.

- NEEDS-HUMAN — **A6 contradicts the exit-code policy written in `cli.py`.** A6 maps "a second `rules accept` while the first holds the staging transaction" to a new exit 4, citing 0005 §4.3. Problems:
  - 0005:288 defines code 4 for the ledger and the writer lock: "a ledger file changed during the run, another Autobook run holds the writer lock". That lock is #38's (AGENTS.md:205-206) and is not built. It does not cover SQLite's `BEGIN IMMEDIATE`.
  - `cli.py:57-60` says such refusals exit with 2 "provisionally until the writer lock of #38 lands". The comment says the reader "does not yet tell apart the refusals section 4.3 gives code 4".
  - `decide` and `review-file` turn the same `StoreError("the staging store is in use by another run")` (`staging.py:493`) into exit 2 (`cli.py:414-425`, `:470-471`).

  So A6 makes one command answer the same contention with 4 while its siblings answer 2. That is a second, policy-level change. Either bring the siblings into line, or keep exit 2 until #38. A human has to choose.

- NEEDS-HUMAN — **Moving staging to v3 also changes `decide` and `review-file`.** `open_current` (`staging.py:423-430`) accepts only `version == SCHEMA_VERSION`, returns None for v1/empty, and raises for any other version. Its docstring says it "creates, upgrades and writes nothing". If `SCHEMA_VERSION` goes to 3, an existing v2 store makes `decide` and `--check` fail with "schema version 2; Autobook uses 3" until something upgrades it. `_check_schema` (`:449-457`) only upgrades from 0 and 1. The brief says only "An additive staging v3", with no criterion for how v2 stores behave in `open_current`, `decide`, `review-file` or `propose`. There is also no criterion that a `rules accept` refusal leaves a v2 store un-upgraded, i.e. byte-identical, as A3 and A6's "records nothing" require.

- NEEDS-HUMAN — **A2 cannot be tested as written: there is no defined candidate id.** `mining.Candidate` (`mining.py:331-352`) has no id field, only tier, source, sign, key and destination. A2's "does not offer the candidate" needs an identity that stays stable across two `trial mine` runs. A1 also needs a `rule_id` that does not clash with ids already in the rules file (the `rules.py:39` example is `mined-0007`, which looks sequential). The brief never says how the candidate id or the rule id is derived, which fields go into it (is the edited target part of it?), or what happens when the rule id is already taken. Without that, A2's red→green test depends on whatever Do invents, and A3's "duplicated id" and "unknown id" checks have no fixed meaning.

- NEEDS-HUMAN — **How `rules accept` finds its files is not specified, and `--config` has no use.** The scope says `rules accept` "mirrors `decide`: `--check`, `--config`". In `decide`, `--config` exists only to find the ledger (`cli.py:449-455`). The 2026-12-15 decision drops the ledger load ("targets are checked against `--coa FILE` only"). The brief never says where the rules file comes from: `rules.default_path()` (`rules.py:249`, `$XDG_CONFIG_HOME/autobook/rules.toml`), a config key, or a flag. The A1 and A6 fixtures depend on this answer.

- NEEDS-HUMAN — **The scope is wide for "one logical fix".** It covers two new subcommands, a new file format with a check value, a staging schema migration, a new exit-code constant, the AGENTS.md writer-rule amendment, an amendment to the 0005 §4.2 table (row `:257` currently reads `rules cluster · test RULE · accept RULE`, "add a scored rule", read-only), and ch.5 docs. The 0005 change also changes the documented interface of `rules accept`: from `accept RULE`, read-only, to `--from FILE`, writing staging and the rules file. That is a design-document decision bundled into a code child. Splitting `trial mine` (read-only, as 0005:255 says) from `rules accept` (a writer, a v3 migration, the exit-4 question) would roughly halve the review surface. Splitting is optional; the human should decide.

- NEEDS-HUMAN (minor) — **The A5 privacy rule conflicts with A3's error messages.** A5 bans "a token, memo, creditor ID or account" on standard error. A3 requires refusing "an edited target that is not an open account of `--coa`" with the line number. The criterion should say outright that the refusal names only the line and the reason, never the account, so a reviewer can check both. Otherwise the obvious message ("X is not an open account") fails A5.

Checked and holding up:
- Every `path:line` in "Citations expected" that I could check resolves on the target: `mining.py:232/331/542/552`, `trial.py:854/1005/1046/1082`, `cli.py:70/156-188/447-482`, `staging.py:69/488/418-457`, `rules.py:39-45/258`.
- The `Depends on: 195` declaration matches `dependency-state.json`.
- The falsifiability plan (argparse exits 2 once the production hunks are reverted; imports only inside test bodies) is sound.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
