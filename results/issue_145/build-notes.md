# Build notes: issue 145 (threat-model-onto-0005), iteration 7

The reviewer does not see this file.

- Source line numbers refer to `origin/main` `80f10c1`, the worktree HEAD.
- "Patched `:N`" means the line in the patched `.oss-scanner/threat_model.md` (915
  lines). The v6 file had 892.

## Starting point

The round-6 sign-off said: "Rewrite is otherwise sound; fix only these two small
points, change nothing else."

- I applied `iteration-v6/patch.diff` to `80f10c1`. It applied cleanly.
- I then made only the two repairs.
- I rebuilt the v6 files in memory (base plus the v6 patch) and diffed them against
  this result. The interdiff has five hunks, all listed below:
  - four in `.oss-scanner/threat_model.md`: the *Conflicting balances* bullet's last
    sentence plus the new nested bullet, the periodless failure sentence, the no-AI
    sentence, and the new High;
  - one in `SECURITY.md`: the no-AI paragraph.
- Nothing else moved. The kept paperless, bill-matcher and linkage bullets are untouched.

`patch.diff` is `git diff HEAD`, two files:
- base blobs `d5a146f` (`.oss-scanner/threat_model.md`) and `8e0b9f6` (`SECURITY.md`),
  matching `git ls-tree 80f10c1`;
- `git apply --cached --check` (forward, onto the base index) and `git apply --check -R`
  both pass;
- diffstat: 737 insertions, 167 deletions (v6: 714/167).

## Repair 1: conflicting balances, and the scan for holds on every rejection

The human pointed at "~:180-182". Those are the **patch.diff** line numbers of the
*Conflicting balances* bullet's last sentence (v6 file `:163-165`): "… is that check,
whose failure rejects without a hold." The no-AI pointers (~:708, SECURITY.md ~:42)
are also patch.diff lines (`:708`, `:1022`), which confirms how to read them.

- **The sentence that implied "no hold"** (patched `:163-166`) now says what 0005
  `:587-594` says:
  - the statement's own check runs first;
  - its failure rejects the statement with no hold **of its own**, and no other pair
    and no recheck is evaluated;
  - the scan for holds below still runs and can hold the source.
- **New nested bullet, *Every rejection still scans for holds*** (patched `:167-183`).
  It sits under *Conflicting balances*, as the sign-off and the round-6 adversary asked.
  The periodless bullet's existing "*Conflicting balances* does" therefore carries the
  scan to periodless sources too. It states:
  - whatever the reason a file is rejected (examples: a failed balance check, an
    unresolved overlap, an original-checksum match, more than one statement), every
    readable statement, and every intact record of an incomplete or truncated one, is
    still scanned for correction markers and for end-of-day closing balances that
    conflict with an admitted one. Their holds are recorded before it stops, and no line
    is staged. Sources: 0005 `:693-698` (verbatim in substance), `:568-570`,
    `:780-782`;
  - the rejection keeps its own reason and the hold is recorded with it. Sources: 0005
    `:443-451` for the original-checksum guard ("the hold the scan raises is recorded
    with it") and `:612-615` for periodless. This is the reviewer's round-6 C5 case: a
    different conversion of an admitted original that also states a different
    same-day close keeps the checksum reason **and** holds;
  - what a rejected statement's balance is compared with: an admitted one on the same
    day, and on a different date by the pair rule only where admitted statements alone
    cover every day between them in that currency; for a periodless source, the same
    day only. Source: 0005 `:570-575`;
  - identity is resolved against staged identities as well as the configuration, so a
    source the configuration no longer maps is still held. Source: 0005 `:575-578`.
    I included it because otherwise "identity not configured, so no hold" would read
    as conformant, and the new High would not catch it;
  - "The other balance must be an admitted statement's": a hold raised only against a
    statement that a periodless source's first call then discards is discarded with
    it. Source: 0005 `:622-624`.
- **Judgement call: correction markers are qualified as a cash statement's** ("(a cash
  statement's correction or reversal records, above)").
  - 0005 `:696` says "cash correction markers".
  - Investment statements follow §18.2 (0005 `:791-793`).
  - "above" points at the reject list's correction-record item (patched `:94-97`).
- **Judgement call: the periodless failure sentence** (patched `:197-199`).
  - v6 said: "A failed check against the predecessor rejects it (…) without a hold,
    since a missing statement is the likely cause."
  - That carries the very implication repair 1 drops: a failed *own* balance check
    (for a periodless statement, the check against its predecessor *is* its check)
    means "no hold" overall.
  - I changed "without a hold" to "with no hold of its own" and appended "; the scan
    for holds above still runs".
  - I read this as inside repair 1, not as "something else". Leaving it would leave
    the defect the sign-off named in one of its two places.
  - 0005 itself says "without a hold" at `:634-636` and `:640`. It stays consistent
    only through its general rule at `:693-698`, which the threat model now states.
- **New High** (patched `:851-855`). It opens with the sign-off's words verbatim: "a
  rejected statement's correction marker or conflicting closing balance raises no
  hold". Then "whatever reason it was rejected for", with a pointer to the bullet.
  - **Judgement call: a "Not a finding" clause.** "no hold for a conflict with a
    statement that ends up not admitted, such as one a periodless source's first call
    then discards (proposal 0005 §5) or one of a refused run (§9.3)".
  - Without it, the new High would mis-grade two design-conformant cases:
    - 0005 `:622-624`: a hold raised only against a statement the periodless first
      call discards is discarded with it;
    - 0005 §9.3 `:1418-1421`: a refused run records a balance-conflict hold only where
      at least one balance is from a statement an earlier run admitted ("a conflict
      between two files of the refused run alone raises no hold").
  - The carve-out names only conflicts with a non-admitted statement. Correction-marker
    holds get no exemption (§9.3 records them on a refused run too, `:1411-1412`).
  - It sits beside the other admission Highs, right after the line-level-fix item, which
    already mentions "the source held".
- **Not changed:**
  - the source-hold bullet (patched `:210-212`, "A rejection can raise a source
    hold …"), which is consistent with the new rule;
  - the must-hold *A statement is admitted whole or not at all* (patched `:560-567`).
    The sign-off placed the rule in the *Conflicting balances* bullet plus one High,
    and said "change nothing else". **Human, decide** whether you also want a one-clause
    pointer in that must-hold, for example "…and every rejection, whatever its reason,
    still records the holds its scan raises".

## Repair 2: the no-AI sentence, scoped to no-AI mode

- **`.oss-scanner/threat_model.md`** (patched `:628-631`) and **`SECURITY.md:42-48`**:
  - the second sentence now begins "In no-AI mode, the only network connection Autobook
    opens is …";
  - the capital "The" became "the";
  - the rest of the sentence is unchanged, word for word;
  - the SECURITY.md paragraph is re-wrapped to its 80-column width. No words changed
    beyond the scoping.
- **Both files agree.** After normalising whitespace and stripping `**`, both contain
  the identical two-sentence statement: "No-AI mode sends nothing to a model backend. In
  no-AI mode, the only network connection Autobook opens is to the configured
  paperless-ngx instance (the read client: `GET` only, bill metadata), and it opens none
  when no paperless instance is configured."
- **The definitions are unchanged**, as the sign-off asked:
  - "**Both sentences describe no-AI mode.**" (patched `:638`);
  - the *No-AI mode* and *configured paperless instance* terms (`:632-637`);
  - "These two sentences describe no-AI mode" in SECURITY.md (`:46`).

  They remain true.
- **Note for sign-off.** Criterion 6 says "worded exactly like this". This wording now
  differs from that literal text by the "In no-AI mode, " prefix and the lower-case
  "the". That is the round-6 sign-off's instruction, recorded in the brief's Iteration 6
  carry-forward, which the reviewer can see. The PR body should quote the final wording.
- The High at patched `:873-877` ("in no-AI mode, anything is sent to a model backend,
  or a connection is made to any host other than the configured paperless instance") is
  already scoped. Unchanged.
- **The code still satisfies the statement:**
  - `PaperlessClient` (`src/autobook/pipeline/paperless.py:419`) is the only network
    client in `src/`;
  - it connects only to the configured origin (`paperless.py:13-14`, `_origin` `:326`);
  - it is built only from the linkage backtest's `--paperless-url`
    (`src/autobook/pipeline/trial.py:701`, `:878`).

## Criterion 2: the deterministic check

The grep returns:
- **41** lines on `git show HEAD:.oss-scanner/threat_model.md`;
- **14** on v6;
- **14** on this file.

They are the same lines as v6, shifted by the 18 lines repair 1 adds above them. Neither
repair adds a hit.
- `:11` (d);
- `:596-598` (b) with (a);
- `:678-679` (c) with (a);
- `:687`, `:689`, `:691`, `:693`, `:700` (e) with (b);
- `:777` (e);
- `:878-879` (b).

## Gate and commit-readiness

- **The gate.** `./engine/nox.sh gate` (the C4-ci runner), with `PDCA_WORKTREE` set to
  the worktree, ran after the last edit. All 8 sessions succeeded:
  - fmt, lint and types;
  - test-3.14: 746 passed, 1 skipped (the `gnucash` import skip, as on base), 15
    deselected;
  - licences: 0 problems;
  - typos;
  - docs: `lint_docs: OK (7 ADR(s) checked)`; `docs_links: 154 relative links in 42
    Markdown files, 0 broken`; `adr_index: 7 ADRs, 0 problems`.
- **Typos really ran.** typos-cli 1.48.0 (`~/.cargo/bin/typos`, the version CI pins) is
  clean on both changed files.
- **The target's pre-commit hooks** (`.pre-commit-config.yaml`):
  - machine-local-file guard: neither path matches its pattern;
  - gitleaks: `git diff HEAD | gitleaks stdin` and a per-file scan of both files report
    "no leaks found". The installed gitleaks is 8.21.2 and the hook pins v8.30.1. The
    change is plain prose with no token-shaped strings.
- `git diff --check` is clean.
- **Line widths:**
  - every new or rewrapped line in `threat_model.md` is at most 88 columns. The count of
    lines over 88 is still 40, all pre-existing;
  - SECURITY.md's paragraph is at most 80 columns.

## Filesystem: one slip, disclosed

- Early in the build I ran `git diff HEAD > /tmp/v7-full.diff.tmp`. That wrote a scratch
  copy of the diff to `/tmp`, outside the worktree and the bundle. I never used it.
- Its content is the same docs-only prose diff as `patch.diff`: no secret, credential or
  personal data.
- Following the harness rules, I did not delete it; cleanup is the harness's.
  **Human:** `/tmp/v7-full.diff.tmp` can be removed.
- Everything else ran in the worktree, or in Python fed from a heredoc. Those runs were
  the v6 rebuild, the interdiff and the repair checks. The worktree's untracked set is
  empty apart from the ignored caches the gate makes.

## Forced refutation

By the brief's design, no test ships for this docs-only patch, so C4-verify will exit 77
(UNVERIFIABLE) and land in §6. The deterministic checks are the criterion-2 grep and the
scripted repair checks below.

- **(a) Genuine red?** Yes. A scripted check looks for each repair's key sentence in
  three texts: base (`git show HEAD:`), v6 (rebuilt in memory from
  `iteration-v6/patch.diff`) and the patched file, with whitespace normalised and `**`
  stripped.
  - **10 new sentences: absent on base and on v6, present now.**
    - Repair 1 (8):
      - the own-check sentence;
      - the scan bullet's heading;
      - every readable statement and intact record scanned;
      - holds recorded before stopping;
      - reason kept with the hold;
      - staged identities;
      - the periodless "no hold of its own … scan still runs";
      - the High's dictated text.
    - Repair 2 (2): the scoped no-AI statement in each file.
  - **4 v6 defect sentences: present in v6, absent now.**
    - "whose failure rejects without a hold.";
    - the periodless "…do not reconcile") without a hold, since";
    - the unscoped "No-AI mode sends nothing to a model backend. The only network
      connection" in each file.
  - **3 definitions: present in v6 and still present now.**
  - Reverting the whole patch brings back all 41 grep hits and base `:224`.
- **(b) Production path?** No code is driven: this is prose. I checked each sentence
  against the design text, on `80f10c1`:
  - 0005 §5 `:420-799`, in particular `:426-462`, `:560-600`, `:601-651`, `:691-737` and
    `:778-793`;
  - §9.2 `:1368-1387`;
  - §9.3 `:1389-1423`.

  For repair 2 the code anchors are above (`paperless.py`, `trial.py`).
- **(c) Does the check include the failing passages?** Yes. There is no fixture: the
  checks run over the real files. The passages the sign-off named are the ones replaced:
  - v6 `:163-165`, patch.diff `:181-182`;
  - v6 `:610-612`, patch.diff `:708`;
  - SECURITY.md v6 `:43`, patch.diff `:1022`.

  The periodless sentence (v6 `:179-181`) carries the same implication, so it is
  checked too.

No external dependency was missing, so there is no NEEDS-HUMAN for one.

## For the PR body (the brief's instruction)

- Start with Motivation, then Problem and Change.
- Quote the final no-AI wording, with the "In no-AI mode," scope added at sign-off.
- Name the follow-up: the rest of SECURITY.md still describes the GnuCash design (opening
  `:3`, `:14-17`; *Scope* `:76-87` on the patched file, `:71-82` on base). Ask the human
  to open an issue for it.
- Add `Refs #140`: the kNN gates are stated as `classifier.py` has them.
