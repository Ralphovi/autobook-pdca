Attacker-reachable inputs this diff touches: the review file as handed back (threat model input 5) and saves by the ledger's other writers (input 4). The diff is a specification change only (`docs/design/specs/review-file/v1.md`). No code, parser, network, money or privacy path changes.

**No security finding.**

This is a check by reading. The patch ships no executable test, C4-verify is unverifiable as the brief expects, and `decide` does not implement G4 yet (#299). The cases below are specified outcomes, not observed ones.

What I checked, rated against "a matched row is applied when … another entry takes its place" (High) and "an entry is written that the user did not approve" (Critical):

- **Rebinding in one step is closed.** Someone edits matched entry Q to Q', and the file carries `m` on Q', `m` on R, `a`, or a confirm of another entry. G4 refuses each with exit 5 and records nothing (`docs/design/specs/review-file/v1.md:1028`). C122, C222, C225, C228 and C229 cover them, including the hostile variants: a create over a lost `chosen` or `search` match, and a confirm of an entry that still resolves.
- **Rebinding in two steps is closed.** The user saves the review with the match given up, then replays it with `m` on Q'. Each outcome that gives up a lost match raises the revision in the same transaction. That covers `?` or omission of a `chosen` match, `s`, `x`, and an account typed over (`v1.md:818`, `:821`, `:826`, `:829`). R9 then ends the replay with exit 3 where it lists the row (`v1.md:1557`). C227 and C228 test the replay, C227 also through `apply --from`.
- **The kept `search` match gives no way round.** `?`, omission or a typed-over account gives no new revision, but the row still holds the lost match, so the next `m` or `a` meets G4 again (C225, C229).
- **An old review with the row left out approves nothing for that row.** R9 does not decide such a row, so the omission cannot carry an approval past the revision check (C227).
- **An unedited review does not approve a lost match.** Where no line shows the recorded entry, `review-file` writes `?` and `held_match` `null`, never `a` (`v1.md:1213`). A held match whose entry has gone is still refused (C200).
- **States outside G4 are still guarded.** An `autobook-id` that names an edited entry, or an identity on two entries, resolves, so G2 judges any `match` or `confirm` on it (C136, C226). `unverified` and `applied` rows keep their table outcomes (C180, C14, C152).
- **The `apply --from` retry fails safe.** After an exit 4 run that recorded a withdrawal, the same command exits 3 and books nothing. A repeat after a successful run also exits 3, so it cannot book a row twice (C227). The cost is availability only. Question 56 states it, and the brief already puts that choice to the human, so I do not raise it again.

<!-- pdca:leaf-complete -->
