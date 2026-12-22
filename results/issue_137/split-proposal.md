<!-- pdca:split-proposal v1 -->
# Split proposal — issue 137

<!-- Each child is a COMPLETE brief, not a sketch. A filled Slug alone makes `state.state`
     classify the materialised file as PLANNED, so `pdca flow` skips Plan and sends it
     straight to Do — a child missing `Repo + branch target` then builds successfully and
     has nowhere to publish. Fill every field. -->

<!-- Delimiters are HTML comments, not headings, DELIBERATELY: each child body is a full
     draft brief and may contain arbitrary headings and fenced code blocks, so anything
     that could also appear inside a child cannot be its boundary. `pdca split --accept`
     parses these markers; keep them exactly as written. -->

## Why this slice is oversized

#137 is not one defect. It lists about 17 findings left over from the local Codex rounds on
PR #133 (the B0 reader), and its "Done when" gives each a disposition: fixed with a synthetic
test, filed against the build step it belongs to, or recorded as accepted in ch.14. Those are
three different kinds of outcome, so the slice has two seams:

1. **Reader fixes**, all in `src/autobook/book/reader.py`, each provable red→green with a
   synthetic ledger in `tests/ledger/test_reader.py`: include aliases (one file loaded twice
   through a symlink or hard link), a symlinked main file with `insert_pythonpath`, a device
   file opened before `fstat` refuses it, the `lstat`-then-resolve race in
   `owned_file_problems`, and the default `repr` of `Reading` exposing the chart of accounts
   and corpus.
2. **Accepted risks and their owners**, written down in ch.14 §14.4: findings the reader
   cannot close, or that Beancount shares and the reader does not need to close. These are a
   docs-only change, which C4-verify reports as unverifiable by design.

The remaining items belong to other issues and need no child (tracker follow-ups for the
human, listed at the end): absolute includes and writer scratch-file patterns are the
writer's preflight (`AGENTS.md:394-397`, #38, with #134); the `coa` v2 acceptance gaps go to
#135, as the issue itself says.

## Wave sketch

The two children do not build on each other: child-2 records only items child-1 does not
touch. They can both edit `docs/design/architecture/14-threat-model.md`, though: child-1 may
add its new refusals to the reader's row in §14.3 or §14.4, and child-2 writes §14.4. So they
are declared `Conflicts with` and land in different waves, never built blind on one base.
Neither depends on #140, #171 or #172 of the current batch (disjoint files).

<!-- pdca:child child-1 -->
- **Slug:** reader-load-hardening-b0-findings
- **Defect:** Five reader findings from the PR #133 review rounds, confirmed on `origin/main` 12f1bee in `src/autobook/book/reader.py`. **(1) Include aliases double-count.** `_snapshot` (`:413-447`) de-duplicates loaded files by normalised path only (`:424-425`, `filename in snapshot`). A symlink or hard link to an included file that an include pattern also matches (`*.beancount`) is read and parsed a second time, so its entries are counted twice, even though `_read_regular` already records each opened file's `(st_dev, st_ino)` (`:458-468`). Beancount's own loader does the same. **(2) Symlinked main file with `insert_pythonpath`.** The main file is loaded by its absolute path, not with symlinks resolved (`:39-41`), and only the main file may set `insert_pythonpath` (`:434-437`). Beancount puts the directory of the main path *as named* first on the plugin import path. A main file opened through a symlink in a shared, writable directory can therefore have a plugin module supplied from that directory. **(3) A device file is opened before it is refused.** `_read_regular` (`:450-469`) calls `os.open(..., O_RDONLY | O_NONBLOCK)` and only then `fstat` + `S_ISREG`. Opening a device node can itself have effects. **(4) An `lstat`-then-resolve race** in `owned_file_problems` (`:593-641`): `lstat` refuses a symlink (`:602-606`), then `owned.resolve(strict=True)` and `os.stat` (`:610`, `:619`) follow whatever the path names by then. **(5) The default `repr` of a `Reading` shows the contracts.** `Reading` is `@dataclass(frozen=True)` (`:188-210`). `_loaded` and `_entries` are `repr=False`, but `_coa` and `_corpus` are not, so any `repr()` (a log line, a traceback local, an assertion message) prints the chart of accounts and every corpus memo.
- **Success criterion:** New tests in `tests/ledger/test_reader.py` with synthetic ledgers in `tmp_path`, all red on `origin/main` and green with the fix. (1) A ledger whose include pattern matches a file and also a symlink to it, and one where it matches a file and a hard link to it, is refused (or the alias is never parsed). Either way no entry of that file is counted twice in `corpus()` or `coa()`. (2) A main file reached through a symlink in another directory that sets `insert_pythonpath` cannot make a module beside the *link* importable as a plugin. A plugin module placed only beside the link is never imported. (3) An include that names a character device (`/dev/null` through a symlink, or an absolute include of it) is refused without the device ever being opened, which the test observes by wrapping `os.open`. (4) Swapping the owned path for a symlink between the check's first look and its later ones (the test drives the swap by wrapping `os.lstat`, `os.stat` or `Path.resolve`) never yields a problem-free verdict for a file that is not the regular, included owned file. (5) `repr(reading)` of a clean load contains neither an account name of the synthetic chart nor a memo of its corpus. Every existing test in `tests/ledger/` stays green, including `test_a_symlinked_main_file_finds_includes_beside_the_link` (`tests/ledger/test_reader.py:130`) and `test_a_hard_link_to_an_included_file_is_not_the_owned_file` (`:618`).
- **Falsifiability:** RED is available on the host. Ledger tests need no container (INTEGRATION §1). C4-verify runs `tests/ledger/test_reader.py` on `.venv` (3.14, Beancount installed) with `reader.py`'s production hunks reverted, and each of (1)–(5) fails on 12f1bee's behaviour as described in *Defect*. (4) is a race: the test must make it deterministic by wrapping the stat calls, never by timing.
- **Invariant to restore:** What the reader loads is what the ledger's files hold, each file once, read only if it is a regular file, and the code it lets Beancount import comes only from the directory that really holds the main file. A contract or a verdict about the owned file is computed from the file that was opened, never from what a path names a moment later, and the reader's contracts never leave the process through a default `repr`. Source: proposal 0005 §4 (the reader loads, never writes; booking integrity), AGENTS.md's ledger hard rules (`AGENTS.md:130-140`), the reader's own refusals (`reader.py:20-31`), and the #133 Codex review findings quoted in #137. Not satisfiable by guarding one call site: (1)–(4) span the snapshot, the file read and the owned-file check.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** child-2
- **Ordering note:** Both children may edit `docs/design/architecture/14-threat-model.md`; neither needs the other's result.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** `src/autobook/book/reader.py`: remove findings (1)–(5) at their cause, keeping every refusal the reader makes today and its relative-include resolution from the directory the user named. Update the reader's module docstring and, where it lists the reader's refusals, ch.14 to match. / out of scope: absolute includes and include patterns that could match the writer's `.autobook-tmp-*` / `.autobook-preimage-*` files (the writer's preflight, `AGENTS.md:394-397`, #38; whether includes outside the ledger directory are refused is #134); load diagnostics' content (#134); the bytecode cache (#136); `coa` v2 validation (#135); the two-walk mixed state, plugins calling `loader.load_file`, glob over symlink cycles and pathological root-name regexes (accepted risks, child-2); any writer code.
- **Repro instruction:** In `tmp_path`: (1) `main.beancount` with `include "books/*.beancount"`, `books/a.beancount` holding one transaction, and `books/b.beancount` a symlink (or hard link) to `a.beancount`. `reader.read(main, …).corpus()` holds that transaction twice. (2) `real/main.beancount` with `option "insert_pythonpath" "TRUE"` and `plugin "evil"`, a symlink `shared/main.beancount` → `real/main.beancount`, and `shared/evil.py`. Loading through `shared/main.beancount` imports `shared/evil.py`. (3) `include "/dev/null"`: `os.open` is called on it before the `S_ISREG` refusal. (4) and (5) as in *Success criterion*.
- **External dependencies:** none
- **Test file:** tests/ledger/test_reader.py
- **Citations expected:** Do must cite path:line on the target branch for every change. The `(st_dev, st_ino)` identity is already recorded per read file (`reader.py:385-394`, `:458-468`) and matched by identity and realpath in `owned_file_problems` (`:614-626`): reuse that notion of "the same file" rather than inventing another. Mirror the existing symlink and hard-link tests (`tests/ledger/test_reader.py:130-145`, `:560-568`, `:600-625`).
- **Prior-art check (triage cycles):** Searched by path `src/autobook/book/reader.py` on `origin/main`: PR #133 (the B0 reader these findings come from), #240 (`existing` trade evidence) and #239 (`existing` core) have since changed the file, and none fixed (1)–(5); verified against 12f1bee's code above. Open issues on the reader: #134, #135, #136, #238 and #255. None covers these five; #134 owns includes outside the ledger directory.
- **Disposition hint:** FIX
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
- **Slug:** reader-b0-accepted-risks-ch14
- **Defect:** Several findings of the PR #133 review rounds have no owner and no written decision. The reader cannot close them, or Beancount shares them and the reader need not close them. #137's "Done when" requires each to be recorded as accepted in ch.14 or filed against its build step, and none is in `docs/design/architecture/14-threat-model.md` §14.4 ("Residual and accepted risks", `:119`) today. The items: **(a)** a mixed state that never existed: two files saved and restored in reverse order between the reader's two walks give identical snapshots. Closing that window needs the writer's lock or file timestamps (build step 5b, #38). **(b)** A plugin that calls `loader.load_file` reaches Beancount's pickle cache for that second ledger. Plugins are the user's own code in the process (`reader.py:36-37`). **(c)** Glob expansion over symlink cycles can exhaust memory, as Beancount's loader does too. **(d)** Root-name options with a pathological regex: the options come from the user's own main file. **(e)** Absolute includes: the reader accepts them, and the writer's preflight refuses them (`AGENTS.md:394-397`, #38). Whether the reader refuses includes outside the ledger directory is #134. **(f)** Include patterns that could match the writer's pre-image or scratch files: the writer reserves `.autobook-tmp-*` / `.autobook-preimage-*` and its preflight refuses a matching glob (`AGENTS.md:394-395`, #38).
- **Success criterion:** `docs/design/architecture/14-threat-model.md` §14.4 has one entry per item (a)–(f). Each names the finding in a sentence, says why it is accepted or who closes it (with the issue or build step: #38, #134), and for (a) states the window that stays open until the writer's lock exists. `nox -s gate`'s docs checks (`nox -s docs`: front-matter, structure, internal links) pass. A reviewer can check every item of #137's list against ch.14, child-1's tests, #134, #135 or #38 with none left over.
- **Falsifiability:** Docs-only patch: there is no production hunk to revert, so C4-verify reports UNVERIFIABLE to §6 by design (`engine/scripts/run-verify.sh`: test-only or docs-only patch). The deterministic checks are C4-ci's docs session and a grep that §14.4 names each of (a)–(f). Sign-off weighs the wording.
- **Invariant to restore:** Every known residual risk of the reader is either mitigated in code or written down in the threat model with its reason and its owner. None stays only in a closed review thread. Source: #137's "Done when"; INTEGRATION §6 (Autobook's design docs are its normative record); ch.14's own structure (§14.4 Residual and accepted risks, §14.5 Gaps).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** child-1
- **Ordering note:** Both children may edit `docs/design/architecture/14-threat-model.md`; neither needs the other's result.
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** `docs/design/architecture/14-threat-model.md` §14.4, plus §14.5 if an item is a gap rather than an accepted risk. / out of scope: any code; the five reader fixes (child-1); the `coa` v2 gaps (#135); the writer's preflight itself (#38); `.oss-scanner/threat_model.md` (a different document; touch it only if a sentence there contradicts the new entries); accepted design documents (immutable).
- **Repro instruction:** n/a. Read §14.4 at `docs/design/architecture/14-threat-model.md:119` on `origin/main`: none of (a)–(f) is there.
- **External dependencies:** none
- **Test file:** none: a docs-only patch. C4-verify reports it UNVERIFIABLE to §6, and C4-ci's docs checks plus the §14.4 grep are the deterministic checks.
- **Citations expected:** Do must cite path:line on the target branch for every change. Mirror the voice and shape of the existing §14.4 entries (`14-threat-model.md:121-182`, e.g. "An edit lost under an open editor"): a bold one-line name, then the reason and "Accepted" or the owning issue.
- **Prior-art check (triage cycles):** Searched `docs/design/architecture/14-threat-model.md` on `origin/main` and PRs referencing #137 (#133, #138, #99, #162, #50): none records these items. ch.14 §14.5 names an open "Path handling for the owned file" gap, which is related but different.
- **Disposition hint:** FIX
<!-- pdca:end child-2 -->

## Tracker follow-ups for the human (not children)

- **#135:** add #137's `coa` v2 items (names with spaces, `;`, control characters, or a root
  alone; two root names for one category; the currencies `X`, `TRUE`, `FALSE`, `NULL`), as
  #137 itself says ("add to #135").
- **#134 / #38:** note that absolute includes (accepted by the reader, refused by the writer's
  preflight) and the writer's reserved scratch names are tracked there; child-2 records the
  same in ch.14.
- **#137** stays open as the parent; `autobook-pdca cleanup --apply` closes it once both
  children are closed.
