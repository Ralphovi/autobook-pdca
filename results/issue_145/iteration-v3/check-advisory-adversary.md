# Adversarial review: issue 145 / threat-model-onto-0005 (iteration 3)

## Evidence: I tried to refute it and could not

- **Criterion 2 grep reproduced.** `git show HEAD:.oss-scanner/threat_model.md` returns 41 hits; the patched file returns 11. Each remaining hit is an allowed category:
  - `.oss-scanner/threat_model.md:11` is (d).
  - `:408-410` and `:610-611` are (b), with the B1 export-half exception carried.
  - `:469-470` is (c) plus (a).
  - `:478-491` and `:563` are (e).
  
  Other GnuCash-era terms the grep does not cover (`book`, `GUID`, `num`, `reconcil`, `placeholder`) appear only as package paths (`book/`) or inside the (e) leftover passage (`:52`, the `staging.py` docstring). The red→green is real and not tautological.
- **Code claims match the source.** I checked the file's statements about the code and found no false claim:
  - `paperless.py:13-14`, `:326` (`_origin`) and `:419` (`PaperlessClient`); `trial.py:701` and `:878` (the only `PaperlessClient(` call site in `src/`).
  - `pyproject.toml:87-94` (the ruff bans) and `tests/test_import_boundary.py`.
  - `tests/book/synthetic_book.py:10-11` (`noqa: TID251`).
  - The reader's guards: uncached `_load`, encrypted-file refusal, `insert_pythonpath`, `_LOADING` lock (`book/reader.py:9-33`, `:245`).
  - `book/identity.py:7-15`.
  - The kNN gates and their range errors (`classifier.py:327-334`, `:433-435`).
  - The 7 pipeline modules named as stubs are 18-line `NotImplementedError` stubs.
  - `trial.py:22-23` (report contents) and `:796-809` (written beside `--out` and moved over it).
- **Gates.** C4-ci is green (`gate-logs/C4-ci.log`: 0 broken links, ADR index clean). C4-verify exits 77 by design for a docs-only patch (brief *Falsifiability*). That is not a refutation; the harness already lifts it to §6.

## Refutations (rules that would mis-grade a later patch)

- NEEDS-HUMAN [impl] — **A refusal after a journal recovery is graded High, but proposal 0005 orders recovery before the version gate.**
  - What the file says: `.oss-scanner/threat_model.md:396-401` states "A refusal leaves every ledger file byte-identical" for the batch gate, the version gate and an unwritable ledger. `:596-598` rates it **High** when "a refusal (the batch gate, the version gate, an unwritable ledger) changes a ledger file". The only recovery exception, `:439-443` and `:623-626`, is pinned to refusing the review file with **exit 5**.
  - What 0005 says: `docs/design/proposals/draft/0005-beancount-ledger.md:1490-1496` has `apply` take the lock, then recover any journal, and only then check the version gate (exit 3). `:2549-2557` says "a recovery that ran stands". The exit-3 row (`:277`) and 0005 §17 (`:2810-2812`) say a refusal writes nothing **of its own**.
  - Concrete failing case: an `apply` crashes after the exchange and leaves a journal. The user then changes a rule, so the version tuple changes. `apply --from old-review` recovers by restoring the owned file's previous content through the exchange back, then refuses with exit 3. The owned file has changed during a version-gate refusal. This file grades that High, although it is design-conformant.
  - Fix: write the exception as "a journal recovery `apply` completed before any later refusal (exit 3, 4 or 5) stands and is reported", in all three places.
- NEEDS-HUMAN [impl] — **Admission rejection reasons from 0005 §5 are missing, and a GnuCash-era Medium survives that contradicts them.**
  - What the file says: the rejection list at `.oss-scanner/threat_model.md:84-87` omits several 0005 §5 rejections:
    - a cash statement holding a correction or reversal record (0005 `:463`, `:3671-3672`; the file only treats a correction record as hold-raising, `:125`);
    - "bank ID missing" on a bank-supplied source (0005 `:740-742`);
    - "duplicate bank ID in the statement" (0005 `:742-744`);
    - "conflicting line for a known bank ID" (0005 `:745-751`);
    - "period missing" and intraday cutoffs (0005 `:497-501`).
    
    AGENTS.md's hard rule *A statement is admitted whole or not at all* lists the bank-ID and correction cases.
  - Meanwhile the patch keeps the old **Medium** "a FITID collision drops a real transaction without a warning" (`:629`; pre-patch `:341`), even though it rewrote untrusted item 3 at `:268-270` around it.
  - Concrete failing case: a #30 admission patch drops the second of two lines that share a bank-supplied FITID and logs a warning. Under 0005 it should reject the whole statement ("duplicate bank ID in the statement"). Graded against this file, no must-hold bullet is broken and the severity is at most Medium. AGENTS.md's rubric (*Admission*: a statement "repaired" instead of rejected) makes it at least High.
  - Fix: add these reasons to `:84-87`. Replace the Medium with a High item for a duplicate or conflicting bank ID, a missing bank ID, or a correction record that is staged or dropped instead of rejecting the statement.
- NEEDS-HUMAN [impl] — **The Critical severity bullet drops the `autobook init` header exception that "What must hold" carries.**
  - What the file says: `.oss-scanner/threat_model.md:320-323` allows the owned file's header, which `autobook init` writes: the five root-name `option` lines and the store UUID comment (0005 `:233`, `:2305`; AGENTS.md *Write only to the owned file*). The Critical item at `:576-577` rates "Autobook writes a directive other than a transaction" with no exception.
  - Concrete failing case: the build-step-8 writer patch implements `init` (0005 `:2711`) and writes `option "name_assets" "…"` into the new owned file. A reviewer grading against the severity list rates that Critical.
  - Fix: add "(beyond the header `autobook init` writes when it creates the owned file)".
- NEEDS-HUMAN [human] — **Read alone, the mandated no-AI wording forbids the model backend in AI mode.**
  - What the file says: `.oss-scanner/threat_model.md:429-431` and `SECURITY.md:42-46` say: "The only network connection Autobook opens is to the configured paperless-ngx instance … and it opens none when no paperless instance is configured." Nothing in that sentence ties it to no-AI mode.
  - Where it contradicts the design: the file's own *Model adapter* bullet (`:224-229`) has a model backend that is "local by default", which is an HTTP endpoint. Only the High item at `:608-609` adds "in no-AI mode".
  - Concrete mis-grade: the model-adapter patch connects to a configured Ollama at `http://localhost:11434` while AI mode is on. A reviewer reading the must-hold sentence literally can flag it.
  - Why [human]: the human dictated this wording word for word (brief criterion 6, option a), so changing or scoping it is their decision. The cheap fix leaves the sentence as dictated and adds "Both sentences describe no-AI mode" to the definitions at `:432-438`.

## Note (no action required)

- Low, and plausibly covered by `:632` (a misconfiguration the user made). The claim that Autobook "opens none when no paperless instance is configured" (`:431`) does not hold for in-process Beancount plugins. The reader runs the plugins the user's main file names inside Autobook's process (`src/autobook/book/reader.py:36-37`), so a plugin that does network I/O opens a connection in no-AI mode. The file treats plugins as untrusted input (item 4, `:271-277`), but does not say they are outside the no-AI statement. One clause in the definitions at `:432-438` would close this. It is not raised as a §6 item, to avoid a rebuild for wording alone.

## Verdict

The mechanical evidence holds: the grep red→green, the code citations and the gate. Four of the rewritten grading rules would mis-grade a later patch that conforms to the design, or let a non-conforming one through. Three are wording fixes the builder can make; the fourth needs the human's call on the dictated no-AI wording.

<!-- pdca:leaf-complete -->
