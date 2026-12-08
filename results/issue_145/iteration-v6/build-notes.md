# Build notes: issue 145 (threat-model-onto-0005), iteration 6

The reviewer does not see this file.

- Source line numbers refer to `origin/main` `80f10c1`, the worktree HEAD.
- "Patched `:N`" means the line in the patched `.oss-scanner/threat_model.md` (892
  lines).

## Starting point

The round-5 sign-off said: "Fix exactly these six places where the threat model
contradicts proposal 0005, change nothing else."

- I applied `iteration-v5/patch.diff` to `80f10c1`. It applied cleanly.
- I then made only the six repairs. Several of them name more than one place in the
  file ("Apply to must-hold and severity", "Keep the High severity rubric consistent",
  "in all … places"), so each repair below lists every line it touched.
- I rebuilt the v5 file in memory and diffed it against this one. The interdiff touches
  only the passages listed below. The kept paperless, bill-matcher and linkage bullets
  are untouched, and so is `SECURITY.md`; its v5 hunk is unchanged.

`patch.diff` is `git diff HEAD`, two files:
- base blobs `d5a146f` (`.oss-scanner/threat_model.md`) and `8e0b9f6` (`SECURITY.md`),
  matching `git ls-tree 80f10c1`;
- `git apply --cached --check` (forward, onto the base index) and `git apply --check -R`
  both pass;
- diffstat: 714 insertions, 167 deletions (v5: 650/165).

## The six sign-off repairs

### 1. Read-back mismatch: queued only before the write

- **Must-hold `match_existing`** (patched `:506-518`):
  - The search now runs "at proposal, again at apply, again in the read-back and in
    recovery". Recovery runs it too (0005 `:1729-1732`).
  - A failure of the search, or of any match check below it (chosen match, identity):
    - **at proposal or apply, before the write**: the row is queued and the rest of the
      batch goes on;
    - **in the read-back or in recovery, after the write**: the **whole batch fails**
      and is rolled back (exit 6), with no row of it committed. It is never the matched
      row queued alone while the others are marked applied.
  - The v5 text "otherwise the row is queued" is gone.
- **High** (patched `:781-788`): adds a **partial batch** to the read-back item: a
  failure in the read-back or in recovery, a matched row's failed search or match check
  included, settled row by row (the failing row queued or left out, the rest marked
  applied) instead of failing the whole batch. This is the adversary's concrete case.
  No v5 High caught it, because the row is "queued", not "reported applied".
- **Judgement call: the `resolve` carve-out**, in both places. "An attended
  `autobook resolve` is not the read-back: a row that does not pass there becomes
  `unverified`."
  - Without it, the new High would mis-grade a design-conformant `resolve`. `resolve`
    checks each row "as the read-back would" and may leave some rows `unverified`
    while it marks others `applied`.
  - 0005 itself draws this line at `:3161-3163`: "after it, in the automatic read-back
    and in recovery, it fails the batch, while in an attended `resolve` it is a
    **row** failure".
- **Sources:**
  - 0005 `:2873-2882`: "A mismatch in the read-back rolls the batch back";
  - `:3172-3174`: "a mismatch in the read-back or in recovery, after the write, fails
    the batch, which is rolled back whole (exit 6, §10.3 step 8)";
  - §10.3 step 3 `:1594-1605`, `:1687` ("A row that fails is queued");
  - step 6 `:1719-1728`;
  - step 8 `:1913-1917`;
  - §9.2 `:1386-1387`;
  - §4.3 exit 6: "no row of the batch was committed"; a matched-only batch has
    nothing to restore;
  - §10.4 `resolve` `:2086-2092`.
- **Not changed:** "Each failure stops at its own level" (patched `:550-553`, "a
  per-row problem queues that row") mirrors 0005 §9.2 word for word. It does not
  contradict 0005, and the match bullet now says plainly that a failure after the write
  fails the batch, so I left it alone ("change nothing else").

### 2. Recovery of an interrupted undo

- **Must-hold, *Written, never validated*** (patched `:478-491`):
  - the batch is validated "by the checks of the operation the journal records: for an
    apply, the read-back and the assertions; for an undo, **undo's own checks**
    (proposal 0005 §10.5), never apply's";
  - on a pass, an undo's rows actually undone return to `pending` with a new revision,
    and recovery of an undo never marks a row applied;
  - on a failure, the previous content is restored (exit 6), and every row of an undo
    keeps its pre-undo status and claim.
  - I wrote "the operation the journal records", not "the command that recovers", on
    purpose: an `apply` run can recover an undo journal and vice versa (0005
    `:1998-2007`), and the journal names the operation (`:1947`, `:2153-2156`).
- **Recovery High** (patched `:792-798`) adds: "validates an interrupted undo with
  apply's checks instead of undo's own (proposal 0005 §10.5), marks a row of an undo
  applied, or returns one to `pending` without undo's checks passing".
- **Refusal exception widened** to "a journal recovery (by `apply` or `undo`) completed
  before any later refusal (exit 3, 4 or 5) stands and is reported", in all four places
  it occurs:
  - must-hold *A refusal leaves every ledger file byte-identical* (patched `:564-569`).
    Its "why" sentence keeps v5's exact `apply` wording and adds "and `undo` before its
    own checks and refusals (§10.4, §10.5)".
    - A first draft said "recover … before anything else". That clashes with
      `:465-466` ("for `apply`, after only the first check of the review file"), so I
      dropped it.
  - must-hold *A refusal does not block the user's bookkeeping* (patched `:628-633`);
    §10.5 added to its citations;
  - High (patched `:835-837`);
  - Medium (patched `:876-881`).
- **Sources:**
  - 0005 `:2054-2061` (for an undo, its own checks; rows returned to `pending`);
  - `:2141-2147` (rows actually undone; revision incremented, also in recovery);
  - `:2153-2173` (undo's own read-back; "Recovery of an undo never marks a row
    applied"; restore keeps the pre-undo status);
  - `:1998-2007` (`undo` looks for a journal first);
  - AGENTS.md `:454-457` ("recovery never validates an undo with apply's checks").

### 3. Closing balances: same date vs different dates

- **Admission bullet:**
  - v5's *Out of order* bullet lumped in "two end-of-day closing balances … that
    disagree". It now covers the recheck only (patched `:149-152`).
  - A new **Conflicting balances** sub-bullet (patched `:153-165`) states:
    - two closes dated the **same day** must be equal;
    - two on **different dates** may differ. They must reconcile: the later minus the
      earlier equals the sum of the lines on the days after the earlier date through
      the later one, from statements carrying that currency, counted as the balance
      check counts them;
    - they are compared only once every one of those days is covered in that currency
      (this statement included); a pair with an uncovered day is compared when a later
      admission covers it;
    - a periodless source has only the same-day comparison;
    - a failing pair rejects and holds;
    - the statement's own opening/closing pair is the balance check itself, whose
      failure rejects without a hold.
  - The periodless bullet's existing "*Conflicting balances* does" now points at this
    sub-bullet, just above it.
- **High** (patched `:808-826`):
  - "or recheck or pair of closing balances" became "over **conflicting closing
    balances** as the admission bullet defines them (two on the same day that differ;
    two on different dates whose difference the lines of the days after the earlier
    through the later, every one of them covered, do not make up)";
  - the *Not a finding* list adds: "nor two closing balances on different dates that
    differ by what the lines between them sum to, or that have a day between them not
    yet covered (the pair is compared once it is)". That is the reviewer's 100 → 110
    example.
- **Sources:** 0005 `:560-567` (same-date rule), `:578-600` (pair rule, own check
  first, a failing pair holds), `:574-575` and `:641-642` (periodless: same-date only).
- **Not changed:** the adversary's untagged low note, that the conflicting-balance scan
  also runs for a statement rejected for another reason (0005 `:568-575`). The sign-off
  did not route it, and "change nothing else" rules it out. **Human, decide** whether
  you want it as a follow-up.

### 4. Relinquished entries

- **Component bullet *Undo*** (patched `:304-308`): adds the third condition, "that row
  is not `rejected`", and "An entry whose row `autobook resolve --reject` left as the
  user's is relinquished: undo, recovery and undo resolution never remove it".
- **Must-hold *Undo is narrow*** (patched `:499-505`): the same condition. A
  relinquished entry is never removed (live undo, recovery, undo resolution), although
  it is in the owned file and carries a staged create's ID, and its row keeps its status
  and revision.
- **High** (patched `:804-806`): "undo removes an entry Autobook did not create, or one
  relinquished to the user (its row `rejected`, for example by
  `autobook resolve --reject`), whether in a live undo, in recovery or in undo
  resolution".
  - I wrote "**for example**" because an `x` on an `unverified` row is "the same
    staging-only rejection as `resolve --reject`" and also leaves the entry as the
    user's (0005 `:1510-1516`).
  - The condition that binds is "its row is `rejected`". The two must-hold texts state
    it generically.
- **Sources:** 0005 `:2134-2144`, `:2089-2092` ("never removed by a later undo").
  AGENTS.md `:449-452` names only the two older conditions; 0005 is the newer and fuller
  statement, and the sign-off asked for it.

### 5. Symlinked owned path

- **New must-hold bullet** (patched `:443-449`), stating 0005 §10.6's rule as
  specified:
  - why: the reader would hash the link's target while the exchange swaps the link
    itself;
  - `autobook init` and every write's preflight check the owned path with `lstat` and
    refuse (exit 4) a symbolic link or anything but a regular file;
  - it is checked again with the re-hash immediately before the exchange;
  - the exchange is made relative to a directory descriptor opened on the owned file's
    real directory.
- **Known gaps** (patched `:738-744`):
  - the ch.14 §14.5 open item is narrowed to "when it resolves outside the directory
    tree the ledger includes" (ch.14 `:159` wording);
  - a sentence says ch.14 also lists the symlink case there, but 0005 §10.6 already
    specifies it, "so a write through one is a finding, not this gap".
  - ch.14 is not edited.
- **High** (patched `:799-803`): "or through an owned path that is a symbolic link or
  not a regular file instead of refusing it". It sits beside the plain-rename and
  compare items, which guard the same exchange.
- **Sources:** 0005 `:2275-2281`; AGENTS.md `:356-358`; ch.14 `:156-160` (the open
  item).

### 6. Ambiguity flag

- **Medium** (patched `:869-873`):
  - "an ambiguity-flagged merchant is pre-marked `a` by a decision below the flag in the
    precedence table (a memo-pattern rule, kNN or the LLM), or an LLM row is pre-marked
    before shadow mode has measured it";
  - "Not a finding: a flagged merchant decided by a creditor-ID rule or a qualifying
    document-keyed rule, both above the flag (AGENTS.md, *Classification rules*)".
- **Not changed:** the cascade bullet (patched `:252-260`, "then the ambiguity flag
  (forces review), then memo-pattern rules …") already lists the flag in its
  precedence position, so I left it.
- **Sources:** AGENTS.md `:478-486` (table), `:495-497` ("only a creditor-ID rule or a
  qualifying document-keyed rule, both above the flag, may decide it"); the target's
  review rubric, *Abstention erosion* ("an ambiguity-flagged row pre-marked by a tier
  below the flag").

## Criterion 2: the deterministic check

- The grep returns **41** lines on `git show HEAD:.oss-scanner/threat_model.md`, **14**
  on v5, and **14** on this file.
- They are the same lines as v5, shifted. None of this iteration's text adds a hit:
  - `:11` (d);
  - `:578-580` (b) with (a);
  - `:660-661` (c) with (a);
  - `:669`, `:671`, `:673`, `:675`, `:682` (e) with (b);
  - `:759` (e);
  - `:855-856` (b).

## Criterion 6

The dictated sentence is present verbatim, after normalising whitespace and stripping
`**`:
- in `.oss-scanner/threat_model.md` (patched `:610-612`, unchanged from v5);
- in `SECURITY.md:42-45` (unchanged from v5).

On base it is absent from both files.

## Gate and commit-readiness

- **The gate.** `./engine/nox.sh gate`, with `PDCA_WORKTREE` set to the worktree, ran
  after the last edit. All 8 sessions succeeded:
  - fmt, lint and types;
  - test-3.14: 746 passed, 1 skipped (the `gnucash` import skip, as on base), 15
    deselected;
  - licences: 0 problems;
  - typos;
  - docs: `lint_docs: OK (7 ADR(s) checked)`; `docs_links: 154 relative links in 42
    Markdown files, 0 broken`; `adr_index: 7 ADRs, 0 problems`.
- **Typos really ran.** typos-cli 1.48.0 is installed (`~/.cargo/bin/typos`, the
  version CI pins), and `typos` on the two changed files is clean.
- **The target's pre-commit hooks** (`.pre-commit-config.yaml`):
  - machine-local-file guard: neither changed path matches its pattern;
  - gitleaks: `git diff HEAD | gitleaks stdin` and a per-file scan of both files
    report "no leaks found".
    - The installed gitleaks is 8.21.2; the hook pins v8.30.1.
    - The change is plain prose with no token-shaped strings, so I expect the same
      result under the pinned version.
- `git diff --check` is clean.
- **Filesystem:** I wrote nothing outside the worktree and this bundle, and made no
  scratch files. The v5 rebuild and the repair checks ran in Python from stdin or a
  heredoc. The worktree's untracked set is empty, apart from the ignored caches the
  gate makes.

## Forced refutation

By the brief's design, no test ships for this docs-only patch, so C4-verify will exit
77 (UNVERIFIABLE) and land in §6. The deterministic checks are the criterion-2 grep
and the repair checks below.

- **(a) Genuine red?** Yes. A scripted check looks for each repair's key sentence in
  three texts: base (`git show HEAD:`), v5 (rebuilt in memory) and the patched file.
  - All 19 checks are **absent on base and on v5, and present now**: four for repair 1,
    four for repair 2 (the widened exception counted 0/0/4), three each for repairs 3,
    4 and 5, and two for repair 6.
  - Six v5 defect sentences are **present in v5 and absent now**:
    - "otherwise the row is queued.";
    - "journal recovery `apply` completed";
    - "… closing balances of the source and currency that disagree";
    - the unconditional ambiguity-flag Medium;
    - "when it is a symbolic link or resolves outside the include tree";
    - the bare "undo removes an entry Autobook did not create;".
  - Reverting the whole patch brings back all 41 grep hits and `:224`.
- **(b) Production path?** No code is driven. This is prose, checked against the design
  and AGENTS.md. This iteration I re-read every anchor I cite on `80f10c1`:
  - 0005 §4.3 (`:270-283`), §5 `:495-674`, §9.2 `:1370-1387`, §10.3 `:1473-1933`,
    §10.4 `:1935-2130`, §10.5 `:2132-2182`, §10.6 `:2184-2285`, §18 `:2842-2884`,
    §18.1 `:3140-3190`;
  - ch.14 in full;
  - AGENTS.md `:275-519`.
- **(c) Does the check include the failing passages?** Yes. There is no fixture: the
  checks run over the real file. The six passages the sign-off named (v5 `:481`,
  `:457-464`, `:149-153`, `:292-294`/`:474-475`/`:754`, `:700-703`, `:811-812`) are the
  ones replaced, and each repair's High or Medium line was re-checked with them.

No external dependency was missing, so there is no NEEDS-HUMAN for one.

## For the PR body (the brief's instruction)

- Start with Motivation, then Problem and Change.
- Name the follow-up: the rest of SECURITY.md still describes the GnuCash design
  (opening `:3`, `:14-17`; *Scope* `:73-82`). Ask the human to open an issue for it.
- Add `Refs #140`: the kNN gates are stated as `classifier.py` has them.
