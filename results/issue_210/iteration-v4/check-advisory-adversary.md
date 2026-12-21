# Adversarial review — issue_210 (review-file: `unverified` cells, G1, E4)

Scope: `docs/design/specs/review-file/v1.md` as patched at `$PDCA_TARGET` (BASE `956a92c`, + patch). Docs-only; C4-verify is UNVERIFIABLE by construction.

## What I re-checked, and could not refute

- **The (P) grep and leftover `interim`.** `grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'` on the patched `v1.md` prints `0`. `#211` appears only at `v1.md:1049` (the re-pointed pre-mark deferral), `v1.md:1512` (E4's note), `v1.md:1702` (C13's parenthetical) and the link definition at `v1.md:2297`, which is what the brief allows. `[s182]` (`v1.md:2286`) resolves to `0005:3402` "18.2 S2: the units side". `gate-logs/C4-ci.log` ends with `docs: success`.
- **Coverage of the `unverified` rows in the table (`v1.md:842-858`).** I walked every combination of Decision × Edited × Offer × Orphaned × Match × Same by hand. Every combination lands in at least one row, and no combination gets two conflicting outcomes. Where cells overlap (for example `v1.md:842`'s `any` Orphaned on Match `none`), they give the same outcome.
- **The K4 pins against 0005.** Each matches its source:
  - `x` is group-aware and staging-only (`0005:1652-1659`);
  - `s` is a no-op (`0005:1653`);
  - an omitted row keeps its state (`0005:1669-1671`);
  - `m` on a create gives exit 5, per the human's ruling, with question 34 recording the rejected alternative (`v1.md:853`, `v1.md:2190-2199`);
  - a reapproval is staging-only (`0005:3092-3096`).
- **The E4 setup against `0005:2226-2229`.** The load error that the journal's first load did not report makes the batch assertions fail, so every row of the batch becomes `unverified`. I could not break this.

## Refutations

- NEEDS-HUMAN [impl] — **C184's `x` outcome contradicts G1's own "can no longer be located" clause.**
  - G1 (`v1.md:947-955`) makes the file exit 5 whenever a row it takes is linked to an `unverified` row it does not take, through an entry "that can no longer be located". Such an entry "holds every `unverified` row".
  - In C184 (`v1.md:1873`), `1c3e5a`'s claim on X has been orphaned since C180 (`v1.md:1869`), and its claim on Y since C183 (`v1.md:1872`). X and Y are hand-written entries, identified only by content hash. 0005 (`0005:1395-1398`) and AGENTS.md ("Autobook cannot tell which entry the edited one is") make an orphaned hand-written claim the textbook case of an identity that "cannot be located".
  - In C184's state, `0b1c2d`, `2d4f6a` and `3b5d7f` are all still `unverified`. Read literally, `x` on `1c3e5a` is therefore linked to three rows G1 does not take, and must exit 5. C184 instead says "`rejected`, its claims on Y' and X' released".
  - The only way to reach C184's outcome is to say that G1 can find X' "as it stands", which 0005 says Autobook cannot do. The parenthetical at `v1.md:948-949`, which lists "a matched entry whose claim is orphaned" as *edited* rather than *unlocatable*, presupposes exactly that.
  - Fix: either state how G1 locates an orphaned hand-written claim (and cite a source for it), or change C184's outcome, or its setup: for example, reject E4's other rows first.

- NEEDS-HUMAN [human] — **G1's unlocatable-entry clause (`v1.md:953-955`) is wider than the source it quotes.**
  - §8.2's "every possible counterpart waits" (`0005:1397`) is the reason matching pauses *per source account* (`0005:1489-1490`, AGENTS "matching is paused for that whole source account").
  - G1 reads it as "holds every `unverified` row", across all accounts and batches. So one lost `autobook-id`, or one orphaned hand-written match, on any `unverified` row makes every `x` on every other `unverified` row exit 5 until `resolve` runs. That holds even for a row in an unrelated account that `resolve` would plainly decide alone.
  - This is the widest possible reading, while question 36 (`v1.md:2212-2230`) says G1 "does not guess". C184's contradiction above is one symptom of it.
  - Narrowing the clause to the rows whose screens or matches the entry could enter is a reading choice for the human. It interacts with question 36.

- NEEDS-HUMAN [human] — **(T), (R) and (K) could not be re-run here (toolchain unavailable; verdict provisional).**
  - The harness checkers that bind this brief are not in this sandbox:
    - `results/issue_199/check-decision-table.py`;
    - `check-table-ownership.py --diff BASE … --own Status=unverified`, including the "112 `repaired` cells only" precondition;
    - `results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md`.
  - The red→green on 448 interim cells, the nine pins and "nothing outside (R) moved" therefore rest on Do's pasted outputs and the reviewer. They are not independently established in this check bundle.
  - My manual walk of `v1.md:842-858` (above) found no gap. That is not a substitute for (R)'s diff against BASE.

## Attempted, not refuted

- **G1 on an omitted row and on a row the review does not list** (C47, `v1.md:1736`), checked against `0005:1652-1659`.
- **G1 against a contradicting `a`, and on an edited peer** (C170 and C171, `v1.md:1859-1860`).
- **C172's one-way and both-edited variants** (`v1.md:1861`), checked against bullet 1 of `v1.md:946`.
- **The `search` → `chosen` reapproval** (`v1.md:849`, C179), checked against R1's offer `full` for a trade-screen row (`v1.md:106-109`).
- **The rebind on an `unverified` row** (`v1.md:856`), checked against the hard hold in `0005:1390-1398` and question 35.
- **C178 not regaining a claim on Q.**
- **E4's fixtures.** They are visibly synthetic: `MUSTERMARKT`, `Zeta Markt` and invented ULIDs.

E4 shows no mutual candidate lines under `0b1c2d` and `2d4f6a`, although `v1.md:1292` says every entry a row's screens find is shown. `v1.md:1510-1512` deliberately carves this out, and the brief sanctions it, so I am not raising it as a finding.

<!-- pdca:leaf-complete -->
