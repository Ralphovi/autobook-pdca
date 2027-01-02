# Plan review: issue 289

I attacked the root cause, the scope and the target and could not fault them. The findings are both on the success criterion.

- NEEDS-HUMAN — **Criterion (2) can pass while the reader who copies on first sight still misses the caveat.** The brief accepts the ACL caveat "in the same sentence or the next one". In the help, the claim sentence ends in a colon and runs straight into the command (`src/autobook/cli.py:151-153`: "This command makes it 0600:" and then `(umask 077 && …)`). The "next sentence" is therefore the one after the command (`:155`). Moving "A default ACL of the directory overrides the umask" from `:163` to `:155` would satisfy the brief, but the unqualified claim would still be all that stands above the command. That is the reader the Defect line describes ("A user who copies the command on first sight"). Ch.6 has the same shape (`docs/design/architecture/06-runtime-view.md:55-59`). Suggested revision: require the caveat **before the command line** in both texts, and have the test assert that position. It is also easier to test than "same or next sentence", which has no clear meaning across an indented command block.

- NEEDS-HUMAN — **The planned red does not show that the caveat assertion works.** The brief says "A new test asserts both", and Falsifiability counts one revert as red for both. In a single test, the order assertion fails first on `main` ("mode 0700" at `cli.py:159` follows "umask 077" at `:153`), so pytest never reaches the caveat assertion. A vacuous one would go unnoticed, for example `"default ACL" in text`, which already passes on `main` because of `:163`. Suggested revision: ask for two tests, or require each assertion to be shown red on its own against today's text.

## Checked, no fault found

- **Defect against the thread:** the brief matches both numbered points and the "Done when" of the issue body in `notes.json`. The only comment is the automated triage, and it adds no constraint.
- **Defect against the source:** the order and both unqualified claims are as the brief quotes them (`cli.py:149-164`, `06-runtime-view.md:51-60` and `:82-86`). The existing test `test_the_advice_on_the_reason_decide_names_clears_the_refusal` is written to show a default ACL defeating the umask, which supports the second point.
- **Scope:** one wording fix in two texts, both named by the issue. No hidden second change.
- **Target:** `main` resolves to `7d10819`, and PR #284 is in its history (`3e75efa`). The brief declares no `Depends on` or `Stacks on`.

## Not verified

- `Conflicts with: 355, 361, 375` and "No open PR": nothing in `notes.json`, `sources/` or the target's branch names covers them, and there is no `dependency-state.json`.
- "Every existing test … stays green": all 10 tests of `tests/test_review_loop.py` stopped with setup errors under this sandbox's Python, so I have no baseline from a run. The findings above come from reading the source.

<!-- pdca:leaf-complete -->
