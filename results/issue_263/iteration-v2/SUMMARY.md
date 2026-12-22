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

Review #263’s documentation of six accepted Beancount reader risks from #137, including the limits of the planned writer safeguards.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six decisions and their placement, identifies the follow-up owners, and distinguishes those decisions from the existing gaps (`brief.md:3`, `docs/design/architecture/14-threat-model.md:222`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the documentation defect. The base had zero of the six risk markers in §14.4 and no plugin cache caveat at the scanner’s reader summary (`docs/design/architecture/14-threat-model.md:178`, `.oss-scanner/threat_model.md:561`). |
| C3 Change | PASS | The six entries stay in §14.4, and the scanner edit fits the brief’s exception for a conflicting cache claim. Both §14.3 and §14.5 matched the base byte for byte (`docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`, `brief.md:11`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the documentation check from zero to six entries with one occurrence per marker and both follow-up issue IDs. Docs and spelling passed locally. The frozen pytest verification reports that the patch ships no test (`docs/design/architecture/14-threat-model.md:183`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify “saves in place pass it” to the described case where both walks observe equal snapshots. A same-inode save that leaves different bytes is detected, so the current wording overstates the residual integrity risk (`docs/design/architecture/14-threat-model.md:188`, `src/autobook/book/reader.py:391`, `tests/ledger/test_reader.py:190`). |
| T1 Structure | PASS | The six separately titled entries follow the chapter’s accepted-risk structure and leave the open gaps separately identifiable (`docs/design/architecture/14-threat-model.md:119`, `docs/design/architecture/14-threat-model.md:222`). |
| T2 Shape | PASS | The scanner and chapter agree on the scope of the cache guarantee. It applies to the reader’s own load, with a possible cache side effect from a plugin’s separate load (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:194`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both changes are Markdown. The frozen test-environment gate confirms that no dependency, test module or test-environment file triggered collection (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution audit is deferred by design and runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for both affected paths so a merged or declined decision is carried forward. The brief records a chapter and related-PR search, and the disposable copy exposes only the synthetic base commit for both paths (`brief.md:16`, `docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the six acceptance decisions against #137 and decide whether the remaining reader risks are acceptable with #38 and #134 pending. That decision determines whether the review findings have a sufficient durable record (`brief.md:3`, `docs/design/architecture/14-threat-model.md:183`). |

### Evidence

- The target matched the supplied patch. After the stash and restore, its diff matched the initial diff and passed `git diff --check`. The two-file diff contains 38 new chapter lines and the scanner cache qualification. The mechanical check confirmed one entry per marker, no change to the chapter before §14.4 or from §14.5 onward, and the references to #38 and #134.
- Local `nox -s docs typos` passed. Docs lint checked seven ADRs, all six checker tests passed, and the link check found zero broken links among 179 relative links. The full gate is evidenced by the frozen run, which also recorded 2,929 passing tests and 15 deselections (`gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`).
- Applying the target’s snapshot equality logic to identical paths and inode identities showed that changed bytes compare unequal and restored bytes compare equal. The existing re-walk test also covers persistent in-place edits. The entry correctly leaves editor and Fava writes outside the planned Autobook lock (`src/autobook/book/reader.py:402`, `src/autobook/book/reader.py:423`, `tests/ledger/test_reader.py:190`, `docs/design/architecture/14-threat-model.md:190`).
- The cache entry conditions cache access on a readable cache and preserves the reader’s decryption refusal. The reader delegates the plugin’s nested parse while its decryption hooks remain installed. The other entries track recursive glob expansion, root-name extraction, absolute paths and the planned writer preflight (`docs/design/architecture/14-threat-model.md:194`, `src/autobook/book/reader.py:580`, `src/autobook/book/reader.py:603`, `src/autobook/book/reader.py:484`, `src/autobook/book/reader.py:183`, `AGENTS.md:394`).
- The review bundle supplies the brief’s account of #137 and the earlier PRs. It has no underlying issue or PR records, and the target has no remote or retrievable pre-base history. The six entries were checked against the brief and target source. Independent confirmation of the issue inventory and of merged and closed or rejected work remains open.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue_263, iteration 2

Docs-only patch, so there is no red→green to re-run. `C4-verify` says UNVERIFIABLE, as the brief predicted, and `C4-ci` green says nothing about wording. I checked the six entries by running the target's `reader.py` against Beancount 3.x on synthetic ledgers in my sandbox. One statement did not hold.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/14-threat-model.md:198-201`, entry (b), describes a plugin's load of an encrypted ledger wrongly. It says the reader "leaves the caching and parsing of such a load to Beancount" but "its refusal to run `gpg` stays in force". No refusal happens in that case. The swapped `is_encrypted_file` returns False for any file outside the snapshot (`src/autobook/book/reader.py:592-594`), so `load_file` never reaches `refuse` (`:596-599`) and parses the ciphertext as ledger text.
  - **Failing case:** the main file names a plugin that calls `loader.load_file("enc.asc")`, where the file holds a PGP message. The plugin got 0 entries and two syntax/lexer errors. `reader.load` raised no `EncryptedLedgerError` and returned an empty error list. A `.gpg` file behaved the same way: parsed as text, no refusal.
  - **Why it matters:** a plugin that ignores the second load's errors works from missing data while Autobook reports a clean load. The entry leads a reader to expect a loud refusal.
  - **Suggested wording:** "`gpg` is still never run: an encrypted file loaded this way is not refused but parsed as text, so the plugin gets errors instead of its entries."
  - The code behaviour predates this diff. Only the new sentence is in scope here.

## Minor, no action required

- `docs/design/architecture/14-threat-model.md:190-191`, entry (a): "The writer's lock … will keep only Autobook's own writes out of it" holds only for commands that take the lock. Those are `propose`, `apply`, `undo` and `decide` (proposal 0005 §10.6, `docs/design/proposals/draft/0005-beancount-ledger.md:2449-2450`). `autobook export` also loads through the reader and is not in that list. The effect is small: Autobook writes only the owned file, and this mix needs two files to change.

## Attempted to refute; could not

- **(a), `14-threat-model.md:183-193`:** I saved two files in place between a walk's reads and restored them in reverse order, in both walks. The reader accepted old `a.bean` with new `b.bean` and reported no error, as the entry says. The same saves made by rename were refused after three attempts, so "saves in place pass it" is accurate. The first-round contradiction about when the window closes is gone.
- **(b), cache part, `:194-198`:** a pickle planted beside the plugin's second ledger ran its code during `reader.load`. The conditional wording ("can unpickle", "may also write or remove") matches Beancount's loader.
- **(c), `:202-205`:** one link back up the tree gave a bounded 41 matches. Two links gave over 100,000 matches in 5 seconds, unfinished. "Two or more" is right. I did not run it to memory exhaustion.
- **(d), `:206-209`:** `valid_account_regexp` joins the `name_*` values into the pattern unescaped, and the reader only copies and compares them as strings (`reader.py:182-199`). My one attempt at a slow pattern did not blow up, so the slowdown itself is not demonstrated.
- **(e), `:210-214`:** the reader joins only relative patterns and takes absolute ones as they are (`reader.py:482`). The preflight reason matches `AGENTS.md:395-397`.
- **(f), `:215-221`:** `include "o/.*"` loaded a pre-image next to the owned file and counted its transaction twice, with no error. `include "o/*"` did not match it. No code under `src/` creates either file name today.
- **Success criterion:** §14.4 gains exactly six entries, every grep keyword is present, `#38` and `#134` both appear, and §14.5 and the §14.3 rows are untouched.
- **`.oss-scanner/threat_model.md:560-564`:** the old text said no pickle cache is read, written or removed, which entry (b) contradicts. The edit is therefore inside the brief's scope exception, and the new sentence is accurate.

Not checked: the wording against #137's own item text, because `results/issue_137/notes.json` is not among my inputs. The brief rests sign-off on that comparison.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: none (no attacker-reachable input touched). The patch changes only prose in `docs/design/architecture/14-threat-model.md` and `.oss-scanner/threat_model.md`, so no code path handles any input differently.

No security finding, and nothing for a human to adjudicate from this lens.

Because the new text records accepted risks that later reviews will rely on, I also checked its claims against the source:

- Entry (a), `docs/design/architecture/14-threat-model.md:183`: matches what the re-walk compares (`src/autobook/book/reader.py:389-395`, `:402-430`). It says the window stays open for editors and Fava.
- Entry (b), `:194`, and `.oss-scanner/threat_model.md:562`: the nested load reaches Beancount's own `_parse_recursive` (`reader.py:579-581`), and the decryption refusal stays installed for the whole load (`reader.py:592-612`). The cache behaviour of `load_file` could not be run, as `beancount` is not installed here.
- Entry (f), `:215`: consistent with the reader expanding include patterns without filtering them (`reader.py:481-488`).

A note on (b), not a finding: a plugin's own `load_file` also runs without the reader's other load guards, such as the one on `insert_pythonpath` in an included file (`reader.py:466-470` applies only to the reader's snapshot). The entry's "leaves the caching and parsing of such a load to Beancount" (`14-threat-model.md:198-199`) covers this only in general terms. The threat model treats the user's plugins as trusted, so I would not spend another round on it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Qualify “saves in place pass it” to the described case where both walks observe equal snapshots. A same-inode save that leaves different bytes is detected, so the current wording overstates the residual integrity risk (`docs/design/architecture/14-threat-model.md:188`, `src/autobook/book/reader.py:391`, `tests/ledger/test_reader.py:190`).
- [ ] T5 Judgment — Confirm prior-art coverage for both affected paths so a merged or declined decision is carried forward. The brief records a chapter and related-PR search, and the disposable copy exposes only the synthetic base commit for both paths (`brief.md:16`, `docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`).
- [ ] Validation — fitness-to-purpose — Confirm the six acceptance decisions against #137 and decide whether the remaining reader risks are acceptable with #38 and #134 pending. That decision determines whether the review findings have a sufficient durable record (`brief.md:3`, `docs/design/architecture/14-threat-model.md:183`).
- [ ] `docs/design/architecture/14-threat-model.md:198-201`, entry (b), describes a plugin's load of an encrypted ledger wrongly. It says the reader "leaves the caching and parsing of such a load to Beancount" but "its refusal to run `gpg` stays in force". No refusal happens in that case. The swapped `is_encrypted_file` returns False for any file outside the snapshot (`src/autobook/book/reader.py:592-594`), so `load_file` never reaches `refuse` (`:596-599`) and parses the ciphertext as ledger text.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md .oss-scanner/threat_model.md)
- [ ] Item (b) can contradict the existing text. The threat-table row at `14-threat-model.md:100` says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". The brief adds an accepted risk that a plugin's own `loader.load_file` reaches the pickle cache for a second ledger. The brief should tell Do to word (b) as a narrow exception to row 100 (a plugin's own call, outside the reader's loader), or to edit row 100 too. Otherwise ch.14 contradicts itself. The Scope says only §14.4/§14.5, so touching row 100 would be a second edit the brief doesn't name.
- [ ] Item (a) is framed as "accepted until the writer's lock exists". But `14-threat-model.md:101` already describes the reader's re-walk and up-to-three retakes after a load. The brief doesn't say how (a) relates to that mechanism. It is also unclear whether (a) is an accepted risk (§14.4) or an `[OPEN]` gap owned by #38 (§14.5), since the brief tolerates both ("plus §14.5 if an item is a gap"). Please fix the placement of (a), (e) and (f) before Do starts. Otherwise the "one entry per item" check cannot say where to look.
- [ ] The success criterion leans on external references the planner cannot check from the target tree: "child-1's tests, #134, #135 or #38" and "Conflicts with: 262". I found no `dependency-state.json` and no `notes.json` in the inputs, so these ids and #137's "Done when" text are unverified here. "A reviewer can check … with none left over" is judgement, not a gate. The only deterministic check is `nox -s docs` plus a grep, and that grep proves each item is mentioned, not that the wording is correct. The criterion would be stronger with a concrete grep list (distinct keywords per item (a)–(f), the issue numbers #38/#134) and a required entry count.
- [ ] The brief cites `AGENTS.md:394-397` for the writer's refusal of absolute includes and of globs matching `.autobook-tmp-*` / `.autobook-preimage-*`. I confirmed this text at `AGENTS.md:394-396`, so (e) and (f) are grounded. `reader.py:36-37` is `src/autobook/book/reader.py:36-37`, which says plugins are the user's own configuration, so (b) is grounded too. For (c) (symlink-cycle glob memory) and (d) (root-name regex), I found no supporting `path:line` in the brief. Do would be writing "accepted" justifications without code evidence ("as Beancount's loader does too"). The brief should cite where the reader expands globs and reads the root-name options, or soften those two entries to "accepted, same as Beancount".
- [ ] The Falsifiability section admits C4-verify will report UNVERIFIABLE. That is acceptable for a docs-only change, but sign-off then rests wholly on wording review. Given the six distinct claims, it is worth stating up front that the reviewer must read each (a)–(f) entry against its source thread.
- [ ] T5 Judgment — Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`).
- [ ] `14-threat-model.md:203-206`, entry (d), accepts a risk that does not exist in any Beancount version checked. Beancount validates each `name_*` value before it builds a pattern: `options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match of `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and `pyproject.toml:32` requires `>=3.2,<4`. **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value. Through the reader this is an ordinary load error, so the contracts are refused. A value that passes holds only letters, digits and `-`, so it cannot be a pathological regex. The entry's separate statements are true, but its title and "Accepted, same as Beancount" are not. The error comes from the brief, which cites `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a risk: Beancount rejects the value", or keep the entry reworded to say so.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify “saves in place pass it” to the described case where both walks observe equal snapshots. A same-inode save that leaves different bytes is detected, so the current wording overstates the residual integrity risk (`docs/design/architecture/14-threat-model.md:188`, `src/autobook/book/reader.py:391`, `tests/ledger/test_reader.py:190`).; `docs/design/architecture/14-threat-model.md:198-201`, entry (b), describes a plugin's load of an encrypted ledger wrongly. It says the reader "leaves the caching and parsing of such a load to Beancount" but "its refusal to run `gpg` stays in force". No refusal happens in that case. The swapped `is_encrypted_file` returns False for any file outside the snapshot (`src/autobook/book/reader.py:592-594`), so `load_file` never reaches `refuse` (`:596-599`) and parses the ciphertext as ledger text.. Deferred, not addressed here: 6 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
