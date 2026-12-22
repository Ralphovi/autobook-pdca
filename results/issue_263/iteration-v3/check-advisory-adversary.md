# Adversarial review: issue 263, §14.4 accepted risks

One small false statement found, in entry (a). The other five entries held up. I ran the behavioural claims in (a), (b), (c) and (f) with the target's unmodified `reader.py`, Beancount 3.2.3 and Python 3.13 (the gate uses 3.14).

## Refuted

- NEEDS-HUMAN [impl] — `docs/design/architecture/14-threat-model.md:184-187`, entry (a), says both walks read "a pair that was never on disk together". That holds only if the file the walk reads first is also saved first, and the entry does not say so. Failing case: the walk reads `a`, then `b`. `b` is saved before `a`, then they are restored in reverse order (`a`, then `b`), the same in both walks. The load passes with (`a` old, `b` new), and that pair was on disk, between the two saves. With `a` saved first the load also passes and the pair never existed, so the risk is real and only its description is too broad. Suggested fix: "Suppose the file read first, then the other, is saved between a walk's read of one and its read of the other, then both are restored in reverse order". This is a one-clause wording fix, and nothing else in the entry needs to change.

## Notes, no action required

- `docs/design/architecture/14-threat-model.md:192`, `:215` and `:222` cite "build step 5b". No other file under `docs/`, nor `AGENTS.md`, `README.md` or `.oss-scanner/`, uses that label. The build-order table calls the ledger writer step 5 (`docs/design/proposals/draft/0005-beancount-ledger.md`, §16, order 8). The label comes from the brief and may match #38's own title, which I could not see. `#38` alone identifies the owner, so this is cosmetic.
- `docs/design/architecture/14-threat-model.md:193-194` says timestamp comparison "is not planned". The brief pairs "the writer's lock or file timestamps" with #38. I found no plan for it in proposal 0005, chapters 5 and 6 or `AGENTS.md`, so the sentence agrees with the repo. I could not check the text of #38.

## Attempted to refute, could not

- **(b) cache, `:195-204`.** A plugin calling `loader.load_file` during `reader.load` did unpickle a planted `.<name>.picklecache` and ran its code. The "can" and "may" wording fits Beancount's one-second write threshold.
- **(b) encryption, `:199-203`, the round 2 finding.** Random bytes named `.gpg` and a PGP-armoured `.asc` were both parsed as text. The plugin got errors and no entries, no refusal was raised, and the outer load reported no errors. This matches `src/autobook/book/reader.py:592-594`.
- **(a) detection, `:188-191`, the round 2 finding.** `_Read` compares content, identity and resolved path (`src/autobook/book/reader.py:402-412`), and the text now limits the miss to walks that read the same.
- **(c), `:205-208`.** With one self-referencing link, `**` stopped at 41 matches. With two it passed 300,000 and was still going when I stopped it. "Two or more links" is right.
- **(d), `:209-212`.** Beancount joins the `name_*` values into the pattern unescaped (`grammar.valid_account_regexp`), so a pathological value does reach the regex. The reader compiles none itself.
- **(e), `:213-217`.** `src/autobook/book/reader.py:482` uses an absolute pattern as it stands. The planned refusal and its reason match `AGENTS.md:394-397`.
- **(f), `:218-223`.** The pattern `.*` matched both reserved names; `*` and `**` did not. Nothing in `src/` creates either file.
- **`.oss-scanner/threat_model.md:560-563`.** The old sentence said no cache is read, written or removed, which contradicts entry (b). The brief allows an edit in that case, and the new text is accurate.
- **Success criterion.** There are six new entries, every pinned keyword is in §14.4, `#38` and `#134` are both there, and §14.5 and the §14.3 rows are untouched.

## What the evidence does and does not show

- There is no red→green proof to re-run. `gate-logs/C4-verify.log` reports unverifiable because the patch ships no test, as the brief expected.
- `C4-ci` passed, but its docs session checks structure and links, not whether a sentence is true. `T2-threat-model` passed because the file was touched. Neither supports the wording.
- I could not compare the entries with #137's own text, which the brief makes part of sign-off. `results/issue_137/notes.json` is not among my inputs.

<!-- pdca:leaf-complete -->
