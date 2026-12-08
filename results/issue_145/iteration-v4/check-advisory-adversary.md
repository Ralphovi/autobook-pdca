# Adversarial review: issue 145 / threat-model-onto-0005 (iteration 4)

I tried to refute the evidence, the five sign-off repairs and the factual claims about the code. The patch stands up well. One finding should go back to Do, and two are notes.

## Evidence

- **The docs red→green reproduces.** I ran criterion 2's grep on `target/.oss-scanner/threat_model.md`:
  - on the base commit (`git show HEAD:`, base `80f10c1`) it returns 41 lines;
  - on the patched file it returns 14 (`:11`, `:501-503`, `:579-580`, `:588`, `:590`, `:592`, `:594`, `:601`, `:675`, `:748-749`).
  - Each remaining hit falls under one of the allowed categories, (a) to (e).
  - The dictated no-AI sentence appears verbatim at `.oss-scanner/threat_model.md:533-535` and `SECURITY.md:42-45`.
  - The kept paperless, bill-matcher and linkage bullets differ from the base only in the two allowed edits: "applier" became "writer" at `:198`, and "the book" became "the ledger" at `:214`.
- **C4-verify exited 77, and that does not refute the fix.** The log (`gate-logs/C4-verify.log:10`) says the patch ships no test. The brief predicted this for a docs-only slice, and C4-ci is green (`gate-logs/C4-ci.log`). The human clears this at sign-off as planned.
- **The code citations are correct.** I checked each against the target:
  - `paperless.py:13-14`, `_origin` at `:326`, `PaperlessClient` at `:419`;
  - `trial.py:701` and `:878`, `pyproject.toml:87-94`, `tests/book/synthetic_book.py:10-11`;
  - the import-boundary test's scope;
  - the stub inventory under `pipeline/` and `book/`;
  - `staging.py:5-7`;
  - the reader's guards (`reader.py:344-378`);
  - the gate's marker exclusion (`noxfile.py:93`).

## Refutation attempts

- NEEDS-HUMAN [impl] — **Beancount plugins are listed as attacker-controlled, but nothing in the file answers them or scopes them out.**
  - `.oss-scanner/threat_model.md:322-328` lists "a Beancount plugin can change entries at load" under *Treat all of the following as attacker-controlled*. It then says the reader's guards "answer the last three" and compare-before-replace answers "the first". The plugin item, second of five, gets no answer.
  - The built reader runs the plugins the main file names, in-process, by design (`src/autobook/book/reader.py:37-38`). Chapter 14 treats them as the user's trusted configuration (`docs/design/architecture/14-threat-model.md:52-55`) and answers an entry-rewriting plugin with the read-back roll-back (`14-threat-model.md:97`).
  - Concrete mis-grade: take a future reader or writer patch on a ledger whose main file names a plugin that calls `subprocess` or opens a socket at load. Graded against this file, that is High twice:
    - `:750-751`: "starts a program … a program a ledger load would run";
    - `:746-747`: "a connection is made to any host other than the configured paperless instance".
  - Yet the code does this by design, and chapter 14 accepts it.
  - Fix: add the missing answer to `:326-328`. A plugin the main file names is the user's own configuration, run by design (`reader.py:37-38`; ch.14 §14.2). One that rewrites entries is caught by the read-back (ch.14 `:97`). Then state whether the High items at `:746-751` count what a user's own plugin does. If the builder cannot settle that from ch.14 alone, it becomes a human question about the scope of the no-AI statement.
- Note (no rebuild needed): **the recovery exception names `apply` only, though this file says `undo` recovers too.**
  - `:406` says "`apply` and `undo` recover a journal they find". Yet the exceptions at `:488-490`, `:548-551`, `:732-733` and `:763-765` say only "a journal recovery `apply`".
  - Failing case: `autobook undo B2` recovers an interrupted batch B1, which marks rows applied or restores the owned file (proposal 0005 §10.4, `0005-beancount-ledger.md:1998-2007`). It then refuses with exit 4 on a dependent match (§10.5, `:2172-2178`). Read literally, `:762-765` grades that as Medium.
  - The general sentence at `:493-494` ("Recovery is not a refusal … whatever exit code the run ends with") already covers this case. The human also dictated the `apply` wording, and 0005 itself names only `apply` (`:279`, `:2811`). So the risk is small, and I am not routing it back.
- **I tried to refute the five iteration-3 repairs against 0005 and could not.**
  - Item 1: recovery before the version gate, matching `:1998-2007` and `:2549-2557`.
  - Item 2: the admission reject list matches `:463`, `:493-495` and `:739-750`. The old FITID Medium is replaced by the High at `:724-729`.
  - Item 3: the `init` header is excepted at `:688-690`.
  - Item 4: the dictated sentence appears verbatim, and the definitions say it describes no-AI mode (`:543-546`, `SECURITY.md:45-48`).
  - Item 5(a)-(e) all match 0005:
    - observed currencies: `:167-171` against 0005 `:763-772`;
    - gap that rejects vs gap that only defers: `:118-130` and `:719-723` against `:521-545`;
    - review fingerprint: `:447-452`;
    - owner, group, ACL and xattrs: `:519-532` and `:736-738` against `:1974-1989`;
    - the three recovery cases: `:405-431` against `:2009-2070`.
  - The new Medium exemption for a pre-image record (`:765-767`) matches 0005 §10.3 step 5 (`:1701-1706`).
- **I tried "How to exercise it" (`:666-675`) for a false claim and could not find one.** `nox -s test` runs `-m "not applier and not live_paperless"` (`noxfile.py:93`), so the gnucash-importing `tests/book/` modules do not run in `gate`. The claim that `gate` needs no Docker image holds.

Overall: I could not refute the red→green, the grep result, the no-AI wording or the five sign-off repairs. The one finding to route back is the missing answer for plugins (`:322-328`).

<!-- pdca:leaf-complete -->
