# Build notes: issue 263, iteration 5

Docs only. Two files, both cited on `origin/main` (`12f1bee`):

- `docs/design/architecture/14-threat-model.md`, inserted after `:182` (end of §14.4): five
  entries, 47 lines, `:183-229` once patched. Nothing removed.
- `.oss-scanner/threat_model.md:561`: the pickle-cache sentence, 1 line replaced by 3.

No test is shipped: the brief names none.

## Must go into the PR description

> #137's "Root-name options with a pathological regex" is not a risk: Beancount refuses a
> root name that is not a capital letter followed by letters, digits and hyphens, so no
> pattern reaches its regex. The entry that #263 asks for under (d) is therefore left out on
> purpose.

I re-ran the claim on Beancount 3.2.0, 3.2.2 and 3.2.3: 13 patterns on each of the five
options, in the main file and in an include. All 130 cases gave "Invalid root account name".
I also recorded what `valid_account_regexp`, which builds the regex, was given meanwhile: only
the default names. (With a valid name, `Aktiva`, the recording shows it.)

## What changed against iteration 4

1. The root-name entry is gone (10 → 15 entries, not 16).
2. **(b)** The encrypted-file sentence now has two cases: Beancount parses the file (errors in
   place of its entries), or a current cache answers (nothing parsed, cached entries).
3. **(f)** The last sentence is replaced. It says what `export` stays exposed to, and no longer
   suggests that #38 ends the risk.

(a), (c), (e) and the scanner sentence are iteration 4's text, unchanged.

Two places where I am more exact than the brief's wording, because the literal wording would
be false in a case I could produce:

- (b) says "no parse error **unless the cache holds one**". A cache stores errors too. A plain
  ledger that takes over a second to load and includes an encrypted file is cached with its
  parse errors, and the next call returns those errors without parsing.
- (f) says "until a write refuses the pattern **and the user removes it**". A refused write
  changes no ledger file, so `export` goes on counting twice until the pattern is gone.

## Evidence

**Deterministic check**, on both `origin/main` and the stacked base (`76c4911`), before and
after applying `patch.diff`:

| | six phrases | `root-name`, `name_`, `valid_account_regexp` | entries | scanner `load_file` |
|---|---|---|---|---|
| before | 0 each | 0 | 10 | 0 |
| after | 1 each | 0 | 15 | 1 |

The patch applies cleanly to both. §14.3 and §14.5 are identical before and after. The scanner
hunk has one line of context on purpose: #262 changes a line just below it.

**Truth of the sentences.** That check only proves presence, so I replayed the claims against
the real reader (`origin/main`'s and the one with #262), each on Beancount 3.2.0, 3.2.2 and
3.2.3 unless the table says otherwise. No sentence of the entries was false.

| Entry | Code | Replayed |
|---|---|---|
| (a) `:183` | `reader.py:352-376`, compare at `:371`, `:383-408` | Saves injected between the walks' reads: loaded old A with new B, a pair never on disk, in two walks and without an error. Without the repeated saves the load is retaken. |
| (b) `:198` | `reader.py:518-522`, `:533-540`; Beancount 3.2.3 `loader.py:118-126`, `:222-275` | A planted cache ran code; the call removed one and wrote one; the reader's own load left a planted cache alone. Encrypted `.asc` and `.gpg`: errors and no entries, reported only if the plugin reports them. Current cache: its entries, no error. A fake `gpg` first on `PATH` never ran. |
| (c) `:210` | `reader.py:442`; `loader.py:500` | One link back up: 41 matches for one file. Two: 300,000 when I stopped counting. `MemoryError` at a 700 MB cap in both the reader and Beancount; directory unchanged. (Run on 3.2.0 and 3.2.3, reader with #262.) |
| (e) `:214` | `reader.py:440`; `AGENTS.md:394-397` | Reader and Beancount both load an absolute include outside the ledger directory. |
| (f) `:219` | `reader.py:439-446`; `AGENTS.md:394-397`, `:186`; proposal 0005 §10.6 | Real `autobook export` with `include "buch/.*"` beside a pre-image: the entry printed twice, exit 0, nothing on stderr, no file changed (both trees, Beancount 3.2.3). Through `reader.read`, the same on all versions; `buch/*` does not match the pre-image. |

"No planned check makes `export` refuse one" comes from reading: proposal 0005 §10.6 ties the
check to "the preflight of every write", and I found no open issue that plans another.

To replay (f): put a copy of an owned file's older content beside it as
`.autobook-preimage-1-X`, include both the owned file and `<dir>/.*` from the main file, and
run `autobook export --ledger … --source-account … --contract corpus`.

## The three questions

There is no test file, so these are answered for the deterministic check and the replays.

- **(a) Genuine red?** Yes. Without the patch the check fails on both bases (table above).
- **(b) Production path?** Yes. The check reads the shipped documents. The replays call the
  repo's own `reader` and `export`, and real Beancount. The writer does not exist, so what
  (a), (e) and (f) say about it is checked against the design text only.
- **(c) Fixture includes the fault?** Yes. Each replay injects it: the timed saves, the planted
  pickle, the encrypted file, the link cycle, the pre-image.

## Gates

- `nox -s gate` through `engine/nox.sh`: all sessions green, 2929 tests passed.
- The `typos` session skips hidden directories, so it never reads `.oss-scanner/`. I ran
  `typos` on that file by name: clean.
- Commit hooks: `pre-commit run` could not finish here, because the sandbox refused the clone
  of the gitleaks hook. I ran the hooks' own commands with the local gitleaks (8.21.2; the hook
  pins 8.30.1): no leaks. The publish commit will run the pinned one.

## For the human

- **(f) could be closed instead of accepted.** Three lines in the reader's `_snapshot`, after
  the glob (`reader.py:442`), refuse any match whose name starts with `.autobook-tmp-` or
  `.autobook-preimage-`. On a throwaway copy, `export` then exits 2 on the case above and still
  loads the clean ledger. I left it out because the brief excludes code and settles (f) as
  accepted. If you want it, it is a small follow-up issue, and the entry would then change.
- **Proposal 0005 §10.6 has a wrong example** (`:2514-2516`): it says `include "owned/*"` would
  pick up the writer's dotfiles. A plain `*` does not match them; `.*` does. The rule itself is
  right. Proposals are out of scope here, so it is untouched.
- **(a) can also happen with saves by rename**, when the file system reuses freed inode
  numbers. My replay hit it on `origin/main`'s reader; the reader with #262 caught that case.
  The entry stays true: its example says "in place", and it claims nothing about renames.
