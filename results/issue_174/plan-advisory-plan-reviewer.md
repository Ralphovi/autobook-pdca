Bash was unavailable in this run (sandbox failed to start: `apply-seccomp: write /proc/self/setgroups … Permission denied`). This review used only Read, Grep and Glob, so I could not re-run the seed sweep myself.

# Plan advisory — issue 174 / balance-chain-test-hashseed-flake

I tried to fault the root cause, the success criterion, the scope, the target and the ignored context. I could not find a substantive fault. The brief matches the thread and the target source:

- The issue body says "`tests/test_balance_chain.py:320` sorts tuples that contain sets by `str()`". The target has `sorted(holds(world), key=str) == sorted([conflict(filler, JAN, early_march), conflict(filler, JAN, april)], key=str)` at `tests/test_balance_chain.py:320-322`. `holds()` builds the set with `set(filter(None, ….split(",")))` at `:97-102`, and `conflict()` builds it as a literal `{checksum(one), checksum(other)}` at `:105-106`. Two sets with the same members, built in different insertion orders, can iterate in different orders when their hashes collide. So the root cause the brief names is the real mechanism, not a symptom.
- The thread lists 10 seeds, up to 148. The brief lists 13, adding 159, 184 and 198 from a sweep of 0–199. That is a superset and does not contradict the thread.
- The success criterion can be checked by a command: a fixed seed, plus the 0–199 sweep. It also states what the assertion must stay sensitive to: a missing hold, an extra or duplicated hold, and wrong members. That rules out the weak fix of comparing a `set` of frozensets, which would drop duplicates.
- The scope is one assertion. `src/` and pinning the seed are explicitly out of scope. Grep confirms `key=str` appears only at `:320-321` across the target.
- The target is `Ralphovi/autobook @ main`. No `Depends on` is declared, and there is no `dependency-state.json` in the bundle, so nothing can fail to resolve.

Minor findings, which the planner can fix in one revision:

- NEEDS-HUMAN — The Scope field says the other `holds(world)` assertions are "the exact-list comparisons at `:143`–`:583`". Two of them are not exact-list comparisons. `:226` is a membership test (`assert conflict(rest, JAN, LATER_ASOF) in holds(world)`). `:583` projects away the set (`[(kind, raiser) for kind, raiser, _ in holds(world)]`). This only matters if Do changes the helpers, for example making `holds()`/`conflict()` return `frozenset` or a sorted tuple. `:226` then still needs both sides changed the same way. The brief should list these two sites by name so Do and the reviewer don't assume every site is a list `==`.
- NEEDS-HUMAN — The Falsifiability gate shape relies on `engine/scripts/run-verify.sh` exiting 77 (#165). That script is not in the target checkout. Glob for `engine/scripts/run-verify.sh` under `$PDCA_TARGET` finds nothing, and only `noxfile.py` exists. It presumably belongs to the PDCA harness, not autobook. The brief should say so. Otherwise a reviewer reading "`engine/scripts/run-verify.sh` puts `tests/test_balance_chain.py` in TESTS" may look for it in the patch's repository and conclude the claim cannot be checked. The human-verification path the brief prescribes (re-run `PYTHONHASHSEED=29` on both trees, plus the mutation check recorded in `build-notes.md`) still holds either way.
- NEEDS-HUMAN — I could not independently confirm the 13-seed RED list because Bash was unavailable here. The brief says it was "verified at Plan", and the mechanism is sound. The human should treat the seed list as reported by the planner, not re-confirmed by this reviewer.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
