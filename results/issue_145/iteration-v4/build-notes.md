# Build notes: issue 145 (threat-model-onto-0005), iteration 4

The reviewer does not see this file. Source line numbers refer to `origin/main` `80f10c1`,
the worktree HEAD. "Patched `:N`" means the line in the patched
`.oss-scanner/threat_model.md` (778 lines).

## Starting point

The iteration-3 sign-off said: "Keep the rewrite; repair these". So I applied
`iteration-v3/patch.diff` to `80f10c1`; it applied cleanly. I then made the five repairs
from the sign-off carry-forward, plus three more fixes of the same kind that I found in
self-review (listed below). I re-submitted none of the rejected wording unchanged.

`patch.diff` touches two files:
- `.oss-scanner/threat_model.md`;
- `SECURITY.md:42-48` (patched). The dictated sentence is unchanged from v3; repair 4
  adds one scoping sentence.

Diffstat: 598 insertions and 165 deletions (v3: 454/163). The patch's base blobs are
`d5a146f` and `8e0b9f6`, which match `git ls-tree 80f10c1`, and `git apply --check -R`
against the worktree passes.

## The five sign-off repairs

### 1. A journal recovery before a later refusal

The sign-off fixed the wording. I used it word for word in all four places: "a journal
recovery `apply` completed before any later refusal (exit 3, 4 or 5) stands and is
reported".
- **Must-hold, *A refusal leaves every ledger file byte-identical*** (patched `:483-494`).
  After the dictated sentence, the bullet says why the exception exists: `apply`
  recovers before the version gate, the compare and the parse. It also says recovery
  is not a refusal, so the recovery bullet governs what recovery may do, whatever exit
  code the run ends with. That sentence covers a case the sign-off did not list: a
  recovery that exchanges a save back and then exits 4 itself (0005 `:2044-2049`).
  Without it, that case would read as "a refusal changes a ledger file".
- **Must-hold, *A refusal does not block the user's bookkeeping*** (patched `:547-553`).
  The old text said "before refusing its review file … exit 5". It now uses the
  dictated wording.
- **High, refusal** (patched `:730-733`) and **Medium, refusal** (patched `:762-767`).
  Both carry the clause.
- Sources: 0005 `:1490-1496` (lock, then recovery, then the version gate); `:1998-2001`
  (only the review file's first check comes before recovery); `:2549-2557` ("a recovery
  that ran stands"); exit-5 row `:279`; §17 `:2809-2812`; ch.14 `:110`.

### 2. Reasons to reject a statement, and the FITID Medium

- **New list *What rejects a statement*** (patched `:86-114`), with every reason in
  0005 §5:
  - parse failure, or outside the v1 profile (OFX 2.x): `:425`, `:337`;
  - more than one statement in the file: `:691-693`;
  - the original-checksum guard, and "one file, two producers" or "one file, two
    originals": `:426-462`, `:708-717`;
  - a **correction or reversal record** (`CORRECTFITID`, `CORRECTACTION`,
    `REVERSALFITID`), rejected with the source held: `:463`, `:778-793`;
  - balances in more than one currency, a missing date, amount or currency, and
    amounts not in whole cents: `:464-468`;
  - identity or currency problems: `:469-480`;
  - period problems: "period missing" and "intraday cutoff not supported" at
    `:492-495`; the cutoff and line dates at `:481-485`;
  - on a bank-supplied source: **bank ID missing**, **duplicate bank ID in the
    statement**, and **conflicting line for a known bank ID**: `:685-689`, `:739-750`;
  - the chain, overlap and periodless reasons, with "memo format changed" (§4.6 rule 7,
    `:393-400`).

  The sign-off cited "period missing / intraday cutoff" as `:497-501`; on `80f10c1` they
  are at `:492-495`.
- The bullet now opens with "never repaired to make it admissible" (AGENTS.md
  `:472-474`).
- I removed the **GnuCash-era Medium**, "a FITID collision drops a real transaction
  without a warning". In its place is a **High** (patched `:724-729`): a missing,
  duplicate or conflicting bank ID, or a correction or reversal record, that is
  staged, dropped or fixed up instead of the whole statement being rejected (and, for
  a correction record, the source held). The High above it (patched `:712-723`) makes
  admitting over any listed reason High.
- **Untrusted item 3 (FITID)** (patched `:315-321`) no longer says "a collision drops a
  real transaction". It now states 0005 *Dedup*: the ID is an identity only where it is
  bank-supplied, and a synthesised ID is keyed by checksum and position, with the
  overlap rule deciding (`:739-761`).
- The must-hold *A statement is admitted whole or not at all* (patched `:466-473`) says
  every reason rejects the whole statement. It adds AGENTS.md `:158-159`: only an
  admitted statement is skipped on its checksum.
- *Components* item 7 (patched `:565-568`) names correction records and bank-ID dedup.

### 3. The `autobook init` header in the Critical item

Critical (patched `:688-690`) now reads: "a directive other than a transaction (beyond
the header `autobook init` writes when it creates the owned file)". This is the
sign-off's wording, and it matches must-hold patched `:369-374`. Sources: 0005 `:233`,
`:1437-1441`, `:2305-2309`; AGENTS.md `:144-146`.

### 4. The no-AI wording

- The dictated sentence is word for word in both files. A scripted check, after
  normalising whitespace and stripping `**`, returns `True` for both.
- The definitions (patched `:543-546`) gain **"Both sentences describe no-AI mode."** In
  AI mode, the connection to the configured backend is allowed, bounded by *Nothing
  personal leaves the machine*, and is not a finding.
- In `SECURITY.md:45-48`, I added the same scope after the dictated sentences: "These two
  sentences describe no-AI mode, and that is part of what we want kept sound. With a
  model backend configured, Autobook also connects to that backend, and only what the
  paragraph above allows crosses it."
  - Why SECURITY.md too: its own previous paragraph (`:24-40`) describes a model backend
    that receives data. Read on its own, the dictated second sentence contradicts that
    paragraph. Without the clause, the two files would disagree on scope, which
    criterion 6 forbids.
  - The rest of SECURITY.md is untouched, as the brief's out-of-scope rule requires.

### 5. The reviewer's C5 rules

- **(a) Overlap in currencies that appear only on lines** (patched `:162-171`). A
  currency that is only observed fails closed. A statement that carries it must
  contain each line the other only observes. If both statements only observe it and
  the IDs are synthesised, any line in it rejects the statement. The High (patched
  `:715-716`) says "the lines of a currency only observed included". Source: 0005
  `:763-776`, `:679-684`.
- **(b) The gap that rejects versus the gap that only defers.**
  - New sub-bullet *Which gap rejects and which only defers* (patched `:118-130`). Only
    the missing predecessor rejects. A gap further back in the chain, or after the
    period end, makes the check not possible and defers the assertion.
  - I removed the false sentence "This 'not possible' applies to sources with a
    printed period only".
  - The *periodless* sub-bullet (patched `:146-161`) states that the source's
    **first** statement's check is not possible (no predecessor). It also lists the
    "periodless statement out of order" and "line before the previous closing date"
    rejections.
  - The High (patched `:712-723`) names the missing predecessor exactly and ends with
    an explicit "Not a finding" for the not-possible cases.
  - Sources: 0005 `:521-541`, `:601-651`, `:652-659`.
- **(c) A chosen match keeps the review fingerprint.**
  - New sub-bullet (patched `:443-452`). The recorded identity must resolve to exactly
    one entry that passes the predicate, is unclaimed, and still has the review
    fingerprint. This is checked at `decide`, apply, read-back, recovery and
    `resolve`, and also for an entry Autobook created.
  - New High clause (patched `:754-756`).
  - Sources: 0005 `:1325-1331`, `:3004-3011`.
- **(d) The exchange's owner, group and ACLs.**
  - The must-hold (patched `:519-532`) now has the full *File modes* rule:
    - the `O_CREAT | O_EXCL | O_NOFOLLOW` create at `0600`;
    - the ACL/xattr check on the scratch file before widening (remove, then refuse);
    - `fchmod` plus `fchown` to the owned file's group;
    - `fstat` of mode, owner and group on both files;
    - an owned file not the user's, or with an ACL or xattrs, is refused, not
      stripped.
  - The *Compare before replacing* bullet (patched `:384-389`) now says the swapped-out
    file is `fstat`ed, and that a permission change is exchanged back like a save.
  - The High (patched `:736-739`) covers mode, owner, group and ACL/xattr.
  - Sources: 0005 `:1974-1993`, `:2216-2224`; ch.14 `:87`; AGENTS.md `:420-429`.
- **(e) Recovery case by case.**
  - New must-hold *An interrupted batch is settled by recovery, case by case* (patched
    `:405-431`), with four cases:
    - committed: cleanup only;
    - *before* hash: the pre-image is recorded and never installed, then the batch is
      applied from the start;
    - *after* hash: the swapped-out file is checked, then validation against the
      journal's baseline, or a restore with exit 6; a permission change is a conflict;
    - neither hash: a conflict; touch nothing, keep the file and the journal, exit 4,
      and `resolve --keep-current`.
  - New High (patched `:703-707`), mirroring the AGENTS.md rubric's *Idempotency* class.
  - Sources: 0005 `:1998-2070`, `:2072-2076`; AGENTS.md `:386-419`.

## Fixes of the same kind, found in self-review

- **The Medium staging rule would mis-grade 0005 §10.3 step 5.** When a ledger file
  changes after the journal and the pre-image file exist, step 5 exits 4 and records
  the pre-image (`kind = rejected`; 0005 `:1700-1705`). As written, "a refusal records
  anything of its own in staging" graded that Medium. The Medium (patched `:765-767`)
  now exempts that record. Note that 0005 itself is slightly inconsistent here: the
  exit-4 row at `:278` says "nothing, in a refusal". The record exists so that no
  version goes untracked.
- *No booking without approval* cited §10.3 for recovery. It now cites §10.4 (patched
  `:360`).
- *Known gaps → A wrong but self-consistent OFX file* (patched `:619-621`) gains the
  periodless zero-sum residual. Sources: 0005 *Risks* `:3594`; ch.14 §14.4 `:130-131`.
- *Components* item 1 (patched `:558-559`) adds journal recovery.

## Not changed: human calls

- **Plugin network I/O vs "opens none".** The v3 adversary's note, which needs no
  action: the reader runs the user's Beancount plugins in Autobook's process
  (`src/autobook/book/reader.py:36-37`). A plugin that opens a connection would break
  the literal "opens none" in no-AI mode. Chapter 14 §14.2 (`:53-55`) treats plugins as
  the user's trusted code. Adding "a plugin's connection is outside this statement"
  would narrow a dictated invariant, so I left it for you. **Human, decide** whether
  the definitions should say so.
- **T5 prior-art** and the other deferred items in `deferred-findings.json`: not build
  work.

## Criterion 2: the deterministic check

The grep returns **41** lines on `git show HEAD:.oss-scanner/threat_model.md` and **14**
on the patched file. Each falls under (a)–(e):
- `:11` (d): proposal 0001 is superseded;
- `:501-503` (b) with (a): the import rule with the export-half `gnucash` exception;
- `:579-580` (c) with (a): the driver's converters and the one-off conversion, out of
  scope;
- `:588-601` (e) with (b): the leftovers, "historical, do not extend", and the import
  rule already enforced;
- `:675` (e): the `applier` session is a leftover;
- `:748-749` (b): severity for `ofxstatement` anywhere, or `gnucash` outside the export
  half.

I also checked GnuCash vocabulary the grep misses (`book`, `GUID`, `reconcil`,
`placeholder`, `num`, `session`). The only hits are:
- the `book/` package paths;
- the `staging.py` stub's docstring (e);
- 0005's own phrase "lines do not reconcile";
- the (a) and (e) passages.

## Gate and commit-readiness

- I ran `./engine/nox.sh gate` (the harness wrapper, with `PDCA_WORKTREE` set to the
  worktree). All 8 sessions succeeded:
  - fmt, lint and types;
  - test-3.14: 746 passed, 1 skipped (the `gnucash` import skip, as on base), 15
    deselected;
  - licences: 0 problems;
  - typos: typos-cli 1.48.0 is present, so it really ran;
  - docs: `lint_docs: OK`, `docs_links: 154 relative links … 0 broken`,
    `adr_index: 0 problems`.
- The target's pre-commit hooks (`.pre-commit-config.yaml`) are the machine-local-file
  guard and gitleaks.
  - Neither changed file matches the guard's pattern.
  - `git diff | gitleaks stdin` reports "no leaks found".
  - `git diff --check` is clean.
- **Filesystem slip.** I redirected the gate's output to
  `/tmp/issue145-v4-gate.log`, which is outside the allowed roots. It holds only nox
  output. I did not remove it, because cleanup belongs to the harness. After that I
  piped all output directly. nox's `.nox/` cache is inside the worktree.

## Forced refutation

The brief says no test is shipped for this docs-only patch. C4-verify will exit 77
(UNVERIFIABLE) by design.
- **(a) Genuine red?** Yes, for the deterministic checks.
  - The criterion-2 grep gives 41 hits on HEAD and 14 allowed hits patched.
  - The criterion-6 sentence is absent on HEAD, where `:224` says "No-AI mode makes no
    network connection", and present in both patched files.
  - Reverting the patch (`git show HEAD:` of both files) brings back all 41 hits and
    `:224`.
- **(b) Production path?** No code is driven; this is prose checked against design and
  code. This iteration I re-read each anchor I cite on `80f10c1`:
  - 0005 §4.1–4.3, §4.6, §5 in full, §8.2, §9.2–9.3, §10.1–10.6, §11 `:2287-2309`, §12,
    §17, §18.1 `:3000-3011`, *Risks*;
  - ch.14 in full;
  - AGENTS.md `:110-209`, `:340-474`.
- **(c) Fixture includes the fault?** Not applicable: there is no fixture. The grep
  runs over the real file, and the failing passages (`:224`, the FITID Medium, the
  narrow refusal exception) are the ones I replaced.

## For the PR body (the brief's instruction)

- Start with Motivation, then Problem and Change.
- Name the follow-up: the rest of SECURITY.md (opening `:3`, `:14-17`; *Scope* `:73-82`)
  still describes the GnuCash design. Ask the human to open an issue for it.
- `Refs #140`: the kNN gates are stated as `classifier.py` has them.
