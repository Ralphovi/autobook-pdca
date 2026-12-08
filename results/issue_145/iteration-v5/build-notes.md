# Build notes: issue 145 (threat-model-onto-0005), iteration 5

The reviewer does not see this file. Source line numbers refer to `origin/main` `80f10c1`,
the worktree HEAD. "Patched `:N`" means the line in the patched
`.oss-scanner/threat_model.md` (830 lines).

## Starting point

The round-4 sign-off said: "Close these four gaps against 0005 / ch.14 and keep
everything else in place." So I applied `iteration-v4/patch.diff` to `80f10c1` (it applied
cleanly) and made only the four repairs, plus the edits each repair needs to stay
consistent across the file (listed under each repair). An in-memory interdiff against the
v4 result shows nothing else changed. The kept paperless, bill-matcher and linkage
bullets are untouched.

`patch.diff` touches two files:
- `.oss-scanner/threat_model.md`;
- `SECURITY.md:42-48`, unchanged from v4.

Diffstat: 650 insertions and 165 deletions (v4: 598/165). The base blobs are `d5a146f`
and `8e0b9f6`, matching `git ls-tree 80f10c1`, and `git apply --check -R` passes in the
worktree.

## The four sign-off repairs

### 1. The original-checksum guard

- **Reject list** (patched `:89-93`): "its original checksum is already recorded for an
  admitted statement of the **same source and `CURDEF`** with a **different OFX
  checksum** ("already admitted from the same original statement")".
- **Guard bullet** (patched `:183-195`):
  - it rejects only on a match with the same source and `CURDEF` and a different OFX
    checksum, which is the same statement converted twice;
  - a match across sources or currencies is not made: "one PDF's EUR and GBP statements
    of one account never reject each other on it";
  - an OFX file already admitted is **skipped**, not rejected, before the guard runs,
    whatever original checksum comes with it. The skip is on the OFX file's own
    checksum, and a rejected file is checked again;
  - the original checksum is still used only to reject a file, never to admit or skip
    one.
- I wrote "never reject each other **on it**", not "never reject each other". Two
  currency sections can still interact through another rule. Example: a GBP statement
  that carries EUR lines meets the observed-currency overlap rule (patched `:170-179`).
- Sources: 0005 `:426-433` (same source and `CURDEF`, different OFX checksum, one
  original holds several statements), `:451-453` (an admitted OFX checksum is skipped
  before this check), §4.1 `:223` (used only to reject), *Relation* table `:3443` (only
  the same OFX file is skipped); AGENTS.md `:158-159`.

### 2. The balance anchor

- **Balance-check bullet** (patched `:133-148`) now says:
  - the opening balance comes "**from an admitted statement that covers its own as-of
    day**: a balance dated after its own statement's period never anchors";
  - the interval is counted "on the days this statement covers, **its own lines**; only
    on the other days of the interval, the admitted statements' lines, each counted once
    as the overlap rule matched it". So a line this statement omits is never supplied by
    another export.
- "No admitted balance to anchor it" became "no admitted balance that **can** anchor
  it", matching 0005 *No predecessor* `:652-656`.
- So that the rule can be graded, the High for admitting over a failed balance check
  (patched `:760-762`) now says "anchored and counted as the admission bullet says".
- Sources: 0005 `:504-520`, `:652-659`.

### 3. Compare before replacing

- **Must-hold bullet** (patched `:413-428`) now says:
  - a kept pre-image that no longer has its recorded hash also stops the write;
  - the comparison includes the **resolved include set** (globs expanded). It is
    recorded with the load and compared again with every re-hash before the exchange, so
    a file that starts matching an `include` glob is a change even though no hashed
    file's bytes changed;
  - the compare runs **again after the journal and the scratch file are durable**,
    immediately before the exchange. A change found then exchanges nothing (exit 4);
  - **the exchange back is itself checked**. A second save or permission change in
    between stops the run with every version kept as a file, nothing marked applied, and
    the conflict reported (exit 4). It never exchanges away a saved version.
- The High (patched `:751-753`) now names what "the compare" covers: every ledger file,
  the kept pre-images and the include set, compared again once the journal and scratch
  file are durable.
- The existing conflict High (patched `:743-745`, "the user's saved version … is
  exchanged away") already covers an unchecked exchange back, so I left it as it was.
- Sources:
  - 0005 §10.3 step 1 `:1541-1564` (include set `:1557-1561`; pre-images `:1561-1564`);
  - step 5 `:1696-1710`;
  - §10.6 *The swap* `:2211-2224`, *A displaced version is never deleted*
    `:2251-2260`;
  - AGENTS.md `:176-200`; ch.14 `:73`.

### 4. Beancount plugins

- **Untrusted item 4** (patched `:337-355`) now answers each of its five inputs:
  - a save: compare-before-replace (designed only);
  - **a plugin the main file names**:
    - it is the user's own trusted configuration and runs in Autobook's process by
      design (`reader.py:37-38`; ch.14 §14.2 `:53-55`);
    - a program it starts or a connection it opens at load is not a finding against
      Autobook;
    - an entry-rewriting plugin makes the read-back fail and the batch rolls back (exit
      6): "loud, nothing wrong persists, but booking is blocked" (ch.14 `:97`; 0005
      `:1717-1718`, *Risks* `:3622-3624`);
    - I added "a rewrite the read-back misses is a finding against the read-back". The
      exemption covers what the plugin does. It does not excuse the writer from
      catching it;
  - the pickle cache, encrypted includes and `insert_pythonpath`: the reader's guards
    (built).
- **The two High items** the sign-off named:
  - **connection** (patched `:792-796`): "A connection that a plugin the user's main
    file names opens when the ledger loads is not counted".
  - **program** (patched `:799-803`): "A program that a plugin the user's main file
    names starts when the ledger loads is not counted". I also narrowed "a program a
    ledger load would run, such as `gpg`" to "a program Beancount's loader would run for
    a ledger file, such as `gpg` for an encrypted include". Otherwise the old wording
    would still read as covering a plugin's program.
- **For consistency:**
  - a *Trusted* entry (patched `:376-377`): the plugins the main file names, still
    checked by the read-back. Item 4 sits under "attacker-controlled or plain wrong", so
    without this entry the file would not say plainly that these plugins are trusted.
  - a definition under the no-AI statement (patched `:586-589`): "**What Autobook
    opens** is what Autobook's own code opens", with the plugin's connection "not a
    finding against this statement".
    - Without it, the must-hold sentence (no connection except paperless) would still
      grade, read literally, the very plugin connection the human just exempted from the
      High item.
    - The dictated sentence is untouched. The definition follows the round-3 precedent
      ("Both sentences describe no-AI mode").
- **Why "the main file names"** (the sign-off's and `reader.py`'s wording) is accurate:
  Beancount's loader keeps only the top-level file's options map. It merges just
  `operating_currency`, `dcontext` and `pythonpath` from included files, so it never
  runs a `plugin` named in an include. I checked this in the gate's installed Beancount,
  `.nox/test-3-14/lib/python3.14/site-packages/beancount/loader.py:487-490` (only the
  top-level file's map is kept) and
  `aggregate_options_map` `:532-560`.

## Not changed: human calls

- **The SECURITY.md plugin scope.** SECURITY.md keeps the dictated sentence and v4's
  no-AI-mode scope sentence, and nothing more. I did not add the plugin definition
  there. The brief limits SECURITY.md to the no-AI statement, and the statement itself is
  identical in both files. If you want SECURITY.md to carry the plugin scope too, it is
  one sentence. **Human, decide.**
- **The `undo` recovery wording** (the v4 adversary's note, not routed back). The
  exception still names only "a journal recovery `apply`", as you dictated. The general
  sentence "Recovery is not a refusal … whatever exit code the run ends with" (patched
  `:532-533`) already covers an `undo` that recovers and then refuses.
- **T5 prior-art** and the other items in `deferred-findings.json` are not build work.

## Criterion 2: the deterministic check

- The grep returns **41** lines on `git show HEAD:.oss-scanner/threat_model.md`.
- On the patched file it returns **14**, each under (a)–(e):
  - `:11` (d): proposal 0001 is superseded;
  - `:540-542` (b) with (a): the import rule with the export-half `gnucash` exception;
  - `:622-623` (c) with (a): the driver's converters and the one-off conversion, out of
    scope;
  - `:631`, `:633`, `:635`, `:637`, `:644` (e) with (b): the leftovers, "historical, do
    not extend", and the import rule already enforced;
  - `:718` (e): the `applier` session is a leftover;
  - `:797-798` (b): severity for `ofxstatement` anywhere, or `gnucash` outside the
    export half.
- These are the same 14 lines as v4, shifted. None of this iteration's text adds a hit.

## Criterion 6

After normalising whitespace and stripping `**`, the dictated sentence is present
verbatim in both `.oss-scanner/threat_model.md` (patched `:572-574`) and `SECURITY.md`.
On base it is absent from both, and `:224` says "No-AI mode makes no network
connection".

## Gate and commit-readiness

- I ran `./engine/nox.sh gate` (the harness wrapper, with `PDCA_WORKTREE` set to the
  worktree) after the last edit. All 8 sessions succeeded:
  - fmt, lint and types;
  - test-3.14: 746 passed, 1 skipped (the `gnucash` import skip, as on base), 15
    deselected;
  - licences: 0 problems;
  - typos: typos-cli 1.48.0 is installed, so the check really ran;
  - docs: `lint_docs: OK`; `docs_links: 154 relative links … 0 broken`;
    `adr_index: 0 problems`.
- The target's pre-commit hooks (`.pre-commit-config.yaml`):
  - the machine-local-file guard: neither changed path matches its pattern;
  - gitleaks: `git diff HEAD | gitleaks stdin` and a per-file scan both report "no
    leaks found".
- `git diff --check` is clean.
- **Filesystem:** I wrote nothing outside the worktree and this bundle. There is one
  slip inside the worktree:
  - My first attempt to rebuild the v4 file in memory used `patch -o -`. It failed and
    left an untracked reject file named **`-.rej`** (66,704 bytes: v4's threat-model
    hunks) in the worktree root.
  - It is not in `patch.diff`, which is `git diff HEAD` and holds only the two tracked
    files; `cmp` confirms they are identical.
  - I did not remove it, because cleanup belongs to the harness. **Publish must apply
    `patch.diff`, not stage the worktree with `git add -A`**, or this file would be
    committed.
  - I redid the interdiff and the repair checks in Python reading stdin, with no
    scratch files.

## Forced refutation

The brief ships no test for this docs-only patch, so C4-verify will exit 77
(UNVERIFIABLE) by design.

- **(a) Genuine red?** Yes. A scripted check looks for each repair's key sentence in
  three texts: base (`git show HEAD:`), v4 (the v4 patch applied in memory) and the
  patched file. All eleven checks are **absent on base and on v4, and present now**:
  - reject list with same source and `CURDEF` and a different OFX checksum;
  - EUR/GBP never reject each other on it;
  - an identical admitted OFX file is skipped, not rejected;
  - the anchor covers its own as-of day;
  - the statement's own lines on the days it covers;
  - the include set is compared;
  - the compare runs again after the journal and scratch file are durable;
  - the exchange back is checked and every version kept;
  - the plugin is answered;
  - the High excludes a plugin's connection;
  - the High excludes a plugin's program.

  Reverting the whole patch also brings back all 41 grep hits and `:224`.
- **(b) Production path?** No code is driven: this is prose checked against the design
  and the code. This iteration I re-read every anchor I cite on `80f10c1`:
  - 0005 §4.1 `:215-229`, §5 `:420-673`, §10.3 `:1490-1931`, §10.4 `:1935-2080`,
    §10.6 `:2200-2270`, *Relation* `:3443-3444`, *Risks* `:3615-3625`;
  - ch.14 in full;
  - AGENTS.md `:100-249`;
  - `reader.py:1-45` and `:400-445`;
  - Beancount's `loader.py` `:487-560` in the gate's venv.
- **(c) Does the check include the failing passages?** Yes. There is no fixture: the
  checks run over the real file, and the failing passages the sign-off named (patched
  `:89`, `:133`, `:183`, `:337`, `:413`, `:792`, `:799`) are the ones replaced.

No external dependency was missing, so there is no NEEDS-HUMAN for one.

## For the PR body (the brief's instruction)

- Start with Motivation, then Problem and Change.
- Name the follow-up: the rest of SECURITY.md (opening `:3`, `:14-17`; *Scope*
  `:73-82`) still describes the GnuCash design. Ask the human to open an issue for it.
- Add `Refs #140`: the kNN gates are stated as `classifier.py` has them.
