Bash was unavailable in this run (every command failed with `apply-seccomp: … Permission denied`). This review was done with Read, Grep and Glob only.

# Plan advisory — plan-reviewer (issue #198, re-plan iteration 6)

The 0005 citations in the brief match the target source exactly: `:1128-1136`, `:1225-1228`, `:1229-1247`, `:1248-1262`, `:1454-1468`, `:3271-3276`. So do `docs/design/README.md:23-28`, `adr/0004-proposal-and-spec-process.md:51` and `docs_links.py:291`. `docs/design/specs/` does not exist in the target, so the red-on-main greps are real. The findings below are the parts that do not hold up.

- NEEDS-HUMAN — **Point A's claim that "0005 offers `m` per candidate" goes beyond what the source says, and the brief then settles the question instead of recording it.**
  - §8.2 grants the exception for the whole row: "An `m` under a row that is not orphaned aborts the parse — except under … a row §7 offers a candidate as its match because the candidate moves more than one currency … where the user's choice of a candidate is that row's match decision" (target `0005:1454-1462`).
  - §12 reads the same way: "`m` on a candidate line under … a §7 FX confirmation" (`0005:2626-2629`).
  - The brief glosses §7 `:1229-1234` as the gate "applied to the entry". It leaves out the row half of that sentence: "applied both to the matched entry's postings **and to the postings the row's rule or classifier proposes** … if either would hold the row back".
  - Read plainly, the source supports v5's row-level `full` at least as well as the per-candidate reading. The brief's own rule is "Where a source and this brief conflict, the source wins and the spec records the conflict as an open question". Yet A rewrites OQ 23 to state the per-candidate reading as settled.
  - The decision is binding, so the human should know at sign-off that it is an interpretation of an ambiguous source and not something 0005 says. Suggestion: OQ 23 keeps both readings, citing §8.2 and §12 by anchor.
  - A also adds an offer value (`fx_confirmation`) and a record member (`fx_offered`) to the contract #32 and #194 will build against. That is a contract change resting on this reading.

- NEEDS-HUMAN — **Point A's new fixture entry is not a valid Beancount transaction as described.**
  - "−12,00 EUR from `Aktiva:Bank:Haushaltskonto`, +10,20 GBP to `Aktiva:Bank:Pfundkonto`" has two postings in two currencies with no price. Beancount will not load it.
  - 0005 itself says such an entry balances "with a price, or through currency trading accounts" (`0005:1215-1217`).
  - The brief does not say which one to use, so Do will pick one. That choice changes what the review shows: §7 says the review shows "**every** movement of the entry (each account, amount and currency)" (`0005:1219-1221`). So the choice also changes the case's expected line and its `(split)` rendering.
  - Pin it in the brief, for example `@@ 12,00 EUR`, or name the trading-account postings.

- NEEDS-HUMAN — **Criterion (8)'s anchor-check command cannot run as written.**
  - The brief says to run `python3 -I results/issue_198/check-0005-anchors.py …` "from the target root". It also says the script "lives in the autobook-pdca bundle".
  - No `results/**/check-0005-anchors.py` exists under the target (Glob: no match), so from the target root the command fails with file-not-found. That is a red that is really environmental.
  - The same applies to the starting text `results/issue_198/iteration-v5/patch.diff`. Do must `git apply` it, but the path is not resolvable from the target or from `sources/`.
  - Give both paths as absolute bundle paths, or say how Do reaches them.

- NEEDS-HUMAN — **The re-plan's grounding cannot be checked from the plan inputs.**
  - Every point A–D rests on `v5:N` citations. One example is B's contradiction between `v5:662-665` and `v5:670-689`, which is the whole reason for B.
  - v5's `v1.md` is not in `sources/`. Only v3's draft is (`sources/v1-draft-iteration-v3.md`).
  - So no plan-time reviewer can confirm that B's contradiction exists, that C's E2 text is at `v5:818-826`, or that "every fix rounds 1–5 made holds".
  - Copy v5's `v1.md` into `sources/` so the next Plan review can falsify these claims.

- NEEDS-HUMAN — **The base is a stack that includes #186, but no dependency on it is declared.**
  - The *Ordering note* says the patch is "Built on `eb0a431` (#186 folded onto `67232fc`)". It also says the anchor check "runs against the folded 0005", and the only anchor result reported ("11 fragments, 0 unresolved") is against `eb0a431`.
  - The *Repo + branch target* is `main`, and the brief has no `Depends on` / `Stacks on` line for #186. No `dependency-state.json` is present to show #186's state.
  - If #186 lands changed, or not at all, criterion (8) has never been checked against the 0005 the PR actually merges onto.
  - Either declare #186 as a stack prerequisite, or also run the anchor check against `67232fc`'s 0005.

- NEEDS-HUMAN — **Scope: "plus the edits they force" has no limit a reviewer can check.**
  - The rule is that every other v5 line stays byte-identical, plus A–D's edits and "the edits they force".
  - Nothing defines "forced". The `v5:<line> → v1.md:<line>` mapping in `build-notes.md` shows *what* changed, not *why* it had to.
  - Rounds 1–5 each found that "one local fix moved another rule" (brief, *Difficulty*). This open clause is exactly where a drive-by rewrite would get in.
  - Suggestion: each forced edit in build-notes names the A–D point and the specific cross-reference that forced it. A reviewer then treats any changed region without that link as out of scope.

I attempted to fault point C (the E2 `c5d6e7` history) and could not:
- §7 lets a gate-held transfer "still resolve by matching … the entry Autobook created for its first side" (`0005:1133-1135`).
- The first side being applied before a second-currency statement was admitted is consistent with the gate being re-run only for unapplied rows (`0005:1149-1157`, `:1239-1244`).

I also could not fault points D and E or criteria (1)–(7). They are concrete, and (2), (6) and (8) are grep- or command-checkable.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
