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

Review #263’s documentation of six accepted Beancount reader risks from #137 in Autobook’s threat model.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six distinct accepted risks, their follow-up owners where applicable, and a checkable boundary between the accepted risks and open gaps (`brief.md:3`, `docs/design/architecture/14-threat-model.md:119`). |
| C2 Reproduction (red pre-fix) | PASS | The six required phrases each returned zero matches in §14.4 of the target’s pre-fix commit, confirming the documentation gap (`docs/design/architecture/14-threat-model.md:119`). |
| C3 Change | PASS | The six risks are recorded in the designated section, with the scanner edit confined to reconciling its original unconditional cache claim (`docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`). |
| C4 Verification (red→green) | PASS | The documentation oracle went from zero to one match per required phrase, and the local docs and spelling checks passed. Frozen CI passed and the pytest verification gate reported the docs-only bundle unverifiable (`gate-logs/C4-ci.log:129`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Limit #38’s guarantee to reads that share the staging-store lock — standalone `export` goes straight to the reader, so the current wording overstates which snapshots the lock protects from Autobook writes (`docs/design/architecture/14-threat-model.md:191`, `AGENTS.md:198`, `src/autobook/cli.py:289`, `src/autobook/cli.py:268`). |
| T1 Structure | PASS | Six accepted-risk bullets follow the existing section format, and byte comparisons confirm the chapter before §14.4 and from §14.5 onward matches the base (`docs/design/architecture/14-threat-model.md:119`, `docs/design/architecture/14-threat-model.md:225`). |
| T2 Shape | PASS | The normative and scanner threat models agree on the separate cache behavior of the reader’s own load and a plugin’s load. The frozen touch gate confirms the architectural model was updated (`docs/design/architecture/14-threat-model.md:195`, `.oss-scanner/threat_model.md:561`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both paths are Markdown, so runtime, dependency, and test environment checks have no changed subject (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for both affected paths — the brief records a chapter-path check and lists earlier PRs, and the target has only its synthetic base commit, leaving merged and closed or rejected work for the scanner path unconfirmed (`brief.md:16`, `.oss-scanner/threat_model.md:561`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept the residual risks and whether the six entries, #262’s reader fixes, and #135’s contract work fully account for #137 — the issue body is absent from the frozen bundle and the automated checks establish coverage of the planned phrases (`brief.md:3`, `docs/design/architecture/14-threat-model.md:183`). |

I compared the target’s `HEAD` blobs with the patched working tree and reran the four `nox -s docs` commands directly. The six checker tests passed, with 179 relative links checked and zero broken links. The threat-model touch and test-environment trigger results also matched a direct check of the changed paths. The full CI result comes from the frozen log, which records 2,929 passing tests (`gate-logs/C4-ci.log:113`).

The snapshot comparison uses bytes, identity, resolved paths, and glob results (`src/autobook/book/reader.py:391`, `src/autobook/book/reader.py:402`, `src/autobook/book/reader.py:423`). The plugin’s nested parse follows the normal parser while the encryption hooks remain installed (`src/autobook/book/reader.py:577`, `src/autobook/book/reader.py:592`). The glob and absolute include entries match the reader’s expansion path, the root-name entry matches its string handling, and the absolute-include and scratch-file refusals match the writer’s preflight specification (`src/autobook/book/reader.py:480`, `src/autobook/book/reader.py:182`, `AGENTS.md:394`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 263, §14.4 accepted risks

One small false statement found, in entry (a). The other five entries held up. I ran the behavioural claims in (a), (b), (c) and (f) with the target's unmodified `reader.py`, Beancount 3.2.3 and Python 3.13 (the gate uses 3.14).

## Refuted

- NEEDS-HUMAN [impl] — `docs/design/architecture/14-threat-model.md:184-187`, entry (a), says both walks read "a pair that was never on disk together". That holds only if the file the walk reads first is also saved first, and the entry does not say so. Failing case: the walk reads `a`, then `b`. `b` is saved before `a`, then they are restored in reverse order (`a`, then `b`), the same in both walks. The load passes with (`a` old, `b` new), and that pair was on disk, between the two saves. With `a` saved first the load also passes and the pair never existed, so the risk is real and only its description is too broad. Suggested fix: "Suppose the file read first, then the other, is saved between a walk's read of one and its read of the other, then both are restored in reverse order". This is a one-clause wording fix, and nothing else in the entry needs to change.

## Notes, no action required

- `docs/design/architecture/14-threat-model.md:192`, `:215` and `:222` cite "build step 5b". No other file under `docs/`, nor `AGENTS.md`, `README.md` or `.oss-scanner/`, uses that label. The build-order table calls the ledger writer step 5 (`docs/design/proposals/draft/0005-beancount-ledger.md`, §16, order 8). The label comes from the brief and may match #38's own title, which I could not see. `#38` alone identifies the owner, so this is cosmetic.
- `docs/design/architecture/14-threat-model.md:193-194` says timestamp comparison "is not planned". The brief pairs "the writer's lock or file timestamps" with #38. I found no plan for it in proposal 0005, chapters 5 and 6 or `AGENTS.md`, so the sentence agrees with the repo. I could not check the text of #38.

## Attempted to refute, could not

- **(b) cache, `:195-204`.** A plugin calling `loader.load_file` during `reader.load` did unpickle a planted `.<name>.picklecache` and ran its code. The "can" and "may" wording fits Beancount's one-second write threshold.
- **(b) encryption, `:199-203`, the round 2 finding.** Random bytes named `.gpg` and a PGP-armoured `.asc` were both parsed as text. The plugin got errors and no entries, no refusal was raised, and the outer load reported no errors. This matches `src/autobook/book/reader.py:592-594`.
- **(a) detection, `:188-191`, the round 2 finding.** `_Read` compares content, identity and resolved path (`src/autobook/book/reader.py:402-412`), and the text now limits the miss to walks that read the same.
- **(c), `:205-208`.** With one self-referencing link, `**` stopped at 41 matches. With two it passed 300,000 and was still going when I stopped it. "Two or more links" is right.
- **(d), `:209-212`.** Beancount joins the `name_*` values into the pattern unescaped (`grammar.valid_account_regexp`), so a pathological value does reach the regex. The reader compiles none itself.
- **(e), `:213-217`.** `src/autobook/book/reader.py:482` uses an absolute pattern as it stands. The planned refusal and its reason match `AGENTS.md:394-397`.
- **(f), `:218-223`.** The pattern `.*` matched both reserved names; `*` and `**` did not. Nothing in `src/` creates either file.
- **`.oss-scanner/threat_model.md:560-563`.** The old sentence said no cache is read, written or removed, which contradicts entry (b). The brief allows an edit in that case, and the new text is accurate.
- **Success criterion.** There are six new entries, every pinned keyword is in §14.4, `#38` and `#134` are both there, and §14.5 and the §14.3 rows are untouched.

## What the evidence does and does not show

- There is no red→green proof to re-run. `gate-logs/C4-verify.log` reports unverifiable because the patch ships no test, as the brief expected.
- `C4-ci` passed, but its docs session checks structure and links, not whether a sentence is true. `T2-threat-model` passed because the file was touched. Neither supports the wording.
- I could not compare the entries with #137's own text, which the brief makes part of sign-off. `results/issue_137/notes.json` is not among my inputs.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none. No attacker-reachable input touched.** The patch changes prose only, in `docs/design/architecture/14-threat-model.md` and `.oss-scanner/threat_model.md`, so no code path that reads a statement, review file, ledger or model answer changes.

**No findings.**

Because the new prose states security behaviour, I also read the cache and encryption claims against the source. This was a static read; I ran no tests.

- The reader's own load calls `loader._load` (`src/autobook/book/reader.py:370`), not the caching `load_file`.
- A plugin's later load passes through to Beancount's parse (`src/autobook/book/reader.py:566-568`). `is_encrypted_file` returns False for a file outside the snapshot (`src/autobook/book/reader.py:592-594`), so the text on the `gpg` behaviour at `docs/design/architecture/14-threat-model.md:200-203` matches the code.
- The edit at `.oss-scanner/threat_model.md:561-563` narrows the no-pickle-cache guarantee to the reader's own load and names the plugin exception, including its cross-reference to §14.4. It does not claim more protection than the code gives.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Limit #38’s guarantee to reads that share the staging-store lock — standalone `export` goes straight to the reader, so the current wording overstates which snapshots the lock protects from Autobook writes (`docs/design/architecture/14-threat-model.md:191`, `AGENTS.md:198`, `src/autobook/cli.py:289`, `src/autobook/cli.py:268`).
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records a chapter-path check and lists earlier PRs, and the target has only its synthetic base commit, leaving merged and closed or rejected work for the scanner path unconfirmed (`brief.md:16`, `.oss-scanner/threat_model.md:561`).
- [ ] Validation — fitness-to-purpose — Decide whether to accept the residual risks and whether the six entries, #262’s reader fixes, and #135’s contract work fully account for #137 — the issue body is absent from the frozen bundle and the automated checks establish coverage of the planned phrases (`brief.md:3`, `docs/design/architecture/14-threat-model.md:183`).
- [ ] `docs/design/architecture/14-threat-model.md:184-187`, entry (a), says both walks read "a pair that was never on disk together". That holds only if the file the walk reads first is also saved first, and the entry does not say so. Failing case: the walk reads `a`, then `b`. `b` is saved before `a`, then they are restored in reverse order (`a`, then `b`), the same in both walks. The load passes with (`a` old, `b` new), and that pair was on disk, between the two saves. With `a` saved first the load also passes and the pair never existed, so the risk is real and only its description is too broad. Suggested fix: "Suppose the file read first, then the other, is saved between a walk's read of one and its read of the other, then both are restored in reverse order". This is a one-clause wording fix, and nothing else in the entry needs to change.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md .oss-scanner/threat_model.md)
- [ ] Item (b) can contradict the existing text. The threat-table row at `14-threat-model.md:100` says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". The brief adds an accepted risk that a plugin's own `loader.load_file` reaches the pickle cache for a second ledger. The brief should tell Do to word (b) as a narrow exception to row 100 (a plugin's own call, outside the reader's loader), or to edit row 100 too. Otherwise ch.14 contradicts itself. The Scope says only §14.4/§14.5, so touching row 100 would be a second edit the brief doesn't name.
- [ ] Item (a) is framed as "accepted until the writer's lock exists". But `14-threat-model.md:101` already describes the reader's re-walk and up-to-three retakes after a load. The brief doesn't say how (a) relates to that mechanism. It is also unclear whether (a) is an accepted risk (§14.4) or an `[OPEN]` gap owned by #38 (§14.5), since the brief tolerates both ("plus §14.5 if an item is a gap"). Please fix the placement of (a), (e) and (f) before Do starts. Otherwise the "one entry per item" check cannot say where to look.
- [ ] The success criterion leans on external references the planner cannot check from the target tree: "child-1's tests, #134, #135 or #38" and "Conflicts with: 262". I found no `dependency-state.json` and no `notes.json` in the inputs, so these ids and #137's "Done when" text are unverified here. "A reviewer can check … with none left over" is judgement, not a gate. The only deterministic check is `nox -s docs` plus a grep, and that grep proves each item is mentioned, not that the wording is correct. The criterion would be stronger with a concrete grep list (distinct keywords per item (a)–(f), the issue numbers #38/#134) and a required entry count.
- [ ] The brief cites `AGENTS.md:394-397` for the writer's refusal of absolute includes and of globs matching `.autobook-tmp-*` / `.autobook-preimage-*`. I confirmed this text at `AGENTS.md:394-396`, so (e) and (f) are grounded. `reader.py:36-37` is `src/autobook/book/reader.py:36-37`, which says plugins are the user's own configuration, so (b) is grounded too. For (c) (symlink-cycle glob memory) and (d) (root-name regex), I found no supporting `path:line` in the brief. Do would be writing "accepted" justifications without code evidence ("as Beancount's loader does too"). The brief should cite where the reader expands globs and reads the root-name options, or soften those two entries to "accepted, same as Beancount".
- [ ] The Falsifiability section admits C4-verify will report UNVERIFIABLE. That is acceptable for a docs-only change, but sign-off then rests wholly on wording review. Given the six distinct claims, it is worth stating up front that the reviewer must read each (a)–(f) entry against its source thread.
- [ ] T5 Judgment — Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`).
- [ ] `14-threat-model.md:203-206`, entry (d), accepts a risk that does not exist in any Beancount version checked. Beancount validates each `name_*` value before it builds a pattern: `options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match of `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and `pyproject.toml:32` requires `>=3.2,<4`. **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value. Through the reader this is an ordinary load error, so the contracts are refused. A value that passes holds only letters, digits and `-`, so it cannot be a pathological regex. The entry's separate statements are true, but its title and "Accepted, same as Beancount" are not. The error comes from the brief, which cites `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a risk: Beancount rejects the value", or keep the entry reworded to say so.
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths so a merged or declined decision is carried forward. The brief records a chapter and related-PR search, and the disposable copy exposes only the synthetic base commit for both paths (`brief.md:16`, `docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Limit #38’s guarantee to reads that share the staging-store lock — standalone `export` goes straight to the reader, so the current wording overstates which snapshots the lock protects from Autobook writes (`docs/design/architecture/14-threat-model.md:191`, `AGENTS.md:198`, `src/autobook/cli.py:289`, `src/autobook/cli.py:268`).; `docs/design/architecture/14-threat-model.md:184-187`, entry (a), says both walks read "a pair that was never on disk together". That holds only if the file the walk reads first is also saved first, and the entry does not say so. Failing case: the walk reads `a`, then `b`. `b` is saved before `a`, then they are restored in reverse order (`a`, then `b`), the same in both walks. The load passes with (`a` old, `b` new), and that pair was on disk, between the two saves. With `a` saved first the load also passes and the pair never existed, so the risk is real and only its description is too broad. Suggested fix: "Suppose the file read first, then the other, is saved between a walk's read of one and its read of the other, then both are restored in reverse order". This is a one-clause wording fix, and nothing else in the entry needs to change.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
