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

Review #300’s draft v1 byte contract for the owned Beancount file header, created entries, and the spans that undo removes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable byte and reader contract for #38 and #39, and the draft leaves payee and narration selection and file topology to #106 and #107. `docs/design/specs/entry-format/v1.md:27`, `docs/design/specs/entry-format/v1.md:744` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the brief’s file-existence assertion exited 1. Restoring the patch returned it to exit 0. `brief.md:16`, `docs/design/specs/README.md:21` |
| C3 Change | PASS | The two-file patch supplies the indexed, tracker-linked draft needed by the writer and undo. I reverse-checked the restored target against the supplied diff. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:4` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm a full green `nox -s gate` on a loopback-capable host with the spec indexed — both frozen runs rejected the untracked link, indexing it made docs and spelling pass, and the local full run lacked offline dependencies while a separate socket probe was denied. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-ci.log:303` |
| C5 Causal adequacy | PASS | The missing contract is now sufficient to derive the examples independently. All 26 matched byte for byte and loaded through the project reader, and removing the first or last span from a batch preserved the specified append behavior. `docs/design/specs/entry-format/v1.md:256`, `docs/design/specs/entry-format/v1.md:267`, `docs/design/specs/entry-format/v1.md:307` |
| T1 Structure | PASS | The draft follows the versioned spec template and sits in the domain index where downstream implementers can find it. `docs/design/templates/spec.md:42`, `docs/design/specs/README.md:21` |
| T2 Shape | PASS | The changed documentation follows the proposal’s explicit, balanced integer-cent postings and append-only contract. The threat-model gate found no security-relevant path touched. `docs/design/specs/entry-format/v1.md:77`, `docs/design/specs/entry-format/v1.md:225`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | The patch specifies future writer and undo behavior. The test-environment gate found no dependency, test module, or testenv change to collect. `docs/design/specs/entry-format/v1.md:24`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check by design, and the gate performs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the prior-art search covered merged and closed or rejected work for both affected paths — the supplied target has one snapshot commit and no remote, so its path history establishes only that the versioned spec was absent from the base. `brief.md:24`, `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:12` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the byte contract for #38 and #39, particularly verbatim control characters — E9 round-tripped exactly through Beancount 3.2.3, but `bean-format` exited 1 on it and exited 0 on E1, and the saved review can display replacement glyphs for characters the ledger retains. `docs/design/specs/entry-format/v1.md:567`, `docs/design/specs/entry-format/v1.md:725` |

### Verification evidence

- The frozen full gate recorded 3,196 passing tests and 15 deselected on each attempt. Its reported failure was the docs link check. I reproduced 1 broken link across 44 Markdown files with the delivered index. With an intent-to-add entry for the spec, the docs session found 0 broken links across 45 Markdown files, all six checker tests passed, the ADR index passed, and the spelling session passed. I restored the original index afterward. `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-ci.log:277`, `gate-logs/C4-ci.log:303`, `.github/docs-check/docs_links.py:291`
- The frozen pytest reproduction wrapper exited 77 because the patch ships no test, as expected for this documentation brief. The independent evidence is the stashed file-existence check and the scratch renderer and Beancount reader run. The latter exercised the header, store-line cases, exact entry bytes and fields, and append cases with the generated bytes in an included ledger. `gate-logs/C4-verify.log:10`, `docs/design/specs/entry-format/v1.md:307`, `src/autobook/book/reader.py:334`
- To settle the full-gate result, run `git add -N docs/design/specs/entry-format/v1.md` followed by `nox -s gate` in a patched checkout with dependency installation and loopback sockets available. The local offline run passed docs and spelling, and failed dependency installation for the formatting, lint, types, test, and licence sessions. The frozen runs exercised those sessions successfully with the spec link still failing. `noxfile.py:158`, `gate-logs/C4-ci.log:154`, `gate-logs/C4-ci.log:307`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: entry-format v1 (round 3)

**Result: not refuted.** I found no input that breaks the specification, and no implementation defect to send back to Do. One item needs a human: the gating row is red for a reason the patch cannot fix.

## For the human

- NEEDS-HUMAN [human] — The gating `C4-ci` failure comes from how the gate is run, not from the patch, so another rebuild will not clear it. The only failing step is `docs/design/specs/README.md:21: broken link: entry-format/v1.md` (`gate-logs/C4-ci.log`, both attempts). `.github/docs-check/docs_links.py:291` takes its file list from `git ls-files`, and the gate runs with the new file still untracked. I added the two files to a private index and ran the same script on the same bytes: `198 relative links in 45 Markdown files, 0 broken`, exit 0. `docs/tools/lint_docs.py` is OK too. Every other session in the frozen log passed, with 3196 tests. Rounds 1 and 2 were sent back at least partly for this same red. Decide whether to accept on this evidence, or have the harness stage new files (`git add -N` is enough) and re-run the gate. `check-gates.json` "overall: fail" is therefore not evidence against the document.

## Attempts to refute that failed

- **Criterion 3b, the bytes follow the rules** (`docs/design/specs/entry-format/v1.md:84-295`). I wrote my own renderer from the *Requirements* section, without the builder's notes. It matched every vector byte for byte: H1, H2, H3 (all five cases), H4, E1 to E11 and A1 to A7.
- **Criterion 3, valid Beancount** (`v1.md:313-317`). With Beancount 3.2.3 I loaded every E vector after H1, and every H and A file before and after appending, both alone and through an `include`. There was no load error, apart from the missing `open` directives expected when a file is loaded alone. Date, flag, payee, narration, metadata, accounts, amounts and currencies all equalled the input. The project's own reader also loaded E1 to E11, H1, H2 and a CR LF file with no error, and `owned_file_problems` (`src/autobook/book/reader.py:707`) reported nothing.
- **Escaping** (`v1.md:163-190`). I looked for a character that R5 loses or changes. Each code point below U+3000 was tried alone, between letters, and doubled before a final backslash, in payee, narration and URL. All other scalar values were tried in blocks as narration and URL, along with texts of up to 2 million characters. Every one came back unchanged. The claim that a backslash before any other character gives that character also held for the five I tried.
- **Amounts** (`v1.md:225-236`). Tried 1, 99, 100 and ±2^63 cents, with signs. All loaded exactly.
- **Separator and undo** (`v1.md:267-292`). I checked by reasoning a file ending in a bare CR, bytes after the undone entry, and undoing E1 alone in A7, which was round 1's failing case. The rewritten paragraph now agrees with the table in each.
- **The `bean-format` claim** (`v1.md:731-733`). I ran it over U+0000 to U+00FF plus U+2028, U+2029, U+202E and U+FEFF. It fails on exactly the characters listed.
- **Round 1's zero-part finding** (`v1.md:588-625`). Fixed: E10 now has non-zero parts, and zero appears only in the two-posting E11. That agrees with 0005 §12, where split parts are non-zero.
- **Contradictions with 0005** §10.1, §10.2, §11.1 and §11.3. None found. #106 and #107 are left undecided as the brief asks, and all section anchors resolve. `git status` shows only the two expected files.

## Limits of this check

- This is a new document, so there is no red→green test. Red on the base is only that the file does not exist, and `C4-verify` is UNVERIFIABLE, as the brief expects.
- I did not re-run the full `nox -s gate`. I re-ran its two docs scripts and rely on the frozen log for the rest.
- Open question 8 (`v1.md:725-733`) is a real choice to confirm at sign-off: control characters, U+0000 included, go into the ledger unescaped, while the review file shows U+FFFD in their place. The document says so itself, so I do not count it as a defect.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** none in running code (docs only). As the contract the writer (#38) and undo (#39) will be built to, it governs one untrusted input, **counterparty text** (OFX `NAME`/`MEMO`), which may reach an entry's payee or narration (which text goes where is open, #106). The document URL and the root names are quoted by the same rule.

## Findings

- NEEDS-HUMAN [human] — **Low (nearest fit; the scale has no entry for narration text)**, `docs/design/specs/entry-format/v1.md:182`: R5 writes every control character outside its seven escapes, and every bidi control, raw into the ledger. **Input:** the memo, controlled by anyone who pays or bills the user. **What goes wrong:** the review file shows U+FFFD for such a character (`docs/design/specs/review-file/v1.md`, R11), so the user approves a line that differs from the narration written. The threat model puts "a review file that shows something other than what is written" in scope. The raw character can also reorder the displayed line in an editor (U+202E) or be acted on by a terminal (U+001B). **Shown by:** the spec's own vector E9, with narration `A\u0000B\u001bC…F\u202eG`, which loads without an error with those characters intact. Account, amount, currency and date are unaffected, and no entry can be forged this way. The spec discloses this as open question 8 (`v1.md:725`) and names the alternatives: replace the characters as the review file does, or queue the row. It is a design choice to confirm before #38 is built, not a builder defect. If an earlier round already deferred this point, treat it as the same item.

No other finding.

## What was checked

I wrote a renderer from R4 to R8 and loaded its output with Beancount 3.2.3, installed in a scratch environment. All data was synthetic.

- **Vectors E1 to E11:** the rendered bytes equal the stated bytes. Each loads as one transaction with no error, and with the input's payee, narration, ID, document URL, accounts and amounts.
- **Breaking out of the quoted text (R5):** no attempt succeeded. Each narration loaded back exactly, as one transaction, with no extra directive. Tried:
  - a quote followed by a complete forged entry with its own `autobook-id`, separated by LF, CR, U+0085 or U+2028;
  - a backslash before the closing quote, and one or three trailing backslashes;
  - NUL at the start, at the end and before a quote;
  - injected `include` and `plugin` lines.
- **Control characters:** each of U+0000 to U+001F and U+007F to U+009F, in payee and narration, loads back as itself.
- **Size:** a narration of 1,000,000 characters and one of 198,000 escaped characters both load correctly.
- **Span and undo (R9, R10), by reading:** a line ends at LF only (`v1.md:60`), and R5 leaves no raw LF in a text. A memo therefore cannot add a line to a span or move its end. #39 must split on LF only, not on Unicode line breaks.
- **Money (R8), by reading:** the text is made from integer cents with no float, and every posting has an explicit amount and currency.
- **Store line (R3), by reading:** it is read from line 1 only and compared exactly; any other form is refused. Memo text cannot reach line 1, because entries are only appended.
- **Privacy, by reading:** the vectors use synthetic names and `paperless.example`. No IBAN or credential appears.
- **Test coverage of the hostile case:** E8 and E9 cover escaping and raw control characters, and require the loaded text to equal the input. That is enough for a specification.

Not executed: vectors H1 to H4 and A1 to A7, which I only read. The failing `C4-ci` gate is a broken-link report for the new file (`gate-logs/C4-ci.log`), with no security bearing.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Confirm a full green `nox -s gate` on a loopback-capable host with the spec indexed — both frozen runs rejected the untracked link, indexing it made docs and spelling pass, and the local full run lacked offline dependencies while a separate socket probe was denied. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-ci.log:303`
- [ ] T5 Judgment — Confirm the prior-art search covered merged and closed or rejected work for both affected paths — the supplied target has one snapshot commit and no remote, so its path history establishes only that the versioned spec was absent from the base. `brief.md:24`, `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:12`
- [ ] Validation — fitness-to-purpose — Approve the byte contract for #38 and #39, particularly verbatim control characters — E9 round-tripped exactly through Beancount 3.2.3, but `bean-format` exited 1 on it and exited 0 on E1, and the saved review can display replacement glyphs for characters the ledger retains. `docs/design/specs/entry-format/v1.md:567`, `docs/design/specs/entry-format/v1.md:725`
- [ ] The gating `C4-ci` failure comes from how the gate is run, not from the patch, so another rebuild will not clear it. The only failing step is `docs/design/specs/README.md:21: broken link: entry-format/v1.md` (`gate-logs/C4-ci.log`, both attempts). `.github/docs-check/docs_links.py:291` takes its file list from `git ls-files`, and the gate runs with the new file still untracked. I added the two files to a private index and ran the same script on the same bytes: `198 relative links in 45 Markdown files, 0 broken`, exit 0. `docs/tools/lint_docs.py` is OK too. Every other session in the frozen log passed, with 3196 tests. Rounds 1 and 2 were sent back at least partly for this same red. Decide whether to accept on this evidence, or have the harness stage new files (`git add -N` is enough) and re-run the gate. `check-gates.json` "overall: fail" is therefore not evidence against the document.
- [ ] **Low (nearest fit; the scale has no entry for narration text)**, `docs/design/specs/entry-format/v1.md:182`: R5 writes every control character outside its seven escapes, and every bidi control, raw into the ledger. **Input:** the memo, controlled by anyone who pays or bills the user. **What goes wrong:** the review file shows U+FFFD for such a character (`docs/design/specs/review-file/v1.md`, R11), so the user approves a line that differs from the narration written. The threat model puts "a review file that shows something other than what is written" in scope. The raw character can also reorder the displayed line in an editor (U+202E) or be acted on by a terminal (U+001B). **Shown by:** the spec's own vector E9, with narration `A\u0000B\u001bC…F\u202eG`, which loads without an error with those characters intact. Account, amount, currency and date are unaffected, and no entry can be forged this way. The spec discloses this as open question 8 (`v1.md:725`) and names the alternatives: replace the characters as the review file does, or queue the row. It is a design choice to confirm before #38 is built, not a builder defect. If an earlier round already deferred this point, treat it as the same item.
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
- [ ] T5 Judgment — Decide whether exact text preservation warrants raw NUL, ESC, and bidi controls in an approved entry — the review file substitutes U+FFFD, Fava’s source endpoint preserves the bytes, and Git classifies the E9 ledger as binary. `docs/design/specs/entry-format/v1.md:724`, `docs/design/specs/review-file/v1.md:1503`, `review-scratch/tool-compatibility.log:3`
- [ ] **The C4 red comes from the new file being untracked, not from a broken link.** The gate reports `docs/design/specs/README.md:21: broken link: entry-format/v1.md`. The checker resolves links against `git ls-files` only (`.github/docs-check/docs_links.py:29`, "it must be a tracked file"), and in the target `docs/design/specs/entry-format/v1.md` is `??`.
- [ ] **The architecture document still says this specification does not exist** (`docs/design/architecture/05-building-block-view.md:2273-2276`: the exact bytes "get a specification under `docs/design/specs/` when the writer is built"). After this patch that is out of date. Criterion 5 of the brief allows exactly two changed files, so the builder may not fix it here. Decide between a follow-up and widening the scope by one line. Low severity.
- [ ] **Low** (my rating; the threat model's scale names no such case). `docs/design/specs/entry-format/v1.md:182` (R5), vector E9 at `:566`, open question 8 at `:724`. **Decide whether counterparty text may put raw control, line-separator and bidi characters into the ledger. The open question leaves out one measured cost.**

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm a full green `nox -s gate` on a loopback-capable host with the spec indexed — both frozen runs rejected the untracked link, indexing it made docs and spelling pass, and the local full run lacked offline dependencies while a separate socket probe was denied. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-ci.log:303`; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
