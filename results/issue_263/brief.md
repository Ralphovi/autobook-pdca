# Brief — issue 263 / reader-b0-accepted-risks-ch14

- **Slug:** reader-b0-accepted-risks-ch14
- **Defect:** Five findings of the PR #133 review rounds are real risks that the reader does not close, and no document records them. #137's "Done when" requires each finding to be fixed, filed against its build step, or recorded as accepted in ch.14. `docs/design/architecture/14-threat-model.md` §14.4 ("Residual and accepted risks", `:119`) has none of them. **(a)** A mixed state that never existed: files saved and restored in reverse order between reads can give the reader's two walks identical snapshots, because a snapshot compares bytes, identity and resolved path, not times (`src/autobook/book/reader.py:371`, `:383-408`). **(b)** A plugin that calls `loader.load_file` reaches Beancount's pickle cache for that second ledger; the reader passes such a load through on purpose (`reader.py:518-522`). `.oss-scanner/threat_model.md:561` says without qualification that "no pickle cache is read, written or removed", which (b) contradicts. **(c)** Glob expansion over symlink cycles can exhaust memory, as in Beancount's loader (`reader.py:442`). **(e)** The reader accepts absolute includes; the writer's preflight is to refuse them (`AGENTS.md:394-397`, #38), and whether the reader refuses includes outside the ledger directory is #134. **(f)** An include pattern can match the writer's reserved `.autobook-tmp-*` / `.autobook-preimage-*` files; beside the owned file; the writer's preflight is to refuse such a pattern (`AGENTS.md:394-397`, #38), but only when Autobook writes. There is no item (d) in this list: #137's "Root-name options with a pathological regex" is **not a risk** (see *Item (d)* below).
- **Success criterion:** §14.4 of `docs/design/architecture/14-threat-model.md` has exactly **five new entries**, one each for (a), (b), (c), (e) and (f) (10 entries before, 15 after), and **no entry about root-name options**. Every sentence in them is true of the reader and of Beancount 3.2.x. Each entry names the finding, says why it is accepted, and names the owner where one exists: #38 for (a), limited to Autobook's own writes, and for (e) and (f); #134 for (e). Entry (b) says that an encrypted file loaded by a plugin gives parse errors in place of entries **only when Beancount actually parses the file**; when a current cache answers the call, the plugin gets the cached entries and no parse error. The sentence at `.oss-scanner/threat_model.md:561` carries the same plugin exception as (b). §14.3 and §14.5 are unchanged. Entry (f) says that the writer's preflight refuses such a pattern only when Autobook writes, and that no planned check makes `autobook export` refuse it; it does not say that #38 closes the risk for the reader's loads. **Deterministic check** (the exact commands are in *The deterministic check* below), in two parts. Ch.14 §14.4, with its lines joined so that a wrapped phrase still counts: `reverse order`, `load_file`, `symlink cycle`, `absolute include`, `.autobook-preimage-` and `#134` each go from 0 to at least 1; `root-name`, `name_` and `valid_account_regexp` stay 0; on the unjoined text the entry count goes from 10 to 15. `.oss-scanner/threat_model.md`: `grep -cF load_file` goes from 0 to at least 1. `nox -s docs` and `nox -s typos` pass.
- **Falsifiability:** RED is available now by running the deterministic check on the base: the five keywords and `#134` count 0, the entry count is 10 and the scanner file has no `load_file`, on both `origin/main` (`12f1bee`) and the stacked base (`76c4911`). The iteration-4 patch is also RED under this criterion (16 entries, `root-name` present). That check proves presence, not truth. No gate judges wording, so the reviewer and sign-off read each entry against the cited code. C4-verify reports UNVERIFIABLE for a docs-only patch by design (`engine/scripts/run-verify.sh`); that is expected and is not a finding against the patch.
- **Invariant to restore:** Every known residual risk of the reader is either mitigated in code or written down in the threat model with its reason and its owner, and the threat model records no risk that cannot occur. Source: #137's "Done when"; §6 of the PDCA instance's `docs/INTEGRATION.md`, a file of the harness repo and not of the target, so do not cite it in the patch (Autobook's design docs are its normative record); the chapter's own structure (§14.4 Residual and accepted risks, §14.5 Gaps).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 262
- **Ordering note:** #262 is the other child of the split of #137. It has been accepted (draft PR #268, not merged) and edits the same two documents, in other lines: ch.14 row 101 and other parts of the scanner model. Neither needs the other's result. The iteration-4 patch applies cleanly to `origin/main` and to the base with #262 folded in.
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** record the five accepted risks in `docs/design/architecture/14-threat-model.md` §14.4, and make the pickle-cache sentence at `.oss-scanner/threat_model.md:561` agree with (b). / out of scope: any entry or remark on root-name options in either document; §14.3 (rows 100 and 101 included) and §14.5; any code, including a timestamp comparison in the reader; the five reader fixes (#262); the `coa` v2 gaps (#135); the writer's preflight (#38); the decision on includes outside the ledger directory (#134); the rest of `.oss-scanner/threat_model.md`; design proposals and ADRs.
- **Repro instruction:** Read §14.4 on `origin/main` (`sed -n '/^## 14.4/,/^## 14.5/p' docs/design/architecture/14-threat-model.md`): none of the five is there. Read `.oss-scanner/threat_model.md:560-561` for the unqualified cache sentence.
- **External dependencies:** none
- **Test file:** none: a docs-only patch. The deterministic check in *Success criterion* and C4-ci's docs and typos sessions stand in for it.
- **Citations expected:** Do must cite path:line on the target branch for every change. Do MAY open the previous attempt, `iteration-v4/patch.diff` in this bundle, and is expected to start from it (see *What to change* below). The voice and shape to mirror are the existing §14.4 entries (`14-threat-model.md:121-182`): a bold one-line name, then the reason and "Accepted" or the owning issue. `reader.py` line numbers here are `origin/main`'s; with #262 folded in the same code sits lower (`:391`, `:403`, `:484`, `:580`, `:592`).
- **Prior-art check (triage cycles):** Searched by path for both affected files, on 2026-12-22. Merged history: `git log origin/main -G` for `load_file|picklecache|pickle cache|symlink cycle|root.name|absolute include|preimage` finds #133 (`76353cc`) for ch.14, and `51dae11` and `7865411` for the scanner model; these wrote the existing cache statements, and none records or rejects any of the five. Closed and unmerged PRs touching either file: none. Open PRs touching either file: #264, #265, #267 and #268; only #268 (#262) concerns the reader's load. No earlier decision is duplicated or reversed.
- **Disposition hint:** FIX

## Item (d): why it is not recorded

The earlier brief asked for "accepted, same as Beancount". That was wrong, and it was the
brief's error. Beancount validates every `name_*` option before it builds a pattern from it:
`options_validate_root_account` (`beancount/parser/options.py:121-133`) requires a full match
of `[\p{Lu}][\p{L}\p{Nd}\-]*` (`beancount/core/account.py:37`, `:58`). All five root-name
options use it. Re-checked at Plan on 3.2.0, 3.2.2 and 3.2.3 (`pyproject.toml` allows
`>=3.2,<4`): `(a+)+`, `(?:A|A)+Z`, `A(`, `A.*` and `A|B` are each a load error,
"Invalid root account name", and the option keeps its default. A pathological pattern never
reaches `valid_account_regexp`.

So nothing is accepted, and §14.4 is not the place for it. This **supersedes the success
criterion in the body of issue #263**, which still asks for "one entry per item (a)–(f)": the
issue's (d) gets no entry, and the other five do. The issue thread does not record the change
yet, so it must be written down where a reader of #263 and #137 finds it. `build-notes.md` must
carry the text below, and the **PR description must include it**:

> #137's "Root-name options with a pathological regex" is not a risk: Beancount refuses a
> root name that is not a capital letter followed by letters, digits and hyphens, so no
> pattern reaches its regex. The entry that #263 asks for under (d) is therefore left out on
> purpose.

## The deterministic check

Run from the root of the target checkout. `grep` matches within one line and the chapter is
hard-wrapped, so the phrases are counted on the joined text and the entries on the raw text.

```bash
C=docs/design/architecture/14-threat-model.md
S=$(sed -n '/^## 14.4/,/^## 14.5/p' "$C")
J=$(printf '%s' "$S" | tr '\n' ' ' | tr -s ' ')
for k in 'reverse order' load_file 'symlink cycle' 'absolute include' \
         '.autobook-preimage-' '#134' root-name name_ valid_account_regexp; do
  printf '%s: %s\n' "$k" "$(printf '%s' "$J" | grep -oF -- "$k" | wc -l)"
done                                                  # first six >= 1, last three 0
printf '%s\n' "$S" | grep -c '^- \*\*'                # 15 (10 on the base)
grep -cF load_file .oss-scanner/threat_model.md       # >= 1 (0 on the base)
```

## What to change against iteration 4

Iterations 1 to 4 settled the rest of the text. The adversary replayed (a), (b), (c), (e) and
(f) against the real reader and could not refute them; the reviewer's one remaining point on
(b) is item 2.

1. Remove the entry "A root-name option with a pathological regex".
2. In (b), limit the encrypted-file sentence to the case where Beancount parses the file.
   Verified at Plan on the same three versions, with encryption detection switched off as the
   reader does it: without a cache an encrypted `.asc` file gives 0 entries and 2 errors; with
   a current cache beside it `load_file` returns the cached entries and 0 errors.
3. In (f), replace the last sentence ("Accepted until then: without the writer, Autobook creates
   neither file"), which reads as if #38 ends the risk. The entry must say:
   - today Autobook creates neither file, because the writer is not built;
   - once it is built, its preflight refuses such a pattern only when Autobook writes. No
     planned check makes `autobook export` refuse one, and pre-images are kept on disk (never
     deleted by Autobook, #38). So a pattern added after a write can make `export` load a
     pre-image and count its entries again, until a write refuses the pattern;
   - that this is accepted: the pattern is the user's own, and `export` writes no ledger file.
4. Keep (a), (c), (e), the rest of (b) and of (f), and the scanner sentence
   as they are in `iteration-v4/patch.diff`. Do not reopen these settled points:
   - (a) says the window **stays open** for editors and Fava, and that #38's lock will close it
     only to Autobook's own writes and only for loads made under that lock (not `autobook
     export`). It does not say the window closes when the lock exists. Its example states every
     condition that makes the pair one that was never on disk together.
   - (b) is a narrow exception to the pickle-cache row of §14.3, which stays true of the
     reader's own load. `gpg` is never run, but the file is not refused either.
   - (f) is about patterns that match hidden files; a plain `*` does not.

## Accounting against #137

#137 lists eleven items and the `coa` v2 group. #262 fixes five (include aliases, symlinked
main with `insert_pythonpath`, device opened before refusal, the `lstat`-then-resolve race,
`Reading`'s `repr`). This bundle records five. One, (d), is not a risk. The `coa` v2 group is
#135. Nothing is left over.

## Plan review

Plan-review response: all five findings are addressed in place. (1) The reversal of (d) is now
stated as superseding the issue's criterion, and its text is mandatory in the PR description;
the Beancount claim was re-run on 3.2.3 in this pass and holds. The human accepted
the departure from the issue's "(a)–(f)" during Plan, on 2026-12-22: (d) is left out, and that
question is settled for Do and Check. (2) The check covers the scanner file.
(3) The phrases are matched on joined lines. (4) The INTEGRATION source is marked as a file of
the PDCA instance. (5) (f) says what stays open for `export`.
