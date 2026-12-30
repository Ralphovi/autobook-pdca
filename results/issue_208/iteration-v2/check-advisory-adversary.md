# Adversarial review: issue 208, held-match exception at `decide`

`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`, `v1.md` is `docs/design/specs/review-file/v1.md`. Line numbers are those of the patched tree.

## Findings

- NEEDS-HUMAN [impl] — **The brief's red→green check is still red after the patch** (`0005:1573-1574`). The brief's falsifiability check is `grep -c 'identical copies'` on 0005, which prints `0` on the base. I ran it on both trees: base `0`, patched `0`. The phrase is there, but it breaks over a line ("those identical" / "copies of it"), so the line-based check cannot see it. No other gate covers this: C4-verify is UNVERIFIABLE and `nox -s gate` does not read the wording. **Fix:** reflow the sentence so that "identical copies" stands on one line. Line 1573 is also longer than the lines around it.

- NEEDS-HUMAN [impl] — **§10.3 still contradicts §8.2 for an `unverified` row that the file leaves out** (`0005:1785-1787` against `0005:1569-1578`). The patch exempts only an `applied` row from "it must still be `approved` with that match". **Failing case:** a review holds a match; the user removes the copy; `apply --from` that file is interrupted, and `autobook resolve --keep-current` leaves the row `unverified` (`0005:2355-2372`). The same file is then used again without that row. The revision check does not stop it, since it refuses only a file that *lists* a row with a changed revision.
  - §8.2 now says that leaving the row out keeps the held match, and that a row not `approved` refuses the file (exit 5).
  - §10.3 says without qualification that "an `unverified` row omitted from the file keeps its match, its claim and its state", which is a no-op.
  - `v1.md:754-761` and `v1.md:934-943` side with §8.2: the omitted row decodes to `match`, and G2 accepts it only on an `approved` row.

  This is the same kind of gap as round 1's `applied` finding, and it fails criterion 6 (no other passage contradicts the exception). **Fix:** a short clause at `0005:1786`, for example "(unless the review held its match, §8.2)".

- NEEDS-HUMAN [impl] — **"Accepts it … once the copy is gone" is wrong for a row of a settlement account** (`0005:1777-1779` against `0005:3625-3629`). **Failing case:** a trade line has a chosen match, which is the first kind the same sentence lists ("a trade-screen choice"). The held review shows the entry and its copy, and both are in the row's settlement evidence, which is every entry of that account in the match window. The user removes the copy and runs `apply --from` that file. §18.1 compares the whole set with what the review showed, "counts per review fingerprint included", and "an entry added or removed, or a changed count, queues the row (at apply) … for a match as for a create". So removing the copy is itself what queues the row, and only a new review books it. "Like any chosen match" may be meant to cover this, but the sentence reads as a promise that the match is accepted. The brief's criterion 2 uses the same wording, so it did not catch this. **Fix:** say that once the copy is gone `apply` *checks* the match like any other chosen match, and accepts it if it passes, so that §18.1's screens still apply.

## Attempted, could not refute

- **Round 1, retry on an `applied` row:** fixed. `0005:1570-1571` exempts it, and `0005:1581-1583` gives the no-op, or `autobook undo` for a different choice. This agrees with `v1.md` C206.
- **Round 1, one line per entry:** fixed. `0005:1540-1542` states the shared line and the aborted `m`, as R2 does (`v1.md:422-435`).
- **Another identity on the shared line:** `0005:1574-1575` counts only the held identity, as C209 requires.
- **Further copy, edit that keeps the `autobook-id`, deletion of every copy, edit of one hand-written copy:** each outcome at `0005:1576-1579` matches G2 (`v1.md:952-959`) and C200.
- **Match predicate and claim check for a held match:** the exception does not repeat them, but it relaxes only the count, so the general sentence at `0005:1562-1565` still applies. This agrees with `v1.md:956-957`.
- **Relaxation after `decide`:** none found. `0005:1580-1581`, `0005:3653-3654` and `.oss-scanner/threat_model.md:875-876` still require exactly one entry.
- **Scope:** `git diff --name-only` lists the two allowed files only, and the 0005 hunks are inside the three allowed passages.

## Evidence

- **C4-ci:** I did not re-run it. Its log shows every session of `nox -s gate` passing, `typos` and `docs` included.
- **C4-verify:** UNVERIFIABLE is expected here, because the patch ships no test. No gate therefore confirms the wording, which rests on reading alone.

<!-- pdca:leaf-complete -->
