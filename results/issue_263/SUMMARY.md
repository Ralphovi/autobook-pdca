# Result — issue 263 / reader-b0-accepted-risks-ch14

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Five findings of the PR #133 review rounds are real risks that the reader does not close, and no document records them. #137's "Done when" requires each finding to be fixed, filed against its build step, or recorded as accepted in ch.14. `docs/design/architecture/14-threat-model.md` §14.4 ("Residual and accepted risks", `:119`) has none of them. **(a)** A mixed state that never existed: files saved and restored in reverse order between reads can give the reader's two walks identical snapshots, because a snapshot compares bytes, identity and resolved path, not times (`src/autobook/book/reader.py:371`, `:383-408`). **(b)** A plugin that calls `loader.load_file` reaches Beancount's pickle cache for that second ledger; the reader passes such a load through on purpose (`reader.py:518-522`). `.oss-scanner/threat_model.md:561` says without qualification that "no pickle cache is read, written or removed", which (b) contradicts. **(c)** Glob expansion over symlink cycles can exhaust memory, as in Beancount's loader (`reader.py:442`). **(e)** The reader accepts absolute includes; the writer's preflight is to refuse them (`AGENTS.md:394-397`, #38), and whether the reader refuses includes outside the ledger directory is #134. **(f)** An include pattern can match the writer's reserved `.autobook-tmp-*` / `.autobook-preimage-*` files; beside the owned file; the writer's preflight is to refuse such a pattern (`AGENTS.md:394-397`, #38), but only when Autobook writes. There is no item (d) in this list: #137's "Root-name options with a pathological regex" is **not a risk** (see *Item (d)* below).
- Success criterion: §14.4 of `docs/design/architecture/14-threat-model.md` has exactly **five new entries**, one each for (a), (b), (c), (e) and (f) (10 entries before, 15 after), and **no entry about root-name options**. Every sentence in them is true of the reader and of Beancount 3.2.x. Each entry names the finding, says why it is accepted, and names the owner where one exists: #38 for (a), limited to Autobook's own writes, and for (e) and (f); #134 for (e). Entry (b) says that an encrypted file loaded by a plugin gives parse errors in place of entries **only when Beancount actually parses the file**; when a current cache answers the call, the plugin gets the cached entries and no parse error. The sentence at `.oss-scanner/threat_model.md:561` carries the same plugin exception as (b). §14.3 and §14.5 are unchanged. Entry (f) says that the writer's preflight refuses such a pattern only when Autobook writes, and that no planned check makes `autobook export` refuse it; it does not say that #38 closes the risk for the reader's loads. **Deterministic check** (the exact commands are in *The deterministic check* below), in two parts. Ch.14 §14.4, with its lines joined so that a wrapped phrase still counts: `reverse order`, `load_file`, `symlink cycle`, `absolute include`, `.autobook-preimage-` and `#134` each go from 0 to at least 1; `root-name`, `name_` and `valid_account_regexp` stay 0; on the unjoined text the entry count goes from 10 to 15. `.oss-scanner/threat_model.md`: `grep -cF load_file` goes from 0 to at least 1. `nox -s docs` and `nox -s typos` pass.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: record the five accepted risks in `docs/design/architecture/14-threat-model.md` §14.4, and make the pickle-cache sentence at `.oss-scanner/threat_model.md:561` agree with (b). / out of scope: any entry or remark on root-name options in either document; §14.3 (rows 100 and 101 included) and §14.5; any code, including a timestamp comparison in the reader; the five reader fixes (#262); the `coa` v2 gaps (#135); the writer's preflight (#38); the decision on includes outside the ledger directory (#134); the rest of `.oss-scanner/threat_model.md`; design proposals and ADRs.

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

Review of issue #263, which records five existing ledger-reader risks in chapter 14 and qualifies the scanner threat model’s cache claim.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines five distinct disclosures and an objective completion check. Plan explicitly approved omitting the root-name entry that the issue originally requested (`brief.md:5`, `brief.md:100`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, §14.4 had 10 entries and zero occurrences of all six required terms. The scanner model had zero `load_file` lines (`docs/design/architecture/14-threat-model.md:119`, `.oss-scanner/threat_model.md:561`). |
| C3 Change | PASS | The patch stays within the approved documentation scope. The chapter adds exactly five entries, §14.3 and §14.5 compare byte-for-byte with the base, and the scanner change is confined to the cache claim (`docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`). |
| C4 Verification (red→green) | PASS | After restoring the patch, all six required terms appeared once, the three excluded terms stayed at zero, §14.4 reached 15 entries, and the scanner count reached one. Local docs and typos sessions passed (`docs/design/architecture/14-threat-model.md:119`, `gate-logs/C4-ci.log:150`). |
| C5 Causal adequacy | PASS | The disclosures match the reader’s snapshot and nested-load boundaries and keep the read-only export exposure visible after #38. The documentation introduces no capability probe or runtime guard (`src/autobook/book/reader.py:391`, `src/autobook/book/reader.py:577`, `docs/design/architecture/14-threat-model.md:224`). |
| T1 Structure | PASS | Chapter 14 is the canonical place to find the acceptance rationale and owners. The scanner model points readers there for the plugin exception (`docs/design/architecture/14-threat-model.md:119`, `.oss-scanner/threat_model.md:563`). |
| T2 Shape | PASS | The independent changed-path check and frozen gate confirm that the security-model edit updates chapter 14. The scanner cache claim and chapter agree on the scope of the plugin exception (`gate-logs/T2-threat-model.log:10`, `docs/design/architecture/14-threat-model.md:198`). |
| T3 Runtime | N/A | Both changed files are documentation. The patch changes no runtime path, dependency, test module, or testenv file (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The publish gate audits the PR description and commit message once those artifacts are drafted. Check’s audit was deferred by design (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded prior-art search is sufficient for sign-off. The brief records merged-history and closed-PR searches for both affected paths, and the supplied target’s single synthetic commit and lack of a remote prevented an independent check for a prior disposition (`brief.md:18`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept these five exposures for ledger users. The plugin cache exception and the possibility of duplicate entries in read-only exports remain relevant after the planned writer preflight (`docs/design/architecture/14-threat-model.md:198`, `docs/design/architecture/14-threat-model.md:219`). |

The independent red→green check verifies documentation coverage. Local `nox -s docs typos` passed, and the frozen full CI log records 2,929 tests passed, 15 deselected, and all eight sessions successful. The pytest red→green wrapper reported `unverifiable` because the patch ships no test, as expected for this documentation change. The test-environment gate found no changed dependency or test surface to collect. (`brief.md:6`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`.)

I assessed the wording against the target reader and writer design. For the Beancount 3.2.x cache-versus-parse behavior, the review used source inspection and the observations recorded in the brief. The restored target passes the reverse-apply check against the supplied patch. (`src/autobook/book/reader.py:482`, `src/autobook/book/reader.py:592`, `AGENTS.md:394`, `brief.md:67`.)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversary: issue 263

**Verdict: could not refute the patch.** There are no NEEDS-HUMAN findings. One non-blocking remark on entry (f) comes last.

I replayed all five entries at `$PDCA_TARGET` against the real `autobook.book.reader`, on Beancount 3.2.3 and 3.2.0 (Python 3.13). The planted-pickle case ran on 3.2.3 only, and the glob case ran without Beancount. I did not re-run `nox`; for that I rely on `gate-logs/C4-ci.log`, which shows `docs` and `typos` passing.

## What I attacked

- **Red→green evidence: holds.** I ran the brief's deterministic check on `HEAD` (base) and on the patched tree. The six required phrases go from 0 to 1 each, `root-name`, `name_` and `valid_account_regexp` stay 0, the entry count goes from 10 to 15, and `load_file` in the scanner file goes from 0 to 1. This proves that the text is present, not that it is true. C4-verify's "unverifiable" is expected for a docs-only patch.
- **(a) `docs/design/architecture/14-threat-model.md:183`: true.** I replayed the exact save, restore and save order from the example by hooking `_read_regular`. The load returned `A0` and `B1` with no errors after two walks. The states on disk were only `(A0,B0)`, `(A1,B0)` and `(A1,B1)`, so the loaded pair never existed.
- **(b) `docs/design/architecture/14-threat-model.md:198` and `.oss-scanner/threat_model.md:561`: true.** I used a plugin that calls `loader.load_file`.
  - Without a cache, an encrypted `.asc` gave 0 entries and 3 errors, and a `.gpg` gave 0 entries and 5 errors. The reader's own load reported none of them.
  - With a current cache, both gave the cached entries and 0 errors.
  - `gpg` was never started, and a planted pickle did run its code.
- **(c) `docs/design/architecture/14-threat-model.md:210`: true, including "two or more links".** One upward link gave 41 matches and stopped. Two links passed 200,000 matches in about 10 s, where I cut the run off (Python 3.13 and 3.14).
- **(e) `docs/design/architecture/14-threat-model.md:214`: true.** An absolute include outside the ledger directory loaded without errors. The planned refusal matches `AGENTS.md:394-397`.
- **(f) `docs/design/architecture/14-threat-model.md:219`: true.** With a pre-image beside the owned file, `.*` and `.autobook-preimage-*` each loaded the shared entry twice with no error, and the corpus had 3 rows for 2 real entries. A plain `*` did not match the pre-image. If the directory also holds `.git`, the `.*` example is refused because `.git` is not a regular file; that depends on the directory and does not make the entry false.

## Remark (no action required)

- `docs/design/architecture/14-threat-model.md:226-230`: entry (f) names only `autobook export` as the command that can count a pre-image's entries again, and accepts the risk because "`export` writes no ledger file". `autobook propose` loads the ledger through the same reader (`src/autobook/cli.py`, `_admit` calling `_read_ledger`). By design it will also use the corpus and the match candidates (`docs/design/architecture/06-runtime-view.md:41`), and I found no planned include-pattern check for it: proposal 0005 describes that check as part of the writer's preflight. In that later state, a loaded pre-image could give an old entry double weight or make a match ambiguous, which queues the line. No sentence in the entry is false, the brief prescribes this wording, and the preflight still stops `apply` before anything is booked, so I do not score it as a defect. If the text is touched again, "`export` or `propose`" would be more complete.

## Not checked

- The brief requires the PR description to explain why item (d) is left out. That description is not drafted yet (T4 is deferred in `check-gates.json`), so confirm it at publish.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. It changes only prose, in `docs/design/architecture/14-threat-model.md` §14.4 and `.oss-scanner/threat_model.md`, and no input's handling changes.

Because the patch records accepted risks, I also read entries (a), (b), (c), (e) and (f) against the reader code, for statements that understate what stays open. I found nothing that lets a booking reach the book. Two Low notes follow. Claims about Beancount's own behaviour are unverified here: the command that would have located an installed Beancount was denied, and I did not retry it. I ran no reproducer.

- NEEDS-HUMAN [human] — **Low** (needs a pattern the user wrote), `docs/design/architecture/14-threat-model.md:224-229`: entry (f) names only `export` as the load left exposed, and accepts it because "`export` writes no ledger file".
  - **Other loads:** `propose` and `decide` load through the same `reader.read` (`src/autobook/cli.py:440`, `:523`) and are not writes of the ledger, so the preflight as the entry describes it would not cover them either. Both use only `coa` today.
  - **Indirect effect:** an `export` corpus is what `autobook trial mine` mines rules from. A pre-image loaded a second time would count the same transactions twice, so it could inflate a candidate rule's support, and an accepted rule could later pre-mark rows.
  - **Concrete case (once the writer exists):** the main file has `include ".*"`, added after a write. A merchant booked once then appears once in the owned file and again in the kept pre-image, so the exported corpus holds two rows for it.
  - **To decide:** whether the acceptance reason still holds with this effect. The brief dictated the current wording, so this is not a builder slip.
- **Low**, `docs/design/architecture/14-threat-model.md:198-209` and `.oss-scanner/threat_model.md:561-563`: entry (b) presents a plugin's own `load_file` as an exception to the pickle-cache row only.
  - The reader passes that second load straight through (`src/autobook/book/reader.py:577-581`), so its files also get none of the snapshot checks: no refusal of a FIFO or device, and none of `insert_pythonpath` in an included file. Only the `gpg` block still applies (`reader.py:592-605`).
  - So the §14.3 load-guard row (`14-threat-model.md:101`) does not cover that ledger either. Example: a plugin loads a second ledger whose included file sets `insert_pythonpath`.
  - The pattern needs a plugin the user chose to run, so it is not a new attacker capability. One clause in (b) would stop a reader assuming the other guards apply. The brief limits this patch to five entries and fixes (b)'s wording, so this is optional.

Also checked, with no finding:
- **(a):** it matches the snapshot's equality test, which compares content, identity and resolved path (`reader.py:402-430`).
- **Scanner sentence:** it limits the plugin exception to the second ledger and keeps "its own load reads, writes and removes no pickle cache".
- **(b), encrypted files:** `gpg` stays blocked for a plugin's load, as the entry says.
- **Privacy:** the added text holds no memo, IBAN, document, correspondent name or credential.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the recorded prior-art search is sufficient for sign-off. The brief records merged-history and closed-PR searches for both affected paths, and the supplied target’s single synthetic commit and lack of a remote prevented an independent check for a prior disposition (`brief.md:18`).
- [x] Validation — fitness-to-purpose — Decide whether to accept these five exposures for ledger users. The plugin cache exception and the possibility of duplicate entries in read-only exports remain relevant after the planned writer preflight (`docs/design/architecture/14-threat-model.md:198`, `docs/design/architecture/14-threat-model.md:219`).
- [x] **Low** (needs a pattern the user wrote), `docs/design/architecture/14-threat-model.md:224-229`: entry (f) names only `export` as the load left exposed, and accepts it because "`export` writes no ledger file".
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/14-threat-model.md .oss-scanner/threat_model.md)
- [x] **The brief drops item (d), but the issue's success criterion still requires it, and nothing on the thread changes that.** `notes.json` says "§14.4 … has one entry per item (a)–(f)", and (d) is "Root-name options with a pathological regex". The brief demands five entries and "no entry about root-name options". `comments` is `[]`. The only planned record of the reversal is a line in `build-notes.md` that "the PR description can repeat". The brief should require that line in the PR description ("must", not "can") or as a comment on #263/#137, and say that it supersedes the issue's "(a)–(f)" criterion. A human should accept the change. I could not re-check the Beancount claim behind it, because `beancount` is not importable in this run.
- [x] **The deterministic check does not cover the second deliverable.** The criterion says the sentence at `.oss-scanner/threat_model.md:561` "carries the same plugin exception as (b)", but every check runs over `sed -n '/^## 14.4/,/^## 14.5/p'` of ch.14. A patch that never touches the scanner file passes the whole check, `nox -s docs` and `nox -s typos`. Add a check on that file that is 0 on the base, for example a count of `load_file` in `.oss-scanner/threat_model.md` going from 0 to at least 1 (my grep for `cache|load_file` found no `load_file` there).
- [x] **The phrase greps can fail on a correct patch.** `grep -cF` matches within one line, and the chapter is hard-wrapped (see the existing §14.4 entries). `reverse order`, `symlink cycle` and `absolute include` can each be split by a line break and count 0. Either join the section's lines before matching (`tr '\n' ' ' | tr -s ' '`, then `grep -oF … | wc -l`), or say that these phrases must not wrap. The entry count `grep -c '^- \*\*'` must stay on the unjoined text.
- [x] **The invariant cites a file that the target repo does not have.** The brief's "Source:" names "`docs/INTEGRATION.md` §6 (Autobook's design docs are its normative record)". At `$PDCA_TARGET`, `docs/` holds only `README.md`, `design/` and `tools/`, and a `find -iname '*INTEGRATION*'` returns nothing. The issue says "INTEGRATION §6" without a path. If this is a file of the PDCA instance, say so. Otherwise drop the path, so that Do or a reviewer does not look for it or copy it into the chapter.
- [x] **Minor: (f) sits uneasily with the invariant "records no risk that cannot occur".** The writer is "designed only" (`.oss-scanner/threat_model.md:575`), so Autobook creates no `.autobook-tmp-*` or `.autobook-preimage-*` file today. The defect also omits the qualifier "beside the owned file" (`AGENTS.md:394-395`). The preflight belongs to the writer, and I found nothing saying that `autobook export` will ever run it. The criterion's "names the owner … #38" should not lead the entry to say that #38 closes the risk for the reader's loads. Say in the brief what (f) accepts for `export`, as it already does for (a).
- [x] T5 Judgment — Confirm the affected-file prior-art search covered merged and closed or rejected work so §14.4 does not duplicate or reverse an earlier decision. The brief records a path-based main and PR search, but the disposable target exposes a single synthetic base commit (`docs/design/architecture/14-threat-model.md:119`).
- [x] `14-threat-model.md:203-206`, entry (d), accepts a risk that does not exist in any Beancount version checked. Beancount validates each `name_*` value before it builds a pattern: `options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match of `[\p{Lu}][\p{L}\p{Nd}\-]*`. The same check is in 3.2.0, 3.2.2 and 3.2.3, and `pyproject.toml:32` requires `>=3.2,<4`. **Concrete case:** `option "name_assets" "(a+)+"`, and likewise `A(`, `A.*`, `A|B` and `[A]`, gives `Error for option 'name_assets': Invalid root account name`. The option keeps its default `Assets`, and `valid_account_regexp` is never run on the bad value. Through the reader this is an ordinary load error, so the contracts are refused. A value that passes holds only letters, digits and `-`, so it cannot be a pathological regex. The entry's separate statements are true, but its title and "Accepted, same as Beancount" are not. The error comes from the brief, which cites `grammar.valid_account_regexp` and misses the validator, and which also pins "exactly six" entries. A human must therefore choose: drop (d) and close that #137 item as "not a risk: Beancount rejects the value", or keep the entry reworded to say so.
- [x] Item (b) can contradict the existing text. The threat-table row at `14-threat-model.md:100` says the reader "calls Beancount's uncached loader and never reads, writes or removes a cache file". The brief adds an accepted risk that a plugin's own `loader.load_file` reaches the pickle cache for a second ledger. The brief should tell Do to word (b) as a narrow exception to row 100 (a plugin's own call, outside the reader's loader), or to edit row 100 too. Otherwise ch.14 contradicts itself. The Scope says only §14.4/§14.5, so touching row 100 would be a second edit the brief doesn't name.
- [x] Item (a) is framed as "accepted until the writer's lock exists". But `14-threat-model.md:101` already describes the reader's re-walk and up-to-three retakes after a load. The brief doesn't say how (a) relates to that mechanism. It is also unclear whether (a) is an accepted risk (§14.4) or an `[OPEN]` gap owned by #38 (§14.5), since the brief tolerates both ("plus §14.5 if an item is a gap"). Please fix the placement of (a), (e) and (f) before Do starts. Otherwise the "one entry per item" check cannot say where to look.
- [x] The success criterion leans on external references the planner cannot check from the target tree: "child-1's tests, #134, #135 or #38" and "Conflicts with: 262". I found no `dependency-state.json` and no `notes.json` in the inputs, so these ids and #137's "Done when" text are unverified here. "A reviewer can check … with none left over" is judgement, not a gate. The only deterministic check is `nox -s docs` plus a grep, and that grep proves each item is mentioned, not that the wording is correct. The criterion would be stronger with a concrete grep list (distinct keywords per item (a)–(f), the issue numbers #38/#134) and a required entry count.
- [x] The brief cites `AGENTS.md:394-397` for the writer's refusal of absolute includes and of globs matching `.autobook-tmp-*` / `.autobook-preimage-*`. I confirmed this text at `AGENTS.md:394-396`, so (e) and (f) are grounded. `reader.py:36-37` is `src/autobook/book/reader.py:36-37`, which says plugins are the user's own configuration, so (b) is grounded too. For (c) (symlink-cycle glob memory) and (d) (root-name regex), I found no supporting `path:line` in the brief. Do would be writing "accepted" justifications without code evidence ("as Beancount's loader does too"). The brief should cite where the reader expands globs and reads the root-name options, or soften those two entries to "accepted, same as Beancount".
- [x] The Falsifiability section admits C4-verify will report UNVERIFIABLE. That is acceptable for a docs-only change, but sign-off then rests wholly on wording review. Given the six distinct claims, it is worth stating up front that the reviewer must read each (a)–(f) entry against its source thread.
- [x] T5 Judgment — Confirm prior-art coverage for both affected paths so a merged or declined decision is carried forward. The brief records a chapter and related-PR search, and the disposable copy exposes only the synthetic base commit for both paths (`brief.md:16`, `docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`).
- [x] T5 Judgment — Confirm prior-art coverage for both affected paths — the brief records a chapter-path check and lists earlier PRs, and the target has only its synthetic base commit, leaving merged and closed or rejected work for the scanner path unconfirmed (`brief.md:16`, `.oss-scanner/threat_model.md:561`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_263 sign-off): threat model §14.4 (f): name `propose`/`decide` as reader loads the writer preflight does not cover (`src/autobook/cli.py:440`, `:523`).
- Follow-up (issue_263 sign-off): threat model §14.4 (b): state that a plugin's own `load_file` bypasses the reader's snapshot guards (FIFO/device, `insert_pythonpath`), not only the cache (`reader.py:577-605`).
