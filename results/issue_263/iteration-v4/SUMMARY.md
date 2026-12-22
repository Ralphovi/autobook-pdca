# Result — issue 263 / reader-b0-accepted-risks-ch14

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Several findings of the PR #133 review rounds have no owner and no written decision. The reader cannot close them, or Beancount shares them and the reader need not close them. #137's "Done when" requires each to be recorded as accepted in ch.14 or filed against its build step, and none is in `docs/design/architecture/14-threat-model.md` §14.4 ("Residual and accepted risks", `:119`) today. The items: **(a)** a mixed state that never existed: two files saved and restored in reverse order between the reader's two walks give identical snapshots. Closing that window needs the writer's lock or file timestamps (build step 5b, #38). The re-walk of row 101 (`14-threat-model.md:101`: after the load the include tree is walked again and the load retaken, up to three times) catches a file that appears or is saved during the load. It cannot see this A-B-A case, because both walks read identical bytes. **(b)** A plugin that calls `loader.load_file` reaches Beancount's pickle cache for that second ledger. Plugins are the user's own code in the process (`reader.py:36-37`), and the reader deliberately passes a plugin's own load through untouched (`reader.py:519-521`, "A plugin loading a ledger of its own, after the outer parse"). Row 100 (`14-threat-model.md:100`) says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". That stays true for the reader's own load, and (b) is a narrow exception to it. **(c)** Glob expansion over symlink cycles can exhaust memory, as Beancount's loader does too. The reader expands each include with `glob.glob(search, recursive=True)` (`reader.py:442`), in the same way Beancount does, because the reader swaps `glob.glob` in for Beancount's expansion (`:526`). **(d)** Root-name options with a pathological regex: the options come from the user's own main file. The reader reads them as plain strings (`RootNames.from_options`, `reader.py:163-170`) and compiles no regex from them. Beancount builds its account-name regex from them (`beancount.parser.grammar.valid_account_regexp`). So the entry says "accepted, same as Beancount", with no further claim. **(e)** Absolute includes: the reader accepts them, and the writer's preflight refuses them (`AGENTS.md:394-397`, #38). Whether the reader refuses includes outside the ledger directory is #134. **(f)** Include patterns that could match the writer's pre-image or scratch files: the writer reserves `.autobook-tmp-*` / `.autobook-preimage-*` and its preflight refuses a matching glob (`AGENTS.md:394-395`, #38).
- Success criterion: `docs/design/architecture/14-threat-model.md` §14.4 has exactly **six new entries**, one per item (a)–(f), and §14.5 is unchanged. **Placement (pinned):** all six go in §14.4. Each is a risk the reader accepts. Where an owner closes it later, the entry names that owner: (a), (e) and (f) #38, (e) also #134. Mirror the "rules accept" entry, which is accepted with the window #38 does or does not close (`:151-174`). None is an `[OPEN]` gap. (b) is worded as a narrow exception to row 100: a plugin's own `loader.load_file`, outside the reader's loader. Row 100 itself is not edited. (a) says how it relates to row 101's re-walk: the re-walk catches a save during the load but not an A-B-A pair between the two walks. **Grep list:** each entry carries its distinct keyword, checked by `grep -c` within §14.4 (`sed -n '/^## 14.4/,/^## 14.5/p'`): (a) `reverse order`; (b) `load_file`; (c) `symlink cycle`; (d) `root-name`; (e) `absolute include`; (f) `.autobook-preimage-`. `#38` and `#134` each appear in §14.4. Each names the finding in a sentence, says why it is accepted or who closes it (with the issue or build step: #38, #134), and for (a) states the window that stays open until the writer's lock exists. `nox -s gate`'s docs checks (`nox -s docs`: front-matter, structure, internal links) pass. **Accounting against #137** (its body, read from `results/issue_137/notes.json`): #137 lists 11 items plus the `coa` v2 group. #262 fixes five with tests (include aliases, symlinked main with `insert_pythonpath`, device opened before refusal, the `lstat`-then-resolve race, `Reading`'s `repr`). This bundle records the other six. The `coa` v2 group belongs to #135. Nothing is left over. The reviewer reads each (a)–(f) entry against that item's text in #137 and against the code cited in *Defect*. Sign-off rests on that reading, because C4-verify cannot judge wording.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: `docs/design/architecture/14-threat-model.md` §14.4 only: six new entries. / out of scope: §14.5 and the §14.3 table rows (row 100 and row 101 included); any code; the five reader fixes (#262); the `coa` v2 gaps (#135); the writer's preflight itself (#38); `.oss-scanner/threat_model.md` (a different document; touch it only if a sentence there contradicts the new entries); accepted design documents (immutable).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: FIX
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md .oss-scanner/threat_model.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #263’s documentation of six outstanding ledger-reader risks from #137, including their acceptance rationale and follow-up owners.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six traceable decisions, pins their placement and names the follow-up owners that keep the reader and writer work distinct (`brief.md:3`, `brief.md:11`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the §14.4 check found zero occurrences of each of the six specified terms, confirming the record gap (`brief.md:12`, `docs/design/architecture/14-threat-model.md:119`). |
| C3 Change | PASS | The changes stay within the authorized threat-model scope, including the scanner correction needed to avoid an unconditional cache assurance (`docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the evidence is sufficient for closing the documentation gap — the section check went from zero to one occurrence per term and docs and spelling checks passed, while the pytest oracle reported the docs-only bundle unverifiable (`docs/design/architecture/14-threat-model.md:183`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the plugin’s encrypted-file diagnostic as applying when Beancount actually parses the file — the preceding cache exception allows reuse of a cached result, so the current wording promises parse errors too broadly (`docs/design/architecture/14-threat-model.md:198`, `docs/design/architecture/14-threat-model.md:204`, `src/autobook/book/reader.py:9`). |
| T1 Structure | PASS | Six accepted entries are grouped in §14.4 with the expected #38 and #134 references, and the base comparison confirms §14.3 and §14.5 are byte-identical (`docs/design/architecture/14-threat-model.md:183`, `docs/design/architecture/14-threat-model.md:228`). |
| T2 Shape | PASS | The scanner and chapter agree on the scope of the reader’s own cache guarantee, and the threat-model touch check confirms the normative chapter is part of the change (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:198`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both changed files are prose and collection inputs are untouched, so this patch introduces no runtime path or test environment change (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the scanner path’s merged and closed or rejected prior art was checked — the brief records the chapter search and related PRs, and the supplied one-commit target cannot corroborate the scanner path’s history (`brief.md:16`, `.oss-scanner/threat_model.md:561`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the six acceptance rationales and the #38 and #134 handoffs are sufficient to close this slice of #137 — that decision establishes which exposures remain accepted after the reader review (`brief.md:3`, `docs/design/architecture/14-threat-model.md:193`, `docs/design/architecture/14-threat-model.md:216`). |

The independent `nox -s docs typos` rerun passed, including six checker tests, 179 relative links with zero broken, and the ADR index. The frozen full gate also records 2,929 tests passed, 15 deselected, and all eight sessions successful (`gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`). The red-to-green result above measures the documentation criterion.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 263 (accepted reader risks, ch.14 §14.4)

I ran the entries' factual claims against the real `src/autobook/book/reader.py` with
Beancount 3.2.3 from PyPI, in a throwaway environment. One entry does not hold: (d)
records a risk that Beancount already blocks. I could not refute the other five.

## Refuted

- NEEDS-HUMAN [human] — `docs/design/architecture/14-threat-model.md:212-215`, entry (d),
  accepts a risk that cannot occur with the Beancount versions Autobook allows. The entry
  says Beancount "builds its account-name pattern from" the `name_*` options and accepts
  "a root-name option with a pathological regex". It leaves out that Beancount checks each
  value first: `beancount/parser/options.py:121-133` (`options_validate_root_account`)
  only lets through a capital letter followed by letters, digits and hyphens
  (`beancount/core/account.py:37`, `ACC_COMP_TYPE_RE`). No regex metacharacter reaches
  `valid_account_regexp`.
  **Concrete case:** through `reader.load`, `option "name_assets" "(?:A|A)+Z"` gives the
  load error `Invalid root account name: '(?:A|A)+Z'` and returns at once. `"(("` gives
  the same error, where compiling it would have raised. Both results are the same on
  3.2.0, 3.2.2 and 3.2.3 (`pyproject.toml:32` allows `>=3.2,<4`; 3.2.1 had no wheel for my
  Python, so it is untested).
  **Why this is a human decision:** the error comes from the brief. It lists (d) as an
  accepted risk, asks for "accepted, same as Beancount, with no further claim", and fixes
  the count at six entries. Either keep the entry and correct it, for example "Beancount
  refuses a root name that is not letters, digits and hyphens, so no pattern reaches its
  regex; nothing to accept", or drop it and record #137's item as not a risk.

## Attempted, not refuted

- **(a) the mix of files, `:183-197`.** I replayed the entry's save order through the real
  `_load`. The load passed after two walks with `a` old and `b` new, and that pair was
  never on disk together. With `b` saved first the pair had been on disk, so the qualifier
  "starting with the one already read" is needed and correct. `export` loads the ledger
  with no lock (`src/autobook/cli.py:289-294`), as the entry says. I found no plan in the
  repo's docs to compare ledger file timestamps. I could not read issue #38 itself.
- **(b) a plugin's own load, `:198-207`.** A planted `.second.beancount.picklecache` ran
  its code when a plugin called `loader.load_file`, and the call then removed the file.
  A `.gpg` file and a PGP `.asc` file loaded the same way were parsed as text. The plugin
  got errors and no entries, and the reader's own load reported no error.
- **(c) the symlink cycle, `:208-211`.** One link back up the tree ends after 41 matches.
  With two links, `glob.glob` had not finished after 60 seconds. "Two or more" is right.
  I saw the hang but did not run it until memory ran out.
- **(e) the absolute include, `:216-220`.** The reader loads one without an error, and
  `AGENTS.md:394-397` gives the preflight refusal as the entry states it.
- **(f) the writer's files, `:221-226`.** With a pre-image and a scratch file beside the
  owned file, `.*` loaded all three copies of one transaction with no error. `*` loaded
  only the owned file, so limiting the entry to patterns that match hidden files is right.
- **Success criterion.** There are six new entries, every keyword in the brief's grep list
  is present in §14.4, and §14.5 and the §14.3 rows are unchanged. The edit at
  `.oss-scanner/threat_model.md:561-563` is allowed by the brief, because the old sentence
  contradicted (b).
- **Gate evidence.** `C4-verify` is UNVERIFIABLE because the patch has no code or test, as
  the brief expected. There is no red→green proof to refute. No gate checks whether the
  entries are true, so the green `C4-ci` run says nothing about the finding on (d).

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched: none.** No attacker-reachable input touched: the diff only edits prose (`docs/design/architecture/14-threat-model.md:183-226`, `.oss-scanner/threat_model.md:561-564`) and changes no code or parsing path.

**No findings.** Because the patch writes down accepted risks, I also checked the new text for claims that would understate one:

- (a) `14-threat-model.md:183-200`: the described interleaving does pass `_snapshot(path) == snapshot` (`src/autobook/book/reader.py:391`, `:423-428`). The limit on the writer's lock agrees with `AGENTS.md:196-206`.
- (b) `14-threat-model.md:201-210`: a nested load passes through to Beancount's parse (`reader.py:579-581`), and the swapped `is_encrypted_file` returns False for files outside the snapshot (`reader.py:592-594`). The entry says that a planted cache file runs code, so the risk is not softened. The scanner-model sentence carries the same exception.
- (d) `14-threat-model.md:215-218`: I found no regex compiled from the root names in `reader.py`.
- (f) `14-threat-model.md:224-229`: it matches the preflight rule at `AGENTS.md:394-396`, and states that the reader does not refuse such a pattern today.
- (c) and (e): each names the residual effect and who closes it or why it is accepted. I saw no security property that either entry misstates.

Limit: I did not locate an installed Beancount, so its internals (cache unpickling order, glob and regex behaviour inside the loader) were not re-verified from library source, and I ran no reproducer.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the evidence is sufficient for closing the documentation gap — the section check went from zero to one occurrence per term and docs and spelling checks passed, while the pytest oracle reported the docs-only bundle unverifiable (`docs/design/architecture/14-threat-model.md:183`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Qualify the plugin’s encrypted-file diagnostic as applying when Beancount actually parses the file — the preceding cache exception allows reuse of a cached result, so the current wording promises parse errors too broadly (`docs/design/architecture/14-threat-model.md:198`, `docs/design/architecture/14-threat-model.md:204`, `src/autobook/book/reader.py:9`).
- [ ] T5 Judgment — Confirm the scanner path’s merged and closed or rejected prior art was checked — the brief records the chapter search and related PRs, and the supplied one-commit target cannot corroborate the scanner path’s history (`brief.md:16`, `.oss-scanner/threat_model.md:561`).
- [ ] Validation — fitness-to-purpose — Decide whether the six acceptance rationales and the #38 and #134 handoffs are sufficient to close this slice of #137 — that decision establishes which exposures remain accepted after the reader review (`brief.md:3`, `docs/design/architecture/14-threat-model.md:193`, `docs/design/architecture/14-threat-model.md:216`).
- [ ] `docs/design/architecture/14-threat-model.md:212-215`, entry (d), accepts a risk that cannot occur with the Beancount versions Autobook allows. The entry says Beancount "builds its account-name pattern from" the `name_*` options and accepts "a root-name option with a pathological regex". It leaves out that Beancount checks each value first: `beancount/parser/options.py:121-133` (`options_validate_root_account`) only lets through a capital letter followed by letters, digits and hyphens (`beancount/core/account.py:37`, `ACC_COMP_TYPE_RE`). No regex metacharacter reaches `valid_account_regexp`. **Concrete case:** through `reader.load`, `option "name_assets" "(?:A|A)+Z"` gives the load error `Invalid root account name: '(?:A|A)+Z'` and returns at once. `"(("` gives the same error, where compiling it would have raised. Both results are the same on 3.2.0, 3.2.2 and 3.2.3 (`pyproject.toml:32` allows `>=3.2,<4`; 3.2.1 had no wheel for my Python, so it is untested). **Why this is a human decision:** the error comes from the brief. It lists (d) as an accepted risk, asks for "accepted, same as Beancount, with no further claim", and fixes the count at six entries. Either keep the entry and correct it, for example "Beancount refuses a root name that is not letters, digits and hyphens, so no pattern reaches its regex; nothing to accept", or drop it and record #137's item as not a risk.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md .oss-scanner/threat_model.md)
- [ ] Item (b) can contradict the existing text. The threat-table row at `14-threat-model.md:100` says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". The brief adds an accepted risk that a plugin's own `loader.load_file` reaches the pickle cache for a second ledger. The brief should tell Do to word (b) as a narrow exception to row 100 (a plugin's own call, outside the reader's loader), or to edit row 100 too. Otherwise ch.14 contradicts itself. The Scope says only §14.4/§14.5, so touching row 100 would be a second edit the brief doesn't name.
- [ ] Item (a) is framed as "accepted until the writer's lock exists". But `14-threat-model.md:101` already describes the reader's re-walk and up-to-three retakes after a load. The brief doesn't say how (a) relates to that mechanism. It is also unclear whether (a) is an accepted risk (§14.4) or an `[OPEN]` gap owned by #38 (§14.5), since the brief tolerates both ("plus §14.5 if an item is a gap"). Please fix the placement of (a), (e) and (f) before Do starts. Otherwise the "one entry per item" check cannot say where to look.
- [ ] The success criterion leans on external references the planner cannot check from the target tree: "child-1's tests, #134, #135 or #38" and "Conflicts with: 262". I found no `dependency-state.json` and no `notes.json` in the inputs, so these ids and #137's "Done when" text are unverified here. "A reviewer can check … with none left over" is judgement, not a gate. The only deterministic check is `nox -s docs` plus a grep, and that grep proves each item is mentioned, not that the wording is correct. The criterion would be stronger with a concrete grep list (distinct keywords per item (a)–(f), the issue numbers #38/#134) and a required entry count.
- [ ] The brief cites `AGENTS.md:394-397` for the writer's refusal of absolute includes and of globs matching `.autobook-tmp-*` / `.autobook-preimage-*`. I confirmed this text at `AGENTS.md:394-396`, so (e) and (f) are grounded. `reader.py:36-37` is `src/autobook/book/reader.py:36-37`, which says plugins are the user's own configuration, so (b) is grounded too. For (c) (symlink-cycle glob memory) and (d) (root-name regex), I found no supporting `path:line` in the brief. Do would be writing "accepted" justifications without code evidence ("as Beancount's loader does too"). The brief should cite where the reader expands globs and reads the root-name options, or soften those two entries to "accepted, same as Beancount".
- [ ] The Falsifiability section admits C4-verify will report UNVERIFIABLE. That is acceptable for a docs-only change, but sign-off then rests wholly on wording review. Given the six distinct claims, it is worth stating up front that the reviewer must read each (a)–(f) entry against its source thread.
- [ ] T5 Judgment — Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`).
- [ ] `14-threat-model.md:203-206`, entry (d), accepts a risk that does not exist in any Beancount version checked. Beancount validates each `name_*` value before it builds a pattern: `options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match of `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and `pyproject.toml:32` requires `>=3.2,<4`. **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value. Through the reader this is an ordinary load error, so the contracts are refused. A value that passes holds only letters, digits and `-`, so it cannot be a pathological regex. The entry's separate statements are true, but its title and "Accepted, same as Beancount" are not. The error comes from the brief, which cites `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a risk: Beancount rejects the value", or keep the entry reworded to say so.
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths so a merged or declined decision is carried forward. The brief records a chapter and related-PR search, and the disposable copy exposes only the synthetic base commit for both paths (`brief.md:16`, `docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`).
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records a chapter-path check and lists earlier PRs, and the target has only its synthetic base commit, leaving merged and closed or rejected work for the scanner path unconfirmed (`brief.md:16`, `.oss-scanner/threat_model.md:561`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Entry (d) ("root-name option with a pathological regex") is factually wrong, and the error comes from the brief. Beancount checks every name_* option with options_validate_root_account (beancount/parser/options.py:121-133, ACC_COMP_TYPE_RE: capital letter, then letters/digits/hyphens) before valid_account_regexp ever sees it. A value like "(?:A|A)+Z" is an ordinary load error on 3.2.0/3.2.2/3.2.3, so the risk cannot happen. The brief requires "accepted, same as Beancount" and exactly six entries, so Do cannot fix it; three rounds of auto-iterate already ran out on this. Next brief: stop recording (d) as an accepted risk. Either drop it (five §14.4 entries, and close that #137 item as "not a risk: Beancount rejects the value"), or keep it reworded to say Beancount refuses such names, so no pattern reaches its regex and nothing is accepted. Update the entry count, the grep list (`root-name`) and the #137 accounting to match. Plan picks one; no preference was stated at sign-off. Also: in entry (b), qualify "the plugin gets errors in place of its entries" so it applies only when Beancount actually parses the encrypted file (a cache hit gives no parse errors). Keep entries (a), (b), (c), (e), (f) and the .oss-scanner edit as they are otherwise; the adversary replayed them against the real reader and could not refute them.
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
