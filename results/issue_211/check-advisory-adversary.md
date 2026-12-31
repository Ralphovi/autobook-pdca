# Adversarial review: issue 211

**Result:** the main path was not refuted. I found one underspecified rule that the builder can fix and one gap in L4 that needs a human decision. All `v1.md` lines are on the patched target, `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `v1.md:1260-1267` (R5), with `v1.md:856-868` (L4): the text does not say whether a `-` on the row's own line ends coverage once the own entry can no longer be located. No case covers it.
  - **Failing case:** continue C212 (`v1.md:2491`). T is now `chosen`, and the judgement still covers T. The user edits T's narration, so T's identity no longer resolves. C192's last file is then saved with its `u` cleared.
  - **Reading A:** the line's recorded `entries` still hold T, so "such a `-` ends no coverage" and nothing is recorded.
  - **Reading B:** "`decide` goes by the own entry the row has under the writer lock, as L4 does". L4 says of a lost entry that Autobook "cannot tell which of them shows it", so the line is an ordinary judgement line and the `-` ends the judgement.
  - **A file saved unchanged is affected too:** take C212's last review (`-` on the shared line, `held_match` `null`) and have the user edit or delete both T and its copy before saving it as written. Under reading B that save silently ends a judgement, which the brief's resolution 2 rules out ("An unchanged save moves no judgement").
  - **Fix:** say that the comparison uses the line's recorded identity against the row's `matched_entry` or proposal ID, whether or not the ledger still holds the entry. Add the case.

- NEEDS-HUMAN [human] — `v1.md:864-868` (L4, second bullet and its exception): L4 can still accept a `u` on the row's own entry, against the brief's invariant that no file records that entry as unrelated while the row is `unverified`. The patch follows resolution 4 as written, so closing this means changing a binding resolution. There are two routes:
  - **Losing the entry relaxes L4.** In C212, C192's file as written exits 5 because its `u` is on T. If the user first edits T, T is lost, the judgement covers the line entirely, and the exception lets the same file through. It then records T as unrelated again. The recorded identity on that line equals `matched_entry`, so the stated reason ("cannot tell which of them shows it") is false for that line. No new coverage arises, but an edit has released the check, which the hard-hold rule quoted at `v1.md:870-873` is cited to prevent.
  - **Restoring the entry relaxes L4.** In C195 (`v1.md:2479`) the user removes D's `autobook-id`, and a review lists D under its content hash. The user puts the ID back, then saves that review with `u` on D's line. D can be located again, so the second bullet does not apply. The line's `entries` hold the hash and not the proposal ID, so the first bullet does not apply either. The file is accepted and records D as unrelated. The same happens in C196 if the F' edit is reverted. The judgement is dormant until the ID or the edit goes again. Then the line counts as covered, `review-file` writes `u` on it, and L4's exception accepts it.
  - **Decision:** either accept both as limits, in question 52 (`v1.md:2917`), or widen L4. It could also refuse `u` on a line whose recorded identity is the row's own, and on a line whose recorded entries no longer resolve in the loaded ledger.

- Note, no action required: question 33 (`v1.md:2754`) supports the unmarked path with "§18.1 never pre-marks a row with settlement evidence anyway", applying "pre-mark" to `m`. Question 12 (`v1.md:2590-2595`) reads §7's "no line is pre-marked" as covering `a` only, and v1 does write `m` on `approved` rows on that basis. The other arguments in question 33 carry the decision without this one.

## Evidence

- **The red→green proof reproduces.** I re-ran the brief's commands on BASE (`3e067b0`) and on the patched file:

  | Check | BASE | Patched |
  |---|---|---|
  | (P) | 4, 3, 0 | 0, 3, 0 |
  | (N) | 0, 0 | 0, 2 |
  | (D) | 0 | 16 |
  | (T) | exit 0 | exit 0 |
  | (K) | 11 pins, 0 failing | 11 pins, 0 failing |
  | (8) | 0 unresolved | 0 unresolved |

  Between the two files, (R) shows 0 problems in both runs and (F) prints nothing.
- **These checks do not test meaning.** (P), (N) and (D) count strings and case IDs, so green says nothing about whether a rule is right. In `check-gates.json`, C4-ci passing shows only that the repository's gate, docs lint and links included, is green. C4-verify is `unverifiable` because the patch ships no test, as the brief expects. It is not a toolchain fault.

## Attempted and not refuted

- **Reapproval under every offer:** `m` on the named line agrees across R1, R3, R4, stage 1 and G2 for `full`, `no_chosen_match` and `fx_confirmation` (C189, C197, C210). `a`, and `m` on another candidate, are refused (C177, C198).
- **Stale reviews:** a changed memo gives exit 3 (C188). A `search` match turned into a `chosen` one without a new revision is handled while T can be located (C179, C212).
- **"But for L4 it would be accepted" (C193 to C196, C212):** this holds. 0005 §18.1 makes settlement evidence claim-blind and keeps a matched entry in its own baselines, so R5 does allow `u` on F, D, F' and Z.
- **`5e6f70` in E4:** its account and entries link it to no other row of E4, so C172, C173 and C220 stay true.
- **Quotations of 0005:** those in L4 and question 33 match the source text.

<!-- pdca:leaf-complete -->
