Bash was unavailable in this run (apply-seccomp failed before any command started); the review was done with Read, Grep and Glob against `$PDCA_TARGET`.

# Plan review — issue 113 / github-setup-onto-ledger

The problem statement matches the thread. Issue #113 names the templates, the GnuCash tracker link, the triage prompt and redaction rule, and asks "Check whether `area:launcher` still makes sense". The milestone half is recorded as done on 2026-11-29. The brief explains why it departs from the thread's "point to … the driver project": it gives no URL by a human decision at Plan. The target is `Ralphovi/autobook @ main` with no `Depends on`, and nothing there is left unresolved. My findings are about places where the criteria contradict each other, or don't match the grep the brief itself relies on.

- NEEDS-HUMAN — **Criterion 1 can't pass without changing the overrides, and the scope forbids that.** The grep in criterion 1 includes `reconciled` (and `book process`). Two override lines match it:
  - ADR-0003 `docs/design/adr/0003-issue-priority-and-automated-triage.md:70`: "Booking-integrity bugs get at least P1 … corrupt a book or set the reconciled flag";
  - `.github/triage/prompt.md:53` (the `booking_integrity` flag): "… corrupt a book or set the reconciled flag".

  But criterion 4 says "The decision (two dimensions, the P0–P3 table, **the overrides**, …) is unchanged". The out-of-scope list also excludes "any change to `_ACCOUNT_PATH`, the priority table, **the overrides** …". Neither line is in *Defect* or criterion 3. Either Do edits the override wording and breaks the stated scope, or criterion 1 stays red. The planner should say outright that the override **wording** gets restated in ledger terms (for example "change an entry Autobook did not create, or a file other than the owned file") while its **meaning and floor** stay the same, and add both lines to *Defect*.

- NEEDS-HUMAN — **The *Defect* list leaves out locations that criterion 1 will flag.** Criterion 4 binds Do only to "Every location listed under *Defect* in ADR-0003", but the grep goes wider. Locations in the target that the brief doesn't list:
  - `.github/triage/labels.json:4`: the `sev:critical` description "Wrong or duplicated booking, corrupted book, **reconciled flag set**, float money, data leak";
  - `.github/triage/prompt.md:35`: the `correlator` area "… pending transfers, **scheduled transactions**". Proposal 0005 drops scheduled transactions (`docs/design/proposals/draft/0005-beancount-ledger.md:110` "no scheduled transactions"; `:3430`). This is a semantic change to an area definition that neither criterion 3 nor the scope mentions;
  - ADR-0003 `:94`: "a GnuCash account path under a standard top-level account" in §5. The brief lists only `:127`;
  - ADR-0003 `:70`: see the first finding.

  Criterion 1 will catch all of them, but criteria 2–4 are the reading check. List them so the two kinds of check agree and the area change is reviewed on purpose rather than slipped in.

- NEEDS-HUMAN — **The list of tracker actions misses the `sev:critical` label description.** The out-of-scope bullet says the workflow never edits an existing label (`labels.json:2`). It names only `gh label delete area:launcher` and `gh label edit area:book` / `area:contracts` as human follow-ups. If Do rewrites `sev:critical` in `labels.json` (criterion 1 forces it), the label on GitHub keeps "corrupted book, reconciled flag set". The PR body should list `gh label edit sev:critical --description …` too. Otherwise the stated invariant ("every artifact that shapes how an issue is … triaged states the design in force") stays false on GitHub.

- NEEDS-HUMAN — **The grep's `reconciled` term clashes with valid ledger wording.** Under 0005, "reconciled" is a live ledger concept: S2 trades are "not yet reconciled" (`0005-beancount-ledger.md:973`, `:3286`). If the restated severity or override text needs it, criterion 1 counts that line as a GnuCash hit, because its escape clause allows only "lines that name the one-off GnuCash conversion (B1)". Either drop `reconciled` from the pattern or tighten it to `reconciled flag`. As written, the criterion can mark correct ledger wording red.

- NEEDS-HUMAN — **Criterion 5's command is missing from the target, and the test command differs from CI.** There is no `engine/nox.sh` in the target repo, only `noxfile.py`. The brief says it is the harness's own, so Check needs to know which checkout provides it, or the criterion can't be checked on the target. Also, the brief's command is `python3 -I -m unittest discover -s .github/triage`, while the CI job runs `python -I -m unittest discover -s .github/triage -v` on Python 3.14 (`.github/workflows/triage-priority.yml:88-90`). This is small, but "the test job runs it" is only true with that interpreter.

Root cause, scope (one wording slice across nine files, with no code logic change; `_ACCOUNT_PATH` is correctly left alone) and target: I tried to fault each and could not, apart from the items above.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
