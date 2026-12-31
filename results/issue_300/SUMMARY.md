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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/README.md docs/design/architecture/05-building-block-view.md docs/design/specs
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

Review the draft v1 byte contract for Autobook’s owned-file header, created entries, append separators, and undo spans.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Issue #300 has a falsifiable byte contract for the writer and undo, with exact-text and byte-level conformance criteria. `docs/design/specs/entry-format/v1.md:7`, `docs/design/specs/entry-format/v1.md:318` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the required spec path was absent and the existence check exited 1. After stash pop the same check exited 0. `docs/design/specs/entry-format/v1.md:12` |
| C3 Change | PASS | The four affected paths cover the draft and the three authorized references to it. The draft keeps #106, #107, bookmarks, recovery, and edited-entry undo outside the byte contract. `docs/design/specs/entry-format/v1.md:41`, `docs/design/specs/README.md:21`, `docs/design/README.md:29`, `docs/design/architecture/05-building-block-view.md:2276` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm a full green gate with the spec tracked on a host with dependencies and loopback access. Both frozen runs passed 3,196 tests and failed at the three links to the untracked spec. The independent index check resolved all 200 links, and the local full run lacked offline dependencies, and a separate loopback probe was denied. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:279`, `gate-logs/C4-ci.log:305` |
| C5 Causal adequacy | PASS | A separately derived renderer matched the byte expectations, including both undo positions and mixed line endings. That gives #38 and #39 one contract for where a rendered entry starts and ends. `docs/design/specs/entry-format/v1.md:259`, `docs/design/specs/entry-format/v1.md:276`, `docs/design/specs/entry-format/v1.md:730` |
| T1 Structure | PASS | The draft follows the specification template, links its requirements to proposal 0005, and maps each rule to conformance vectors. `docs/design/templates/spec.md:27`, `docs/design/specs/entry-format/v1.md:330`, `docs/design/specs/entry-format/v1.md:815` |
| T2 Shape | PASS | The threat-model gate found no security-relevant path touched. The affected-path comparison showed four Markdown files, and the posting contract retains statement currency, explicit amounts, and exact sums in integer cents. `gate-logs/T2-threat-model.log:10`, `docs/design/specs/entry-format/v1.md:77`, `docs/design/specs/entry-format/v1.md:214` |
| T3 Runtime | PASS | Autobook’s reader with Beancount 3.2.3 loaded all 38 synthetic ledger cases and preserved the expected transaction fields, including exact quoted text and zero amounts. `src/autobook/book/reader.py:334`, `docs/design/specs/entry-format/v1.md:324`, `docs/design/specs/entry-format/v1.md:567`, `docs/design/specs/entry-format/v1.md:632` |
| T4 Contribution | N/A | Publication artifacts are drafted after Check. The contribution gate deferred its substantive audit to the publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by all four affected paths so an earlier merged or rejected contract is accounted for. The brief records the existing spec inventory, and the local path query reached only the synthetic base commit, with no remote or closed-work evidence in the bundle. `brief.md:24`, `docs/design/specs/README.md:20` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the draft byte choices as the contract for #38 and #39, especially the first-line store binding and retained undo separators. Resolve the raw-control policy with #106 before #38, since E9 loaded unchanged but the Beancount 3.2.3 formatter raised an assertion. `docs/design/specs/entry-format/v1.md:758`, `docs/design/specs/entry-format/v1.md:784` |

- The independent conformance run matched 28 byte or store-read cases. An extra posting space left the parsed transaction identical but broke byte equality. Removing an escape backslash left a clean load but changed the document string. `docs/design/specs/entry-format/v1.md:320`, `docs/design/specs/entry-format/v1.md:447`, `docs/design/specs/entry-format/v1.md:586`
- The local docs lint, six checker tests, spelling check, and ADR index passed. The link checker showed 185 links and zero broken on the base, three broken in the restored working tree, and 200 links with zero broken when the new file was included in a separate index for diagnosis. The frozen gate also passed formatting, lint, types, licences, and spelling in both attempts. `noxfile.py:123`, `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:156`, `gate-logs/C4-ci.log:311`
- The bundled pytest verification reported exit 77 as expected for this docs-only patch. The test-environment gate took its no-change path because no dependency, test module, or testenv file changed. `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: entry-format v1 (iteration 5)

**No NEEDS-HUMAN findings.** I tried to refute the evidence, the byte rules and the
iteration-4 corrections, and could not. `v1.md` below is
`docs/design/specs/entry-format/v1.md`.

## Evidence

- **The docs gate red is not a defect of the patch.** `gate-logs/C4-ci.log` shows three
  broken links (`docs/design/README.md:29`,
  `docs/design/architecture/05-building-block-view.md:2276`,
  `docs/design/specs/README.md:21`), all to the new `v1.md`. `docs_links.py` only knows
  tracked files (`.github/docs-check/docs_links.py`, `main`, `git ls-files`), and the
  harness leaves the new file untracked. In a scratch copy with the file added to the
  index: "200 relative links in 45 Markdown files, 0 broken", and `lint_docs` OK. The
  other sessions in the log succeeded. This is the harness fault already ruled on in the
  iteration-4 carry-forward. I did not rerun the full `nox -s gate`.
- **Criterion 3b reproduced independently.** I wrote my own renderer from R1 to R10
  (`v1.md:86-306`). Its bytes equal the expected text for H1, H2, E1 to E11 and A1 to A7.
  My line-1 reader and rewriter agree with H3 and H4, and taking out the span gives S1
  and S2.
- **Criterion 3 reproduced with Beancount 3.2.3.** Through a main file with renamed roots
  and an `include`, E1 to E11 each load without an error, with exactly the stated date,
  flag, payee, narration, metadata, accounts, amounts and currencies. The files of A1 to
  A7, S1, S2 and H4 load without an error, as do the two H3 files built from H. I did
  not load H2 with a main file that uses the default roots.

## Attempts on the fix

- **R5, escapes** (`v1.md:165-195`): tried every C0 and C1 control, U+007F, U+2028,
  U+2029, U+FEFF, U+FFFF and an astral character, a narration of 200,000 characters and
  one of 100 line breaks. The control and special characters round-trip exactly, and the
  two long texts load without an error. A backslash before `x`, `0`, `"` or `\` gives
  that character, and only one before a raw LF is an error, as stated.
- **R9, the corrected span** (`v1.md:259-274`): an indented metadata line below the last
  posting is read as metadata of that posting. Left behind alone or after a blank line it
  is a load error, and directly under another entry it joins that entry. All three
  statements in the text hold.
- **R10** (`v1.md:276-303`): the four file endings, a line of spaces only, a batch of two,
  and an undo in the middle or at the end of the file agree with the table. The sentence
  about appending after an undo is now limited to an entry at the end of the file.
- **E11, the corrected sentence** (`v1.md:632-637`): agrees with 0005 §12
  (`docs/design/proposals/draft/0005-beancount-ledger.md:3007`),
  `src/autobook/pipeline/review_parser.py:528-540` and
  `src/autobook/pipeline/rules.py:778-787`: a part is never zero, while a 0.00 line may be
  split into parts of opposite sign.
- **Open question 8, `bean-format`** (`v1.md:784-798`): measured over the control
  characters, it fails on exactly U+000B, U+001C to U+001E, U+0085, U+2028 and U+2029.
  The list is complete.
- **Contradictions with 0005 §10.1, §10.2, §10.5, §11.1 and §11.3**: found none. #106 and
  #107 are listed as not decided, and no rule decides them.
- **The two extra files**: both edits only replace the statement that the specification
  does not exist yet, as the human allowed.

## The verdict

- `C4-verify` is "unverifiable" because the patch ships no test. The brief expects that
  for a docs-only change, so it is neither support nor a refutation.
- What stays open is recorded and settled for this draft: raw control characters (open
  question 8) and undo of an edited entry (#39). I do not raise them again.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in running code, because the patch changes four Markdown files only. The new specification does fix how #38 must write two untrusted texts into the ledger: counterparty text (payee and narration, from the OFX `NAME`/`MEMO`) and the document URL (`autobook-doc`). I reviewed those rules as if they were built.

## Findings

No findings.

## What I checked

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3 on Python 3.14, using synthetic data only.

- **Memo text forging an entry, a posting or metadata** (`docs/design/specs/entry-format/v1.md:165`, R5). The seven escapes contain it. In every case below there was no load error, no extra or missing entry, and narration, `autobook-doc` and `autobook-id` came back exactly as given:
  - every Unicode scalar value;
  - 60,000 random strings made mostly of backslashes, quotes, line breaks and control characters;
  - texts of up to 1,000,000 characters, and one of 5,000 line breaks;
  - a text ending in a backslash;
  - the memo `x"\n2026-01-01 * "forged"\n  Assets:A 1 EUR\n  Expenses:B -1 EUR\n; `, with real line breaks.
- **The hostile case has a vector.** E8 covers quotes, backslashes, line breaks and a trailing backslash; E9 covers the unescaped control characters. My renderer gave the stated bytes for E1 to E11, and each entry loaded with the stated texts.
- **Money** (R7, R8). Amounts are rendered from integer cents with no float, every posting has an explicit amount and currency, and the currency is taken from the statement, not assumed.
- **Writes outside the entry** (R3, R10; read, not run). Appending changes no existing byte. `init --rebuild` changes only the 36 UUID characters. A line 1 in any other form is refused (exit 2), so the one-store check fails closed.
- **Undo** (`docs/design/specs/entry-format/v1.md:263`, R9; read, not run). The span is limited to an entry the user has not edited. Edited entries are left to #39, with the orphaned-line hazard stated.
- **Privacy.** The examples use synthetic names, accounts and URLs. I saw no IBAN, credential or real memo.

## Known and already settled, not raised

- **Raw control and bidi characters** (`docs/design/specs/entry-format/v1.md:784`, open question 8). The review file shows U+FFFD where the ledger gets the character itself, and a terminal may act on U+001B. The sign-off in `brief.md` keeps this for the draft and has it settled with #106 before #38 is built. The specification states these costs.
- **The red docs gate.** `gate-logs/C4-ci.log` fails only on three links to the new file. The sign-off attributes this to a harness fault (added files are untracked). It has no security bearing.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Confirm a full green gate with the spec tracked on a host with dependencies and loopback access. Both frozen runs passed 3,196 tests and failed at the three links to the untracked spec. The independent index check resolved all 200 links, and the local full run lacked offline dependencies, and a separate loopback probe was denied. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:279`, `gate-logs/C4-ci.log:305`
- [x] T5 Judgment — Confirm prior art by all four affected paths so an earlier merged or rejected contract is accounted for. The brief records the existing spec inventory, and the local path query reached only the synthetic base commit, with no remote or closed-work evidence in the bundle. `brief.md:24`, `docs/design/specs/README.md:20`
- [x] Validation — fitness-to-purpose — Confirm the draft byte choices as the contract for #38 and #39, especially the first-line store binding and retained undo separators. Resolve the raw-control policy with #106 before #38, since E9 loaded unchanged but the Beancount 3.2.3 formatter raised an assertion. `docs/design/specs/entry-format/v1.md:758`, `docs/design/specs/entry-format/v1.md:784`
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/README.md docs/design/architecture/05-building-block-view.md docs/design/specs
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [x] external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds (eduralph/pdca-harness#1119), so C4-ci reports three false broken links, all to docs/design/specs/entry-format/v1.md. With the file tracked, the full nox -s gate passes; evidence and commands are in build-notes.md section 2.
- [x] **The header rule leaves out a line that 0005 requires.** The brief fixes "the header with the five root-name options", and Scope repeats "the bytes of the header". 0005 §11.1 (`0005-beancount-ledger.md:2594-2598`) says `autobook init` also "writes the store's UUID into the owned file's header as a comment (`; autobook-store: <UUID>`)", and every run refuses a mismatch. Line 2611 has `init --rebuild` rewrite that exact line. A spec written from the brief would contradict §11.1, and criterion 4 would not catch it because it names only §10.1, §10.2 and §11.3. Revise: require the `autobook-store` line (form, position, UUID spelling), add §11.1 to criterion 4 and to the header vector.
- [x] **Criterion 3 cannot detect the errors the spec exists to prevent.** It checks "date, flag, metadata, accounts and amounts", but not narration or payee. A wrongly escaped text can therefore load cleanly and pass. The Falsifiability line, "a vector with wrong quoting does not load", is not true in general. From my knowledge of Beancount's lexer (not run here), an unescaped backslash is silently consumed and a raw line break inside a string is accepted; only cases such as a stray `"` reliably fail. Revise: each vector states the input strings, and the loaded narration and payee must equal them exactly, including a vector with `"`, `\`, a line break and a control character.
- [x] **A load check cannot verify "exact bytes" (criteria 1 to 3).** Key order, indentation, column alignment, two decimals, blank lines, the UUID comment and line ends mostly do not change what loads. Nothing in criteria 2 or 3 checks that a vector's expected text follows the spec's own rules, and "an independent implementation can produce the same bytes from it alone" has no stated test. Revise: add a checkable step, for example a throwaway renderer written only from the Requirements, run over every vector's input and compared byte for byte, with the output pasted into `build-notes.md` and the renderer not committed.
- [x] **Criterion 5's command does not see the new file.** `git diff --name-only` omits untracked files, so before staging it lists only `docs/design/specs/README.md`. The "these two files only" check then fails for a correct patch, or misses stray new files. Use `git status --porcelain --untracked-files=all`, or `git diff --name-only <base>..HEAD` after the commit.
- [x] **"#106 and #107" cannot be resolved from the brief.** #106 is glossed only as the payee/narration split (0005:4269, "Payee"). #107 is never described, and neither id appears anywhere in the target tree. Do is told to list #107 as not decided and to let no rule decide it, without knowing what it is, and a reviewer cannot check that. State #107's question in one line. The spec template also has a `tracking-issue:` field (`templates/spec.md`), and the brief names no issue number for it.
- [x] **The boundary of an appended entry needs a decision.** The brief wants "the blank lines between entries" and a "file that does not end in a line break" vector, but puts "how the file is written" out of scope. Undo "removes exactly that entry's lines" (0005:2400-2401), and 0005:1669 says "removes exact spans". Say whether the spec fixes which added bytes (the missing LF and the separating blank line) belong to the entry's span, and so what undo leaves behind, or leaves that to #38/#39. Say too what happens with a file that already ends in a blank line or uses CRLF, since the user may edit the owned file (0005:1667-1669). Otherwise Do decides recovery behaviour unreviewed.
- [x] C3 Change — Confirm prior-art clearance for both affected paths before adopting the draft — the two-file scope checks out, but the one-commit snapshot exposes neither merged history nor closed or rejected work. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:7`
- [x] `docs/design/specs/README.md:21`: gate C4-ci is red, and the cause is the harness state, not the document. `docs_links.py` counts a link as good only if `git ls-files` lists its target, and `entry-format/v1.md` is untracked in the gate's worktree. Both attempts in `gate-logs/C4-ci.log:150` and `:303` show this one broken link and nothing else. With the file added to a private copy of the index (`git add`, and also `git add -N`), the same checker reports 197 links, 0 broken. `nox -s gate` has still not passed for this patch, so criterion 5 is unmet on the frozen evidence. The `docs` session also stopped before `adr_index.py`, which that log therefore never covers; I ran it separately and it reports 0 problems. A gate re-run with the file tracked settles this. Another build round on the document would not.
- [x] `docs/design/specs/entry-format/v1.md:182` and open question 8 at `:702`: confirm that raw control and bidi characters may be booked. The review file shows U+FFFD for each of them (`src/autobook/pipeline/review_file.py:81`, `:453`), so the user approves a line that differs from the text R5 then writes to the ledger. Question 8 lists the alternatives and the U+0000 drawback, but does not say that the approved text and the booked text differ. The brief asked for this to be listed as a choice to confirm, so it is a decision for sign-off and not a builder error.
- [x] **Low** (my placement: no booking, amount or account changes, and the scale has no entry for it). `docs/design/specs/entry-format/v1.md:182-184` (R5), confirmed as a choice in Open question 8, `:702`. **Input:** a memo or payee, written by anyone who pays or bills the user. **What goes wrong:** R5 requires every control and format character except the seven escaped ones to go into the ledger raw: U+0000, ESC and the bidi controls included. The review file shows the same characters as U+FFFD (`src/autobook/pipeline/review_file.py:78-82`), so the user sees `�` and approves, and the live character is written.
- [x] T5 Judgment — Decide whether exact text preservation warrants raw NUL, ESC, and bidi controls in an approved entry — the review file substitutes U+FFFD, Fava’s source endpoint preserves the bytes, and Git classifies the E9 ledger as binary. `docs/design/specs/entry-format/v1.md:724`, `docs/design/specs/review-file/v1.md:1503`, `review-scratch/tool-compatibility.log:3`
- [x] **The C4 red comes from the new file being untracked, not from a broken link.** The gate reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker resolves links against `git ls-files` only (`.github/docs-check/docs_links.py:29`, "it must be a tracked file"), and in the target `docs/design/specs/entry-format/v1.md` is `??`.
- [x] **The architecture document still says this specification does not exist** (`docs/design/architecture/05-building-block-view.md:2273-2276`: the exact bytes "get a specification under `docs/design/specs/` when the writer is built"). After this patch that is out of date. Criterion 5 of the brief allows exactly two changed files, so the builder may not fix it here. Decide between a follow-up and widening the scope by one line. Low severity.
- [x] **Low** (my rating; the threat model's scale names no such case). `docs/design/specs/entry-format/v1.md:182` (R5), vector E9 at `:566`, open question 8 at `:724`. **Decide whether counterparty text may put raw control, line-separator and bidi characters into the ledger. The open question leaves out one measured cost.**
- [x] external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: the docs link checker reads `git ls-files`, and the driver leaves the new specification untracked. Confirm with `git add -N docs/design/specs/entry-format/v1.md` and `engine/nox.sh gate` (exit 0 here), or in GitHub CI
- [x] T5 Judgment — Confirm the prior-art search covered merged and closed or rejected work for both affected paths — the supplied target has one snapshot commit and no remote, so its path history establishes only that the versioned spec was absent from the base. `brief.md:24`, `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:12`
- [x] The gating `C4-ci` failure comes from how the gate is run, not from the patch, so another rebuild will not clear it. The only failing step is `docs/design/specs/README.md:21: broken link: entry-format/v1.md` (`gate-logs/C4-ci.log`, both attempts). `.github/docs-check/docs_links.py:291` takes its file list from `git ls-files`, and the gate runs with the new file still untracked. I added the two files to a private index and ran the same script on the same bytes: `198 relative links in 45 Markdown files, 0 broken`, exit 0. `docs/tools/lint_docs.py` is OK too. Every other session in the frozen log passed, with 3196 tests. Rounds 1 and 2 were sent back at least partly for this same red. Decide whether to accept on this evidence, or have the harness stage new files (`git add -N` is enough) and re-run the gate. `check-gates.json` "overall: fail" is therefore not evidence against the document.
- [x] **Low (nearest fit; the scale has no entry for narration text)**, `docs/design/specs/entry-format/v1.md:182`: R5 writes every control character outside its seven escapes, and every bidi control, raw into the ledger. **Input:** the memo, controlled by anyone who pays or bills the user. **What goes wrong:** the review file shows U+FFFD for such a character (`docs/design/specs/review-file/v1.md`, R11), so the user approves a line that differs from the narration written. The threat model puts "a review file that shows something other than what is written" in scope. The raw character can also reorder the displayed line in an editor (U+202E) or be acted on by a terminal (U+001B). **Shown by:** the spec's own vector E9, with narration `A\u0000B\u001bC…F\u202eG`, which loads without an error with those characters intact. Account, amount, currency and date are unaffected, and no entry can be forged this way. The spec discloses this as open question 8 (`v1.md:725`) and names the alternatives: replace the characters as the review file does, or queue the row. It is a design choice to confirm before #38 is built, not a builder defect. If an earlier round already deferred this point, treat it as the same item.

## 7. Proven / not proven
- Proven by which oracle: gates overall = fail; passed: C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-ci (fail), C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Record on #106 and #38 that raw control characters (entry-format open question 8) must be settled before #38 is built.
