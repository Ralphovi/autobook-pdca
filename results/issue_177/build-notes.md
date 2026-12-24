# Issue 177: build notes (iteration 2)

Base: worktree HEAD `587e0f6` (`pdca-integrate: issue_176`, on `272265e`). Line numbers
are in the patched tree.

## What this round changes

The carry-forward finding: `propose` ended in a traceback (exit 1) when the owned path
cannot be encoded in the file-system encoding (`Łedger/…` in an ASCII locale). The rest of
the previous patch is kept, since the finding did not question it.

- `src/autobook/staging.py:1242-1251`: `_owned_entry` turns `UnicodeEncodeError` into a
  `StoreError`. Both commands already make that exit 2.
- `src/autobook/staging.py:305-308`: the fixed text. It names no path and says to run in a
  UTF-8 locale.
- `docs/design/architecture/05-building-block-view.md:2190-2192`: the rule.
- `tests/test_store_binding.py`: four new cases, `propose` (directory and file name) and
  `decide` / `decide --check`. They run the command in a child process, because Python
  fixes the file-system encoding at start.

The adversary had only read, not run, the `decide` half: it is real. Without this fix
`decide` says "staging holds a row or a review that cannot be read", which is wrong.

**Behaviour to know:** before the whole patch, such a `propose` succeeded. It now exits 2
instead. The path cannot be resolved in that locale, so the binding rule cannot be applied,
and going on unbound would be the silent case the invariant forbids. `decide` on an unbound
store does not need the path and still works there.

## The whole patch

- `src/autobook/staging.py:104`, `:272-277`, `:627-629`: schema 5, table `owned_file` (at
  most one row, path as bytes); `_upgrade` gives version 4 its own condition.
- `src/autobook/staging.py:299-304`: the refusal text, both ways out, no path.
- `src/autobook/staging.py:684-701`: `check_owned_file` (read only) and `bind_owned_file`.
- `src/autobook/cli.py:442`: `propose` binds first thing in its one transaction, so exit 2
  or 3 rolls the binding back.
- `src/autobook/cli.py:535`, `:554`, `:569`: `decide` checks and never binds.
- `src/autobook/config.py:140`: a NUL in `[ledger] main` or `owned` is a `ConfigError`. The
  brief did not ask for it; without it `os.path.realpath` raises `ValueError`.
- `src/autobook/config.py:11`: the comment said nothing uses `owned`.
- Docs: ch.5 and `.oss-scanner/threat_model.md`, with the brief's limits.
- Version pins 4 to 5 in the four test modules the brief lists.

`pipeline/decide.py:587` still says "needs the staging store at version 4, which
`autobook review-file` upgrades it to". The requirement (at least 4) holds, and
`tests/test_rule_staleness.py` pins the text, so it is left.

## Ruled out

- **Checking the encoding in `config.py`, next to the NUL check.** Also one condition, but
  `decide` on an unbound store would then be refused too, and criterion (7) wants that to
  work as today.
- **Catching `UnicodeEncodeError` in `cli.py`.** Two handlers instead of one, and in
  `propose` it would also cover the ledger load and admission, hiding other faults.
- **Storing UTF-8 bytes when the encoding cannot write the path.** `os.path.realpath`
  itself raises there, so the directory could not be resolved and the bytes could differ
  from the ones recorded in a UTF-8 locale.
- **Binding in `open_store`.** It commits before the call judges anything, so a failing
  `propose` would bind, against criterion (8).
- **Sharing the expression with `book/reader.py:723`.** `reader` imports `beancount` and
  `staging` may not; it would save one line.

## Refuting the test

**(a) Genuine red?** Yes. With all of `src` reverted: 25 failed, 7 passed. With only this
round's `except` disabled: exactly the four new cases fail, `propose` with the reported
`UnicodeEncodeError` traceback and exit 1, `decide` with the wrong message. The 7 that pass
on both sides are guards (own `XDG_DATA_HOME`, another `main`, a ledger that does not load,
the version gate, `decide` on version 2 to 4 stores).

**(b) Production path?** Yes. All cases go through `autobook.cli.main`, or through the
`pyproject.toml` entry point in the child process, with real configurations, ledgers and a
real SQLite store. Nothing is mocked and no name the patch adds is imported.

**(c) Fixture includes the fault?** Yes. Two ledgers share one `XDG_DATA_HOME`; the
non-UTF-8 case uses a real `\xff` directory; the child process really has an ASCII
file-system encoding (the traceback above comes from it).

## Checks run

Through `engine/nox.sh` in the worktree: `test-3.14` 3026 passed, 15 deselected
(`live_paperless`); `fmt`, `lint`, `types`, `typos`, `docs` pass.

`gitleaks` over `patch.diff`: no leaks.

Not run: Python 3.11 to 3.13 (CI's matrix; I tried `test-3.13`, but its packages could not
be installed because the sandbox blocks pypi.org), `licences` (no dependency changed), and
the live-paperless tests (nothing they touch changed).

## For sign-off

Left to the human, as the carry-forward says: an exit 2 or 3 leaves the store unbound but
the schema upgrade made on opening stays (documented under *Upgrade*, and the behaviour of
earlier versions too).
