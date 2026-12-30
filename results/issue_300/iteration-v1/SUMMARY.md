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

Review issue #300’s draft v1 byte contract for the owned Beancount file header, created entries, and the spans undo removes.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a byte-for-byte contract with separate serialization and Beancount round-trip checks, giving the writer and undo a shared acceptance criterion. `brief.md:5` |
| C2 Reproduction (red pre-fix) | PASS | The draft existence check returned exit 1 after stashing the patch and exit 0 after restoring it. The base index listed only the review-file spec. `docs/design/specs/README.md:20` |
| C3 Change | NEEDS-HUMAN | Confirm prior-art clearance for both affected paths before adopting the draft — the two-file scope checks out, but the one-commit snapshot exposes neither merged history nor closed or rejected work. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:7` |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm a full green `nox -s gate` with the spec indexed — both frozen runs failed at the index link, the independent docs scan passed with the spec indexed, and the local full run could not install its required packages. `docs/design/specs/README.md:21`, `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:303` |
| C5 Causal adequacy | PASS | The contract fills the byte-level gap in Proposal 0005 directly. An independent renderer reproduced all covered bytes, including which bytes stay after undo, and the patch adds no capability probe or runtime guard. `docs/design/proposals/draft/0005-beancount-ledger.md:1704`, `docs/design/specs/entry-format/v1.md:258` |
| T1 Structure | PASS | The indexed and versioned draft follows the spec template and gives both downstream implementers one place to find the shared contract. `docs/design/templates/spec.md:21`, `docs/design/specs/README.md:21` |
| T2 Shape | PASS | The patch touches two documentation paths, and its encoding, explicit amounts, exact cents and append rules stay within the declared serialization surface. The threat-model gate found no security-relevant path touched. `docs/design/specs/entry-format/v1.md:77`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This is a specification round with no product runtime change. The existing reader was exercised for conformance, while apply and undo are still stubs. `src/autobook/book/reader.py:334`, `src/autobook/book/applier.py:14`, `src/autobook/book/undo.py:14` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive contribution audit runs at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Label E10 as a renderer-only vector or use bookable inputs — the zero-cent destination round-trips through Beancount, but the typed and rule-generated split paths reject or queue it. `docs/design/specs/entry-format/v1.md:593`, `src/autobook/pipeline/review_parser.py:528`, `src/autobook/pipeline/rules.py:493`, `src/autobook/pipeline/rules.py:783` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the draft choices for #38 and #39, especially raw NUL and bidi characters, first-line store identity, and separator retention on undo — E9 preserved its exact string through Beancount, and Git classified the resulting file as binary. `docs/design/specs/entry-format/v1.md:683`, `docs/design/specs/entry-format/v1.md:702` |

### Verification details

- The target matched the bundle in a reverse-apply check. The base docs scanner found zero broken links across 185 links. The restored working tree reproduced the frozen broken-link error while the new spec was untracked. A separate Git index containing both patch paths passed all 197 links across 45 Markdown files. The docs linter, six docs-check unit tests, ADR index scanner, and `nox -s typos` also passed. `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:149`, `gate-logs/C4-ci.log:303`
- The full local Nox run could not install Ruff, mypy, pytest, or the Hatchling build dependency in its isolated sessions. The frozen runs show successful format, lint, type, test, licence, and spelling sessions, including 3,196 passed tests and 15 deselected on the second attempt. The docs session failed in both runs. `gate-logs/C4-ci.log:124`, `gate-logs/C4-ci.log:277`, `gate-logs/C4-ci.log:307`
- C4’s pytest verification exited 77 as expected for a docs-only bundle that ships no test. The test-environment gate reported that collection was inapplicable because neither dependency, test module, nor testenv paths changed. `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`
- An independent R1–R10 renderer matched all 25 cases, counting H3’s five inputs separately. The project reader loaded all fixtures with Beancount 3.2.0 and 3.2.3. Dates, flags, payees, narrations, metadata, posting accounts, amounts, and currencies matched the vectors. As a negative control, removing one escape from E8 still loaded and changed the narration. `docs/design/specs/entry-format/v1.md:303`, `docs/design/specs/entry-format/v1.md:539`, `src/autobook/book/reader.py:334`
- For E10, the review parser refused `0,00 EUR`, the rule parser refused fixed zero cents, and a rule whose fixed postings consumed the whole amount queued the zero-cent remainder. This confines the existing vector’s evidence to serialization and Beancount compatibility. `docs/design/specs/entry-format/v1.md:584`, `src/autobook/pipeline/review_parser.py:528`, `src/autobook/pipeline/rules.py:493`, `src/autobook/pipeline/rules.py:783`
- The path-based prior-art check covered `docs/design/specs/README.md` and `docs/design/specs/entry-format/v1.md` in the supplied Git base. The base tracked the index and review-file spec, and a base search for `entry-format/v1.md` returned no references. The artifact bundle did not provide merged history or closed or rejected work for either path. `docs/design/specs/README.md:20`, `brief.md:24`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 300, entry-format v1

**Result: not refuted.** The byte contract held against every attack below. One sentence in R10 is false. The red gate comes from the new file being untracked, not from its content, but it leaves the brief's criterion 5 unproven.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/entry-format/v1.md:284` (low severity). R10 says that after an undo "An entry appended after that finds the blank line and adds none." That holds only if the undone entry was the last thing in the file. Failing case: take the file of vector A7 (E1, then E2) and undo E1 only. The file still ends with E2's last posting line, so R10's own table gives the separator LF, not nothing. The table is right and the vectors are unaffected. Fix: limit the sentence to an undone entry that stood at the end of the file.
- NEEDS-HUMAN [human] — `docs/design/specs/README.md:21`: gate C4-ci is red, and the cause is the harness state, not the document. `docs_links.py` counts a link as good only if `git ls-files` lists its target, and `entry-format/v1.md` is untracked in the gate's worktree. Both attempts in `gate-logs/C4-ci.log:150` and `:303` show this one broken link and nothing else. With the file added to a private copy of the index (`git add`, and also `git add -N`), the same checker reports 197 links, 0 broken. `nox -s gate` has still not passed for this patch, so criterion 5 is unmet on the frozen evidence. The `docs` session also stopped before `adr_index.py`, which that log therefore never covers; I ran it separately and it reports 0 problems. A gate re-run with the file tracked settles this. Another build round on the document would not.
- NEEDS-HUMAN [human] — `docs/design/specs/entry-format/v1.md:182` and open question 8 at `:702`: confirm that raw control and bidi characters may be booked. The review file shows U+FFFD for each of them (`src/autobook/pipeline/review_file.py:81`, `:453`), so the user approves a line that differs from the text R5 then writes to the ledger. Question 8 lists the alternatives and the U+0000 drawback, but does not say that the approved text and the booked text differ. The brief asked for this to be listed as a choice to confirm, so it is a decision for sign-off and not a builder error.

## Attempted and could not refute

- **Vectors against rules (criterion 3b).** I wrote my own renderer from R1 to R10. It gives the exact stated bytes for H1, H2 and E1 to E10, and the exact `appended` bytes for A1 to A7. I checked H3 and H4 by reading only.
- **Vectors against Beancount (criterion 3).** Each of E1 to E10 was put after H1 and loaded through the project's reader (`src/autobook/book/reader.py`) on Beancount 3.2.3: no load errors, and date, flag, payee, narration, accounts, amounts and currencies equal the input. The metadata was printed and read by eye, and matches. The files of A1 to A7 also load without errors.
- **Escaping (R5).** These narrations load back character for character: all C0 and C1 controls, every BMP character except surrogates, a sample of the astral planes, a leading U+FEFF, a trailing backslash, and 200,000 characters. So do texts with 70 and 200 line breaks.
- **File endings (R10).** Files ending in a lone CR, or in a comment followed by a lone CR, still load without errors after an append.
- **Proposal 0005.** I found no contradiction with §10.1, §10.2, §10.5, §11.1 or §11.3. Leaving the separator in place matches the undo read-back, which expects the previous content "with exactly the removed spans taken out". Issues #106 and #107 stay undecided.
- **Red to green.** The patch ships no test, so C4-verify's "unverifiable" is what the brief predicted. The base has no `entry-format/v1.md`. `build-notes.md` was withheld, so I cannot say whether the builder's own criterion 3 and 3b records are complete; the results above are independent of them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **memo/payee text from an OFX file** (the counterparty writes it; it becomes the narration or payee in R4/R5) and the **document URL** (R6). The dates, amounts and store UUID are also outside values. The patch is a specification only, so these are findings against the byte contract that #38 will implement, not against running code.

## Findings

- NEEDS-HUMAN [human] — **Low** (my placement: no booking, amount or account changes, and the scale has no entry for it). `docs/design/specs/entry-format/v1.md:182-184` (R5), confirmed as a choice in Open question 8, `:702`. **Input:** a memo or payee, written by anyone who pays or bills the user. **What goes wrong:** R5 requires every control and format character except the seven escaped ones to go into the ledger raw: U+0000, ESC and the bidi controls included. The review file shows the same characters as U+FFFD (`src/autobook/pipeline/review_file.py:78-82`), so the user sees `�` and approves, and the live character is written.
  - *NUL:* one memo makes common tools treat the owned file as binary. On a small synthetic entry with a NUL in its narration, `grep autobook-id` prints only "binary file matches" and `git diff --stat` shows `Bin`, not lines. Git decides this from the start of a file only, so there it depends on where the entry stands. This weakens the user's ordinary ways of checking what Autobook wrote.
  - *ESC:* `\x1b[8m` (conceal) in a narration can hide the text after it, posting lines included, in a terminal that honours it when the file is shown with `cat`. I did not test this in a terminal.
  - *Reachability, run:* the OFX memo `SHOP\x1b[8m \x00 \u202e` comes out of `read_statements` unchanged, and Beancount 3.2.3 loads such text without an error. So neither admission nor a load stops it. Whether it arrives in the narration also depends on #106 (raw memo or normalised token).
  - *Decision:* Open question 8 names the alternatives (replace, as the review file does, or refuse the row) and the binary-file effect. It does not mention the terminal effect or the difference from what the review showed. Replacing with U+FFFD would match the review, but the ledger would no longer hold the bank's exact text, and a read-back would have to compare with the replaced text. Vector E9 (`:563`) fixes the raw form, so it changes with the decision.

No other finding.

## What was checked

I wrote a renderer from R4 to R8 and loaded the results with Beancount 3.2.3, in a scratch environment.

- **Forged entry, metadata or directive:** no finding. A payee and narration of `X"⏎  autobook-id: "AB-…"⏎2026-07-14 * "Y\` stay inside their quoted texts: one transaction, both texts loaded back exactly. LF, CR, `"` and `\` are all escaped, in one pass.
- **Silent change of text:** no finding. Each code point U+0000 to U+02FF, and U+2028, U+2029, U+202E, U+FEFF, U+FFFF and U+10FFFF, loads back as itself, as do a text of 200 line breaks and one of 200,000 characters.
- **Vectors E1 to E10:** my rendering equals the stated bytes for all ten, and each loads with its input's payee, narration, dates, document link, accounts and amounts. I did not run H1 to H4 or A1 to A7 as vectors; I only read them.
- **Attacker-reachable cases in the vectors:** covered by E8 (quotes, backslash, line break) and E9 (control and bidi characters).
- **Money:** no finding. R8 builds the text from integer cents, with an explicit amount and currency on every posting.
- **Undo and append:** no finding. R9 limits the span to the entry's own lines, R10 changes no existing byte, and the definition of a line (LF only) means U+0085 or U+2028 in a memo cannot shift a span.
- **Store line:** no finding. R3 reads line 1 only and compares exactly; any other form is refused, so it fails closed.
- **Privacy:** no finding. The vectors are marked synthetic and hold no IBAN or credential; the document URLs use `paperless.example`.

The failing `C4-ci` gate is a docs link check (`docs/design/specs/README.md:21`, `entry-format/v1.md` reported as a broken link), not a security matter. The file does exist in the target tree, where git lists it as untracked.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm prior-art clearance for both affected paths before adopting the draft — the two-file scope checks out, but the one-commit snapshot exposes neither merged history nor closed or rejected work. `docs/design/specs/README.md:21`, `docs/design/specs/entry-format/v1.md:7`
- [ ] C4 Verification (red→green) — Confirm a full green `nox -s gate` with the spec indexed — both frozen runs failed at the index link, the independent docs scan passed with the spec indexed, and the local full run could not install its required packages. `docs/design/specs/README.md:21`, `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:303`
- [ ] T5 Judgment — Label E10 as a renderer-only vector or use bookable inputs — the zero-cent destination round-trips through Beancount, but the typed and rule-generated split paths reject or queue it. `docs/design/specs/entry-format/v1.md:593`, `src/autobook/pipeline/review_parser.py:528`, `src/autobook/pipeline/rules.py:493`, `src/autobook/pipeline/rules.py:783`
- [ ] Validation — fitness-to-purpose — Confirm the draft choices for #38 and #39, especially raw NUL and bidi characters, first-line store identity, and separator retention on undo — E9 preserved its exact string through Beancount, and Git classified the resulting file as binary. `docs/design/specs/entry-format/v1.md:683`, `docs/design/specs/entry-format/v1.md:702`
- [ ] `docs/design/specs/entry-format/v1.md:284` (low severity). R10 says that after an undo "An entry appended after that finds the blank line and adds none." That holds only if the undone entry was the last thing in the file. Failing case: take the file of vector A7 (E1, then E2) and undo E1 only. The file still ends with E2's last posting line, so R10's own table gives the separator LF, not nothing. The table is right and the vectors are unaffected. Fix: limit the sentence to an undone entry that stood at the end of the file.
- [ ] `docs/design/specs/README.md:21`: gate C4-ci is red, and the cause is the harness state, not the document. `docs_links.py` counts a link as good only if `git ls-files` lists its target, and `entry-format/v1.md` is untracked in the gate's worktree. Both attempts in `gate-logs/C4-ci.log:150` and `:303` show this one broken link and nothing else. With the file added to a private copy of the index (`git add`, and also `git add -N`), the same checker reports 197 links, 0 broken. `nox -s gate` has still not passed for this patch, so criterion 5 is unmet on the frozen evidence. The `docs` session also stopped before `adr_index.py`, which that log therefore never covers; I ran it separately and it reports 0 problems. A gate re-run with the file tracked settles this. Another build round on the document would not.
- [ ] `docs/design/specs/entry-format/v1.md:182` and open question 8 at `:702`: confirm that raw control and bidi characters may be booked. The review file shows U+FFFD for each of them (`src/autobook/pipeline/review_file.py:81`, `:453`), so the user approves a line that differs from the text R5 then writes to the ledger. Question 8 lists the alternatives and the U+0000 drawback, but does not say that the approved text and the booked text differ. The brief asked for this to be listed as a choice to confirm, so it is a decision for sign-off and not a builder error.
- [ ] **Low** (my placement: no booking, amount or account changes, and the scale has no entry for it). `docs/design/specs/entry-format/v1.md:182-184` (R5), confirmed as a choice in Open question 8, `:702`. **Input:** a memo or payee, written by anyone who pays or bills the user. **What goes wrong:** R5 requires every control and format character except the seven escaped ones to go into the ledger raw: U+0000, ESC and the bidi controls included. The review file shows the same characters as U+FFFD (`src/autobook/pipeline/review_file.py:78-82`), so the user sees `�` and approves, and the live character is written.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/README.md docs/design/specs/entry-format/v1.md)
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second
- [ ] **The header rule leaves out a line that 0005 requires.** The brief fixes "the header with the five root-name options", and Scope repeats "the bytes of the header". 0005 §11.1 (`0005-beancount-ledger.md:2594-2598`) says `autobook init` also "writes the store's UUID into the owned file's header as a comment (`; autobook-store: <UUID>`)", and every run refuses a mismatch. Line 2611 has `init --rebuild` rewrite that exact line. A spec written from the brief would contradict §11.1, and criterion 4 would not catch it because it names only §10.1, §10.2 and §11.3. Revise: require the `autobook-store` line (form, position, UUID spelling), add §11.1 to criterion 4 and to the header vector.
- [ ] **Criterion 3 cannot detect the errors the spec exists to prevent.** It checks "date, flag, metadata, accounts and amounts", but not narration or payee. A wrongly escaped text can therefore load cleanly and pass. The Falsifiability line, "a vector with wrong quoting does not load", is not true in general. From my knowledge of Beancount's lexer (not run here), an unescaped backslash is silently consumed and a raw line break inside a string is accepted; only cases such as a stray `"` reliably fail. Revise: each vector states the input strings, and the loaded narration and payee must equal them exactly, including a vector with `"`, `\`, a line break and a control character.
- [ ] **A load check cannot verify "exact bytes" (criteria 1 to 3).** Key order, indentation, column alignment, two decimals, blank lines, the UUID comment and line ends mostly do not change what loads. Nothing in criteria 2 or 3 checks that a vector's expected text follows the spec's own rules, and "an independent implementation can produce the same bytes from it alone" has no stated test. Revise: add a checkable step, for example a throwaway renderer written only from the Requirements, run over every vector's input and compared byte for byte, with the output pasted into `build-notes.md` and the renderer not committed.
- [ ] **Criterion 5's command does not see the new file.** `git diff --name-only` omits untracked files, so before staging it lists only `docs/design/specs/README.md`. The "these two files only" check then fails for a correct patch, or misses stray new files. Use `git status --porcelain --untracked-files=all`, or `git diff --name-only <base>..HEAD` after the commit.
- [ ] **"#106 and #107" cannot be resolved from the brief.** #106 is glossed only as the payee/narration split (0005:4269, "Payee"). #107 is never described, and neither id appears anywhere in the target tree. Do is told to list #107 as not decided and to let no rule decide it, without knowing what it is, and a reviewer cannot check that. State #107's question in one line. The spec template also has a `tracking-issue:` field (`templates/spec.md`), and the brief names no issue number for it.
- [ ] **The boundary of an appended entry needs a decision.** The brief wants "the blank lines between entries" and a "file that does not end in a line break" vector, but puts "how the file is written" out of scope. Undo "removes exactly that entry's lines" (0005:2400-2401), and 0005:1669 says "removes exact spans". Say whether the spec fixes which added bytes (the missing LF and the separating blank line) belong to the entry's span, and so what undo leaves behind, or leaves that to #38/#39. Say too what happens with a file that already ends in a blank line or uses CRLF, since the user may edit the owned file (0005:1667-1669). Otherwise Do decides recovery behaviour unreviewed.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Confirm a full green `nox -s gate` with the spec indexed — both frozen runs failed at the index link, the independent docs scan passed with the spec indexed, and the local full run could not install its required packages. `docs/design/specs/README.md:21`, `.github/docs-check/docs_links.py:291`, `gate-logs/C4-ci.log:303`; T5 Judgment — Label E10 as a renderer-only vector or use bookable inputs — the zero-cent destination round-trips through Beancount, but the typed and rule-generated split paths reject or queue it. `docs/design/specs/entry-format/v1.md:593`, `src/autobook/pipeline/review_parser.py:528`, `src/autobook/pipeline/rules.py:493`, `src/autobook/pipeline/rules.py:783`; `docs/design/specs/entry-format/v1.md:284` (low severity). R10 says that after an undo "An entry appended after that finds the blank line and adds none." That holds only if the undone entry was the last thing in the file. Failing case: take the file of vector A7 (E1, then E2) and undo E1 only. The file still ends with E2's last posting line, so R10's own table gives the separator LF, not nothing. The table is right and the vectors are unaffected. Fix: limit the sentence to an undone entry that stood at the end of the file.; C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FAILED (gating) — nox > * docs: failed, took a second. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
