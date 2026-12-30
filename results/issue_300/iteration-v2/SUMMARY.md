# Result — issue 300 / spec-entry-format

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new `docs/design/specs/entry-format/v1.md` from `docs/design/templates/spec.md`, `status: draft`, with these properties:
  1. An independent implementation can produce the same bytes from it alone. It fixes: the encoding, line ends and the blank lines between entries; the header with the five root-name options **and the line `; autobook-store: <UUID>`** (0005 §11.1, `:2594-2598`; its form, its position and the spelling of the UUID, since every run compares it and `init --rebuild` rewrites exactly that line, `:2611`); the entry's first line (date, flag, narration, and a payee where there is one: both forms, since which text goes into payee and which into narration is #106's and stays an open question here); quoting and escaping of quotes, backslashes, line breaks and control characters; the metadata keys, their order and value types (`autobook-id`, `autobook-value-date` as a Beancount date and absent without a value date, `autobook-doc`); the postings' order, indentation, column alignment, sign and exactly two decimals. It also fixes **what is appended and what belongs to the entry**:
     - An entry's **span** is its own lines: from the first byte of its date line to the line feed that ends its last posting. This is what undo removes (0005 `:1669`, `:2400-2401`).
     - The bytes written before it are not part of the span: a line feed where the file does not end in one, and the separating blank line. So they stay when the entry is undone. How undo finds and removes the span is #39's.
     - The rule covers a file that ends without a line feed, one that ends in a line feed, one that ends in a blank line already, and one with CRLF line ends. Autobook writes LF and never changes an existing byte.
     Each of these is a choice of v1 and is listed under *Open questions* to confirm.
  2. Its *Conformance* section has at least one vector for each rule, each a complete input with the exact expected text: a plain create, a split, a value date and none, a document link, a payee and none, a text with `"`, `\`, a line break, a tab and another control character, each of the four file endings of criterion 1, and the header with its `autobook-store` line. Each vector states its inputs as data, the texts included, not only the result.
  3. Every vector is valid Beancount. Do saves each to a synthetic file with the accounts it needs, loads it with the project's reader, and pastes the result into `build-notes.md`: no load error, and the loaded entry has exactly the stated date, flag, **payee, narration**, metadata, accounts and amounts. The texts are compared character by character with the vector's input.
  3b. **The expected bytes follow the rules.** A load does not see indentation, alignment, key order or blank lines. So Do writes a small throwaway renderer from the *Requirements* section only, runs it on every vector's input, and compares the bytes with the expected text. The renderer and its output go into `build-notes.md` and not into the patch. A difference means that a rule or a vector is wrong, and is fixed in the specification.
  4. No rule contradicts 0005 §10.1, §10.2, §11.1 or §11.3. Where 0005 leaves a point open that the specification fixes, it is listed under *Open questions* as chosen for v1, to confirm. Two open design issues are listed there as not decided. **#106**: what Autobook writes into payee and narration, and what it writes when there is no merchant token. **#107**: one owned file, or one per year behind a glob include. No rule decides either: the examples follow §10.2, a narration and no payee.
  5. `docs/design/specs/README.md` lists it as v1, draft. `git status --porcelain --untracked-files=all` in the target tree shows these two files only (plain `git diff` does not list a new file), the front matter has `tracking-issue: "#300"`, and `nox -s gate` passes.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): fail — nox > * docs: failed, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/entry-format/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #300’s draft v1 byte contract for the Autobook owned-file header, created entries, and the spans undo removes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 delegates the exact bytes to a specification, and the brief gives falsifiable byte and reader checks for that contract. `docs/design/proposals/draft/0005-beancount-ledger.md:1704`, `brief.md:11` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the spec-existence assertion failed as expected. It passed after restoring the patch. `docs/design/specs/entry-format/v1.md:12` |
| C3 Change | PASS | The exact patch matches the two intended documentation files. It gives the writer and undo a shared contract and leaves the payee policy, file topology, and undo mechanism with their own issues. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:43` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the full gate on a loopback-capable host with the new spec indexed. Both frozen runs hit the untracked-link failure. The indexed docs check and independent conformance passed, while the local suite hit 118 socket denials. `gate-logs/C4-ci.log:303`, `review-scratch/nox-offline.log:4479`, `review-scratch/nox-offline.log:4506` |
| C5 Causal adequacy | PASS | The missing byte contract is supplied directly. Independent rendering reproduced the vectors, including the exact separator retained after undo and the separator needed after undoing an earlier entry. `docs/design/specs/entry-format/v1.md:256`, `review-scratch/vectors.log:23` |
| T1 Structure | PASS | The spec has the template’s sections, draft metadata for #300, and a discoverable index entry for future writer and undo implementers. `docs/design/specs/entry-format/v1.md:2`, `docs/design/templates/spec.md:27`, `docs/design/specs/README.md:21` |
| T2 Shape | PASS | The contract keeps posting amounts explicit and exact in one currency, and confines appends to the owned file. The threat-model gate found no flagged paths. `docs/design/specs/entry-format/v1.md:73`, `docs/design/specs/entry-format/v1.md:211`, `docs/design/specs/entry-format/v1.md:267`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a draft documentation change. Beancount runtime interoperability of the specified bytes was exercised under C4. `docs/design/specs/entry-format/v1.md:14`, `review-scratch/vectors.log:24` |
| T4 Contribution | N/A | The PR description and commit message are drafted after Check. The contribution audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Decide whether exact text preservation warrants raw NUL, ESC, and bidi controls in an approved entry — the review file substitutes U+FFFD, Fava’s source endpoint preserves the bytes, and Git classifies the E9 ledger as binary. `docs/design/specs/entry-format/v1.md:724`, `docs/design/specs/review-file/v1.md:1503`, `review-scratch/tool-compatibility.log:3` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the proposed v1 byte choices for #38 and #39, especially the first-line store binding and retained append separator — they determine which existing files can be opened and which bytes survive undo. `docs/design/specs/entry-format/v1.md:705` |

### Verification evidence

- The target matched the supplied patch. After stash and restore, the link scanner reported 0 broken links on the base, 1 broken link with the new spec untracked, and 0 broken links across 198 links with the spec indexed. The scanner resolves links against `git ls-files`. The two frozen failures match the untracked run. This is a gate worktree issue. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-ci.log:303`
- The local `nox -s gate` used actual cached dependencies and temporarily staged the two patch files. Formatting, lint, types, licences, spelling, and docs passed. Pytest passed 3,078 tests. The remaining 118 traces all show `PermissionError` when existing Paperless tests create an IPv4 socket. The frozen run passed all 3,196 tests on its host. The outstanding rerun needs both an indexed patch and loopback sockets. The review target’s index was restored. `tests/test_paperless.py:116`, `tests/test_paperless.py:788`, `gate-logs/C4-ci.log:277`, `review-scratch/nox-offline.log:4511`
- The independent renderer matched H1–H4, E1–E11, and A1–A7 byte for byte. Autobook’s reader with Beancount 3.2.3 loaded 34 synthetic files with exact values, including payee, narration, user metadata, and ordered postings. An altered escape still loaded but failed the exact text comparison. E10’s destinations are now 4 and 1 cent. The penultimate-entry undo case still gets a separator on the next append. `src/autobook/book/reader.py:334`, `docs/design/specs/entry-format/v1.md:594`, `review-scratch/vectors.log:23`
- The frozen bundle verifier returned 77 because the docs-only patch ships no pytest case, as the brief anticipated. The test-environment gate took its no-change path because the patch touches no dependency, test module, or testenv file. `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`

### Prior art

Merged history queried by both affected paths at the target’s upstream base `3e067b0c` returned two commits for the specifications index and none for the entry-format spec. Closed issue and PR searches by each exact path and the task slug found earlier review-file and index work. The merged PRs touching the index concern the review-file specification. The earlier review-file brief also records the same untracked-link failure mode. [Index creation](https://github.com/Ralphovi/autobook/commit/aa45ca355bf1fd9bfc29d8ff7a6f23ddba29f65c), [index update](https://github.com/Ralphovi/autobook/commit/6f60862b4b3a26b62045bb4dd0b60e438552f69f), [prior gate evidence](https://github.com/Ralphovi/autobook/issues/198)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: entry-format v1 (iteration 2)

**Result: I could not refute the specification.** One gate red and one stale sentence need a human. Neither is a defect in `v1.md`.

## Findings

- NEEDS-HUMAN [human] — **The C4 red comes from the new file being untracked, not from a broken link.** The gate reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker resolves links against `git ls-files` only (`.github/docs-check/docs_links.py:29`, "it must be a tracked file"), and in the target `docs/design/specs/entry-format/v1.md` is `??`.
  - I reproduced the red in the target (186 links, 1 broken). In a scratch copy with only `git add` of that file, the result is 198 links in 45 files, 0 broken, and `docs/tools/lint_docs.py` is OK.
  - `gate-logs/C4-ci.log` shows every other session green, tests included (3196 passed).
  - Another Do round cannot fix this: the previous round was already rebuilt for the same red. The gate has to run with the new file in the index. I did not run the full `nox -s gate` with it tracked, so one such run is still needed before accepting criterion 5.
- NEEDS-HUMAN [human] — **The architecture document still says this specification does not exist** (`docs/design/architecture/05-building-block-view.md:2273-2276`: the exact bytes "get a specification under `docs/design/specs/` when the writer is built"). After this patch that is out of date. Criterion 5 of the brief allows exactly two changed files, so the builder may not fix it here. Decide between a follow-up and widening the scope by one line. Low severity.
- Note, no action required: `docs/design/specs/entry-format/v1.md:284-285` says that where the undone entry stood at the end, "the file then ends with a blank line". That fails if the user deleted the blank line before the entry: header, E1 directly after it, undo E1, and the file ends with the last `option` line. R10's table still gives the right separator (one LF), and lines 37-39 already exclude user edits, so no byte rule or vector is affected.

## Refutation attempts that failed

- **Rules against vectors (criterion 3b).** I wrote my own renderer from *Requirements*. H1, H2, E1 to E11 and A1 to A7 all match byte for byte. For H3 and H4 I checked only that the files load, not the read or rewrite result.
- **Vectors against Beancount (criterion 3).** Loaded with Beancount 3.2.3 from PyPI, included from a main file with renamed roots. E1 to E11 load without an error, and date, flag, payee, narration, metadata, accounts and amounts equal the input. The A1 to A7, H3 and H4 files also load without an error, the CRLF ones included. H2 was only parsed on its own. I used Beancount's loader directly, not the project's reader.
- **Inputs meant to break R5.** Every code point from U+0000 to U+10FFF except surrogates in one narration, U+0000 alone and leading, 300 line breaks, 200,000 characters, leading and trailing spaces, a trailing backslash in both texts, and an empty document URL. Each loaded as one transaction without an error, with payee and narration equal to the input.
- **The two points sent back last round in the specification.** E10 now has only non-zero parts (4 and 1 cents), and the zero case is a separate two-posting vector, E11. R10's sentence on an entry appended after an undo is now limited to an undone entry at the end of the file.
- **References.** Every relative link and `#fragment` in `v1.md` resolves to an existing heading, and no reference is unused or undefined.
- **Red on the base.** `docs/design/specs/entry-format/v1.md` is absent from the base commit, as the brief states. C4-verify `unverifiable` (exit 77) is the outcome the brief expects for a docs-only patch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: entry-format specification (issue 300)

**Attacker-reachable inputs this diff touches:** the payee and narration text, which can come from an OFX `NAME`/`MEMO` written by a counterparty, and the document URL. The patch is documentation only and runs no code, but it fixes how #38 must write those texts into the ledger. Findings are therefore against the design.

**Result:** one finding, Low, for the human. I found no way for these texts to forge an entry, a posting, a metadata line or a directive.

## Findings

- NEEDS-HUMAN [human] — **Low** (my rating; the threat model's scale names no such case). `docs/design/specs/entry-format/v1.md:182` (R5), vector E9 at `:566`, open question 8 at `:724`. **Decide whether counterparty text may put raw control, line-separator and bidi characters into the ledger. The open question leaves out one measured cost.**
  - **Input and who controls it:** a payer or biller writes the memo. The built OFX reader keeps U+0000, U+001B, U+202E and U+2028 in `MEMO`. It also decodes `&#27;` to U+001B.
  - **What goes wrong:** R5 writes these characters unchanged.
    - *Not in the open question:* one such memo stops Beancount's own `bean-format` on the whole owned file. It exits 1 with an `AssertionError`. This happens for U+000B, U+001C to U+001E, U+0085, U+2028 and U+2029, because the tool uses `str.splitlines()`. Vector E9 contains two of them. The ledger still loads correctly and no booking changes.
    - *Already in the open question:* the user approves a review line showing U+FFFD while the entry gets the real character, and a terminal may act on U+001B. Amounts, accounts and dates are not affected.
  - **Concrete input:** the narration `MUSTER⟨U+2028⟩MARKT`, rendered by R4 to R8 after the H1 header, then `bean-format` on that file (Beancount 3.2.3).
  - **Choice:** keep the characters and add the `bean-format` cost to question 8, or write U+FFFD for them as Review file R11 does. The second makes the entry match what was approved, but the loaded text then differs from the statement's.

## What I checked, with no finding

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3.

- **Injection through quoted texts (R5):** every code point from U+0000 to U+02FF, plus U+2028, U+2029, U+202E, U+FEFF and a few others, was put in the payee, narration and document URL. So were 400 random mixes of quotes, backslashes, line breaks and control characters. Each file loaded as exactly one transaction with the texts unchanged and no error.
- **Large input:** a narration of 2,000,000 characters that all need escaping loaded without an error and unchanged.
- **Vectors:** E1 to E11 match my renderer byte for byte and load without an error. A1 to A7 match the R10 separator table. E8 and E9 cover the hostile text cases, not only the friendly path.
- **Money (R8):** amounts are made from integer cents, with no float. Every posting has an explicit amount and currency.
- **Forged line boundaries:** the conventions say only LF ends a line, and R5 escapes LF and CR. A memo therefore cannot fake an entry's span (R9) for undo, provided #39 follows that definition and does not use `str.splitlines()`.
- **Store line (R3):** only line 1 is read and it is compared exactly. Text elsewhere in the file cannot supply a store UUID, and any other form is refused.
- **Privacy:** the examples use synthetic data. Whether the raw memo becomes the narration is left open in #106, and this patch does not decide it.

**Not checked:** the writer, the read-back and undo are not built, so nothing could be tested end to end. I read H1 to H4 but did not run H3 or H4.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm the full gate on a loopback-capable host with the new spec indexed. Both frozen runs hit the untracked-link failure. The indexed docs check and independent conformance passed, while the local suite hit 118 socket denials. `gate-logs/C4-ci.log:303`, `review-scratch/nox-offline.log:4479`, `review-scratch/nox-offline.log:4506`
- [ ] T5 Judgment — Decide whether exact text preservation warrants raw NUL, ESC, and bidi controls in an approved entry — the review file substitutes U+FFFD, Fava’s source endpoint preserves the bytes, and Git classifies the E9 ledger as binary. `docs/design/specs/entry-format/v1.md:724`, `docs/design/specs/review-file/v1.md:1503`, `review-scratch/tool-compatibility.log:3`
- [ ] Validation — fitness-to-purpose — Approve the proposed v1 byte choices for #38 and #39, especially the first-line store binding and retained append separator — they determine which existing files can be opened and which bytes survive undo. `docs/design/specs/entry-format/v1.md:705`
- [ ] **The C4 red comes from the new file being untracked, not from a broken link.** The gate reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker resolves links against `git ls-files` only (`.github/docs-check/docs_links.py:29`, "it must be a tracked file"), and in the target `docs/design/specs/entry-format/v1.md` is `??`.
- [ ] **The architecture document still says this specification does not exist** (`docs/design/architecture/05-building-block-view.md:2273-2276`: the exact bytes "get a specification under `docs/design/specs/` when the writer is built"). After this patch that is out of date. Criterion 5 of the brief allows exactly two changed files, so the builder may not fix it here. Decide between a follow-up and widening the scope by one line. Low severity.
- [ ] **Low** (my rating; the threat model's scale names no such case). `docs/design/specs/entry-format/v1.md:182` (R5), vector E9 at `:566`, open question 8 at `:724`. **Decide whether counterparty text may put raw control, line-separator and bidi characters into the ledger. The open question leaves out one measured cost.**
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/entry-format/v1.md)
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: the docs link checker reads `git ls-files`, and the driver leaves the new specification untracked. Confirm with `git add -N docs/design/specs/entry-format/v1.md` and `engine/nox.sh gate` (exit 0 here), or in GitHub CI
- [ ] **The header rule leaves out a line that 0005 requires.** The brief fixes "the header with the five root-name options", and Scope repeats "the bytes of the header". 0005 §11.1 (`0005-beancount-ledger.md:2594-2598`) says `autobook init` also "writes the store's UUID into the owned file's header as a comment (`; autobook-store: <UUID>`)", and every run refuses a mismatch. Line 2611 has `init --rebuild` rewrite that exact line. A spec written from the brief would contradict §11.1, and criterion 4 would not catch it because it names only §10.1, §10.2 and §11.3. Revise: require the `autobook-store` line (form, position, UUID spelling), add §11.1 to criterion 4 and to the header vector.
- [ ] **Criterion 3 cannot detect the errors the spec exists to prevent.** It checks "date, flag, metadata, accounts and amounts", but not narration or payee. A wrongly escaped text can therefore load cleanly and pass. The Falsifiability line, "a vector with wrong quoting does not load", is not true in general. From my knowledge of Beancount's lexer (not run here), an unescaped backslash is silently consumed and a raw line break inside a string is accepted; only cases such as a stray `"` reliably fail. Revise: each vector states the input strings, and the loaded narration and payee must equal them exactly, including a vector with `"`, `\`, a line break and a control character.
- [ ] **A load check cannot verify "exact bytes" (criteria 1 to 3).** Key order, indentation, column alignment, two decimals, blank lines, the UUID comment and line ends mostly do not change what loads. Nothing in criteria 2 or 3 checks that a vector's expected text follows the spec's own rules, and "an independent implementation can produce the same bytes from it alone" has no stated test. Revise: add a checkable step, for example a throwaway renderer written only from the Requirements, run over every vector's input and compared byte for byte, with the output pasted into `build-notes.md` and the renderer not committed.
- [ ] **Criterion 5's command does not see the new file.** `git diff --name-only` omits untracked files, so before staging it lists only `docs/design/specs/README.md`. The "these two files only" check then fails for a correct patch, or misses stray new files. Use `git status --porcelain --untracked-files=all`, or `git diff --name-only <base>..HEAD` after the commit.
- [ ] **"#106 and #107" cannot be resolved from the brief.** #106 is glossed only as the payee/narration split (0005:4269, "Payee"). #107 is never described, and neither id appears anywhere in the target tree. Do is told to list #107 as not decided and to let no rule decide it, without knowing what it is, and a reviewer cannot check that. State #107's question in one line. The spec template also has a `tracking-issue:` field (`templates/spec.md`), and the brief names no issue number for it.
- [ ] **The boundary of an appended entry needs a decision.** The brief wants "the blank lines between entries" and a "file that does not end in a line break" vector, but puts "how the file is written" out of scope. Undo "removes exactly that entry's lines" (0005:2400-2401), and 0005:1669 says "removes exact spans". Say whether the spec fixes which added bytes (the missing LF and the separating blank line) belong to the entry's span, and so what undo leaves behind, or leaves that to #38/#39. Say too what happens with a file that already ends in a blank line or uses CRLF, since the user may edit the owned file (0005:1667-1669). Otherwise Do decides recovery behaviour unreviewed.
- [ ] C3 Change — Confirm prior-art clearance for both affected paths before adopting the draft — the two-file scope checks out, but the one-commit snapshot exposes neither merged history nor closed or rejected work. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:7`
- [ ] `docs/design/specs/README.md:21`: gate C4-ci is red, and the cause is the harness state, not the document. `docs_links.py` counts a link as good only if `git ls-files` lists its target, and `entry-format/v1.md` is untracked in the gate's worktree. Both attempts in `gate-logs/C4-ci.log:150` and `:303` show this one broken link and nothing else. With the file added to a private copy of the index (`git add`, and also `git add -N`), the same checker reports 197 links, 0 broken. `nox -s gate` has still not passed for this patch, so criterion 5 is unmet on the frozen evidence. The `docs` session also stopped before `adr_index.py`, which that log therefore never covers; I ran it separately and it reports 0 problems. A gate re-run with the file tracked settles this. Another build round on the document would not.
- [ ] `docs/design/specs/entry-format/v1.md:182` and open question 8 at `:702`: confirm that raw control and bidi characters may be booked. The review file shows U+FFFD for each of them (`src/autobook/pipeline/review_file.py:81`, `:453`), so the user approves a line that differs from the text R5 then writes to the ledger. Question 8 lists the alternatives and the U+0000 drawback, but does not say that the approved text and the booked text differ. The brief asked for this to be listed as a choice to confirm, so it is a decision for sign-off and not a builder error.
- [ ] **Low** (my placement: no booking, amount or account changes, and the scale has no entry for it). `docs/design/specs/entry-format/v1.md:182-184` (R5), confirmed as a choice in Open question 8, `:702`. **Input:** a memo or payee, written by anyone who pays or bills the user. **What goes wrong:** R5 requires every control and format character except the seven escaped ones to go into the ledger raw: U+0000, ESC and the bidi controls included. The review file shows the same characters as U+FFFD (`src/autobook/pipeline/review_file.py:78-82`), so the user sees `�` and approves, and the live character is written.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail; passed: C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-ci (fail), C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm the full gate on a loopback-capable host with the new spec indexed. Both frozen runs hit the untracked-link failure. The indexed docs check and independent conformance passed, while the local suite hit 118 socket denials. `gate-logs/C4-ci.log:303`, `review-scratch/nox-offline.log:4479`, `review-scratch/nox-offline.log:4506`; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
