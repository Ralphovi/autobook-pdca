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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md — decide at s
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #263, which records six residual ledger-reader risks from #137 in Autobook’s chapter 14 threat model.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six distinct risks, names the follow-up owners, and pins §14.4 as the decision record next to the existing mitigations and open gaps (`docs/design/architecture/14-threat-model.md:119`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the §14.4 text check exited 1 because all six risk markers were absent. The existing #38 reference alone covered a different concurrency risk (`docs/design/architecture/14-threat-model.md:151`). |
| C3 Change | PASS | The diff adds six accepted-risk entries in the specified section and attributes the future controls to #38 and #134. The surrounding mitigations and open gaps compare byte for byte with the base (`docs/design/architecture/14-threat-model.md:183`, `docs/design/architecture/14-threat-model.md:219`). |
| C4 Verification (red→green) | PASS | After stash pop the same text check exited 0, and `nox -s docs typos` passed. The frozen full gate passed, while the pytest red→green gate returned UNVERIFIABLE for this docs-only patch (`gate-logs/C4-ci.log:142`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the plugin cache exception so it describes possible cache access, including the condition that a readable cache exists. The entry says the call always reads one and implies the plugin load is wholly untouched, although the reader keeps its encryption hooks in place throughout the load (`docs/design/architecture/14-threat-model.md:192`, `src/autobook/book/reader.py:9`, `src/autobook/book/reader.py:601`). |
| T1 Structure | PASS | All six entries follow the established named-risk format, carry their distinct markers exactly once in their respective entries, and are placed before §14.5 (`docs/design/architecture/14-threat-model.md:183`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to qualify the scanner’s unconditional cache guarantee with the same plugin exception. Readers of the scanner model can otherwise infer that the entire load is cache-free (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:192`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a documentation change with no executable or dependency diff. The collection gate reported that there was no change requiring collection (`docs/design/architecture/14-threat-model.md:183`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit re-runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether these six risk acceptances and the follow-up ownership are sufficient for B0 sign-off under #137. The brief supplies the issue accounting and the documentation checks establish placement and coverage, while sign-off depends on the accuracy and acceptability of the risk wording (`docs/design/architecture/14-threat-model.md:183`). |

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Advisory review: adversary

Docs-only patch, so there is no red→green proof to refute. I attacked the factual claims
in the six entries by running the production reader from the target against Beancount 3.2.3
(from PyPI) and reading Beancount's source. **Entry (d) is refuted, entry (a) contradicts
itself, and (b), (c), (e) and (f) hold.**

`14-threat-model.md` below is `docs/design/architecture/14-threat-model.md` with the patch
applied.

## Findings

- NEEDS-HUMAN [human] — `14-threat-model.md:203-206`, entry (d), accepts a risk that does
  not exist in any Beancount version checked. Beancount validates each `name_*` value
  before it builds a pattern: `options_validate_root_account`
  (`beancount/parser/options.py:121-133`) requires a full match of
  `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and
  `pyproject.toml:32` requires `>=3.2,<4`.
  **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and
  `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option
  keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value.
  Through the reader this is an ordinary load error, so the contracts are refused. A value
  that passes holds only letters, digits and `-`, so it cannot be a pathological regex.
  The entry's separate statements are true, but its title and "Accepted, same as
  Beancount" are not. The error comes from the brief, which cites
  `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly
  six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a
  risk: Beancount rejects the value", or keep the entry reworded to say so.

- NEEDS-HUMAN [impl] — `14-threat-model.md:189-191`, entry (a), contradicts itself about
  when the window closes. It says "The window stays open until the writer's lock exists
  (build step 5b, #38)", then says the lock binds Autobook only and an editor or Fava needs
  file timestamps as well. Autobook has no writer today, so every save that can cause this
  mix comes from an editor, Fava or another program, and #38's lock closes none of today's
  window. A reader who stops at the first sentence will think #38 resolves it. The
  timestamp half has no owner or issue, although the brief's invariant asks for a reason
  and an owner. The neighbouring `rules accept` entry (`:151-154`) already has the honest
  form: "No lock binds an editor, and no planned mechanism closes these". Suggested fix:
  say the lock will only keep Autobook's own writes out, and that for editors and Fava the
  window stays open with nothing planned to close it.

## Attempted to refute, could not

- **(a), the scenario itself (`:183-189`).** Reproduced with the real `reader.load`. With
  in-place saves (A then B saved, B then A restored, around the reads of each walk) it
  returned `A0` + `B1`, a pair never on disk together, with no error. The same sequence
  using rename saves was refused after three attempts, consistent with the entry's limit to
  saves that keep a file's identity. The entry is also more exact than the brief: the
  save-and-restore must happen around *each* walk, not once between them.
- **(b) (`:192-198`).** A plugin calling `loader.load_file` on a second ledger, with a
  pickle planted beside it, ran the pickle's command during `reader.load`. Reading,
  removing and writing the cache match `beancount/loader.py`. Small imprecision, not worth
  a round: a plugin's load is not left wholly to Beancount, because the reader's
  decryption refusal stays in force for the whole load (`src/autobook/book/reader.py`,
  `_from_snapshot`).
- **(c) (`:199-202`).** "Two or more links" is right. With Python 3.14's `glob`, one
  self-link gave 41 matches and stopped; two were still producing matches when I stopped
  counting at 300,000.
- **(e) (`:207-211`).** The reader loaded an absolute include outside the ledger directory
  without error. The reason given for the preflight refusal matches `AGENTS.md:394-397`.
- **(f) (`:212-217`).** `include ".*"` loaded a planted `.autobook-preimage-…` file and
  returned its entry twice, with no error. Plain `*` does not match these files, so the
  `.*` example is the correct one. Nothing in `src/` creates either file name.
- **Form.** There are six new entries, all in §14.4. §14.5 and the §14.3 rows are
  untouched, and every keyword in the brief's grep list is present. I found no sentence in
  `.oss-scanner/threat_model.md` that contradicts the new entries.

## Evidence and verdict

- **C4-ci's pass says nothing about whether the entries are true.** Its docs session checks
  structure, links and the ADR index (`gate-logs/C4-ci.log`), and the grep list checks only
  that keywords are present. Entry (d) passes both and is still wrong, so a verdict resting
  on "gate green and keywords present" is not warranted for it.
- **T2's "without a threat-model update" is a false alarm here.** The only file it lists is
  the architecture threat model itself.
- **Not checked:** #137's own text (`results/issue_137/notes.json`) is not among my inputs,
  so I could not confirm the brief's account of its eleven items.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: none. The patch adds six prose entries to `docs/design/architecture/14-threat-model.md` §14.4. It changes no code, no §14.3 row and no §14.5 text.

I read each entry against row 100 and row 101 of the target and against `AGENTS.md:394-397`. The entries do not weaken any stated property.

- (a) says the re-walk of row 101 cannot see an A-B-A pair, and that the window stays open until #38's lock exists. That matches row 101.
- (b) is worded as a narrow exception to row 100. It names the planted pickle-cache file as code execution inside a user-owned plugin, which is already in the user's trust boundary. Row 100 is not edited.
- (c) and (d) say "accepted, same as Beancount" and add no claim beyond that.
- (e) and (f) name #38 and #134 as owners, and mark the preflight "not built". That matches `AGENTS.md:395-396`.

- Low, `14-threat-model.md` (new entry (a)): the entry says the re-walk "compares each file's bytes, identity and resolved path". Row 101 only says the file hashes are of what was loaded and that the tree is walked again. If the re-walk does not compare identity and resolved path as the entry claims, the entry overstates a mitigation. I did not check `reader.py` for this. This is a wording check for the sign-off reading the brief already asks for, so I don't tag it NEEDS-HUMAN.
- Low, entry (c): "the reader writes nothing, so the cost is a run that hangs or dies" is accurate. It does not note that memory exhaustion is reachable only from the user's own ledger, which is the same trust argument as in (d). This is not a defect.

No finding needs a human or builder decision. No test applies to a docs-only patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Qualify the plugin cache exception so it describes possible cache access, including the condition that a readable cache exists. The entry says the call always reads one and implies the plugin load is wholly untouched, although the reader keeps its encryption hooks in place throughout the load (`docs/design/architecture/14-threat-model.md:192`, `src/autobook/book/reader.py:9`, `src/autobook/book/reader.py:601`).
- [ ] T2 Shape — Decide whether to qualify the scanner’s unconditional cache guarantee with the same plugin exception. Readers of the scanner model can otherwise infer that the entire load is cache-free (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:192`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`).
- [ ] Validation — fitness-to-purpose — Decide whether these six risk acceptances and the follow-up ownership are sufficient for B0 sign-off under #137. The brief supplies the issue accounting and the documentation checks establish placement and coverage, while sign-off depends on the accuracy and acceptability of the risk wording (`docs/design/architecture/14-threat-model.md:183`).
- [ ] `14-threat-model.md:203-206`, entry (d), accepts a risk that does not exist in any Beancount version checked. Beancount validates each `name_*` value before it builds a pattern: `options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match of `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and `pyproject.toml:32` requires `>=3.2,<4`. **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value. Through the reader this is an ordinary load error, so the contracts are refused. A value that passes holds only letters, digits and `-`, so it cannot be a pathological regex. The entry's separate statements are true, but its title and "Accepted, same as Beancount" are not. The error comes from the brief, which cites `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a risk: Beancount rejects the value", or keep the entry reworded to say so.
- [ ] `14-threat-model.md:189-191`, entry (a), contradicts itself about when the window closes. It says "The window stays open until the writer's lock exists (build step 5b, #38)", then says the lock binds Autobook only and an editor or Fava needs file timestamps as well. Autobook has no writer today, so every save that can cause this mix comes from an editor, Fava or another program, and #38's lock closes none of today's window. A reader who stops at the first sentence will think #38 resolves it. The timestamp half has no owner or issue, although the brief's invariant asks for a reason and an owner. The neighbouring `rules accept` entry (`:151-154`) already has the honest form: "No lock binds an editor, and no planned mechanism closes these". Suggested fix: say the lock will only keep Autobook's own writes out, and that for editors and Fava the window stays open with nothing planned to close it.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md)
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: docs/design/architecture/14-threat-model.md — decide at s
- [ ] Item (b) can contradict the existing text. The threat-table row at `14-threat-model.md:100` says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". The brief adds an accepted risk that a plugin's own `loader.load_file` reaches the pickle cache for a second ledger. The brief should tell Do to word (b) as a narrow exception to row 100 (a plugin's own call, outside the reader's loader), or to edit row 100 too. Otherwise ch.14 contradicts itself. The Scope says only §14.4/§14.5, so touching row 100 would be a second edit the brief doesn't name.
- [ ] Item (a) is framed as "accepted until the writer's lock exists". But `14-threat-model.md:101` already describes the reader's re-walk and up-to-three retakes after a load. The brief doesn't say how (a) relates to that mechanism. It is also unclear whether (a) is an accepted risk (§14.4) or an `[OPEN]` gap owned by #38 (§14.5), since the brief tolerates both ("plus §14.5 if an item is a gap"). Please fix the placement of (a), (e) and (f) before Do starts. Otherwise the "one entry per item" check cannot say where to look.
- [ ] The success criterion leans on external references the planner cannot check from the target tree: "child-1's tests, #134, #135 or #38" and "Conflicts with: 262". I found no `dependency-state.json` and no `notes.json` in the inputs, so these ids and #137's "Done when" text are unverified here. "A reviewer can check … with none left over" is judgement, not a gate. The only deterministic check is `nox -s docs` plus a grep, and that grep proves each item is mentioned, not that the wording is correct. The criterion would be stronger with a concrete grep list (distinct keywords per item (a)–(f), the issue numbers #38/#134) and a required entry count.
- [ ] The brief cites `AGENTS.md:394-397` for the writer's refusal of absolute includes and of globs matching `.autobook-tmp-*` / `.autobook-preimage-*`. I confirmed this text at `AGENTS.md:394-396`, so (e) and (f) are grounded. `reader.py:36-37` is `src/autobook/book/reader.py:36-37`, which says plugins are the user's own configuration, so (b) is grounded too. For (c) (symlink-cycle glob memory) and (d) (root-name regex), I found no supporting `path:line` in the brief. Do would be writing "accepted" justifications without code evidence ("as Beancount's loader does too"). The brief should cite where the reader expands globs and reads the root-name options, or soften those two entries to "accepted, same as Beancount".
- [ ] The Falsifiability section admits C4-verify will report UNVERIFIABLE. That is acceptable for a docs-only change, but sign-off then rests wholly on wording review. Given the six distinct claims, it is worth stating up front that the reviewer must read each (a)–(f) entry against its source thread.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify the plugin cache exception so it describes possible cache access, including the condition that a readable cache exists. The entry says the call always reads one and implies the plugin load is wholly untouched, although the reader keeps its encryption hooks in place throughout the load (`docs/design/architecture/14-threat-model.md:192`, `src/autobook/book/reader.py:9`, `src/autobook/book/reader.py:601`).; T2 Shape — Decide whether to qualify the scanner’s unconditional cache guarantee with the same plugin exception. Readers of the scanner model can otherwise infer that the entire load is cache-free (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:192`, `gate-logs/T2-threat-model.log:10`).; `14-threat-model.md:189-191`, entry (a), contradicts itself about when the window closes. It says "The window stays open until the writer's lock exists (build step 5b, #38)", then says the lock binds Autobook only and an editor or Fava needs file timestamps as well. Autobook has no writer today, so every save that can cause this mix comes from an editor, Fava or another program, and #38's lock closes none of today's window. A reader who stops at the first sentence will think #38 resolves it. The timestamp half has no owner or issue, although the brief's invariant asks for a reason and an owner. The neighbouring `rules accept` entry (`:151-154`) already has the honest form: "No lock binds an editor, and no planned mechanism closes these". Suggested fix: say the lock will only keep Autobook's own writes out, and that for editors and Fava the window stays open with nothing planned to close it.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
