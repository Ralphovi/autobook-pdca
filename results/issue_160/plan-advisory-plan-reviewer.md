Bash was unavailable in this run (every command failed with `apply-seccomp: … Permission denied`); this review used Read, Grep and Glob only.

# Plan review — ofx-parser-and-admission-core

I checked the problem statement against the target source. The stubs are at `src/autobook/pipeline/admission.py:16-18`, `statement_source.py:16-18` and `staging.py:17-19`, and the CLI has only `export` (`cli.py:64-89`). The cited peers resolve: `normaliser.py:143-147` and `contracts.py:140-150`. All ten "settled with milestone 3a" anchors in 0005 resolve too: :356, :418, :629 and :672 are wrapped lines, and :1405 reads "until milestone 3a settles". I found no fault in the root-cause framing. The findings below are about the record, a contradiction in the scope, the dependency and the criterion.

- NEEDS-HUMAN — **I could not check the thread: there is no `notes.json` and no `sources/` directory in the bundle.** My cwd holds only `brief.md`, `dependency-state.json` and `.claude/`. So I could not confirm the "Decisions taken at Plan (human, 2026-12-06), binding" (D1, D3, D4, D5, split boundary) against any tracker comment. The decisions are also numbered D1, D3, D4, D5, with **no D2**. Either a decision was dropped from the brief or the numbering is a leftover. The human should confirm which before sign-off, because Do treats every D-item as binding.

- NEEDS-HUMAN — **D1 is both in scope and out of scope.**
  - Brief line 7 says "D1. Overlap is #31's", then has this child reject on overlap ("overlaps an admitted statement", "bank ID already staged").
  - Success criterion §2 asserts "D1's two reasons" (line 46).
  - The out-of-scope list includes "D1 (#31);" (line 101).
  - Do and Check could read this as "don't build the two D1 rejections." Reword the out-of-scope item to what is actually deferred, e.g. "0005 §5's count-aware overlap rule and memo-format handling (#31)". 0005 :486-520 and :393-403 describe the full rule that this child does *not* build.

- NEEDS-HUMAN — **D3 lists "a memo-format change stays rejected (#31)" (line 13), but no rejection reason in criterion §2 covers it.** The §2 list (lines 37-50) has no memo-format reason. One of two things is true:
  - It is a sub-case of the D1 overlap rejection. If so, the brief should say so.
  - It is a separate reason. If so, it has no red→green test and Do may skip it.

- NEEDS-HUMAN — **The prerequisite has not landed.** `dependency-state.json` gives `"145": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. The target is still `Ralphovi/autobook @ main`. The ordering note (line 120) says this bundle "Builds after #145 … both edit `.oss-scanner/threat_model.md`" and that the security review "is graded against the rewritten model". If Do starts on `main` before #145 merges, you get one of two outcomes:
  - The threat-model hunk conflicts with #145's rewrite.
  - Security review grades against the old model.

  Either hold the run until #145 is merged, or declare it `Stacks on: 145` with #145's branch as the base.

- NEEDS-HUMAN — **D4's atomicity promise has no test.** D4 (line 17) and the invariant (line 72: "the single store transaction") rest on one `BEGIN IMMEDIATE` … one commit per call. No assertion in §1-§6 exercises it. For example: no test makes a call fail midway (an exception after the first file's admission, or a ledger-load error after the store opens) and then checks that every table is unchanged. As written, Do could commit per file and every listed test would still pass. Add one red→green case for this, or drop the transaction claim from the invariant's self-test.

- NEEDS-HUMAN — **The scope is not one logical fix.** It covers a parser, a new `config.py` schema, a new SQLite store, around 30 rejection reasons, a new CLI subcommand with a driver protocol (`--producer`, `--originals-from -`), and doc rewrites. The doc rewrites span 5 ch.5 sections (`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341`), 10 proposal anchors with new *Open questions* entries, AGENTS.md, the threat model and `test_skeleton.py`. That is already the post-split child 1 at difficulty "high". The doc rewrites are the clearest "same PR" add-on: reviewers have to check prose for ~10 deferred decisions as well as the code. Consider moving the 0005 *Open questions*/D3 recording into a follow-up doc bundle, or confirm explicitly at sign-off that this size is accepted.

- NEEDS-HUMAN — **The red leg depends on the exit-code numbering.** `cli.py:34-38` says the 3–7 numbering "is fixed when the first command that returns 3 to 7 lands". This brief introduces exit 7 for rejections and keeps ledger-load errors at 2 "provisional, like `export`, until #38" (line 91). The brief cites §4.3 for 7, which is fine. But the `cli.py:34-38` comment will become stale unless Do updates it. That small, needed edit isn't listed in scope, so Check could flag it either way. Name it in scope.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
