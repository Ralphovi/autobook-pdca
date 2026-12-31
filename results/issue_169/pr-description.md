## Summary
**User impact:** nothing changes in the running tool. The people affected are
those who read or build from the design documents: following the diagrams, they
could build booking that rejects a match the user picked by hand, or that pairs
transfers before checking that they may be paired.

This PR makes two architecture diagrams and the description of
`autobook apply` agree with the ledger proposal (0005).

Reported in [#169](https://github.com/Ralphovi/autobook/issues/169).

## Motivation
The diagrams are the quickest way into the booking design, and the parts they
describe are still to be built. Where they disagree with the proposal, the
mistake can end up in the code.

## What to look at
Three files under `docs/design/architecture/`, documentation only:

- **Booking sequence diagram:** what must still be true of each matched entry
  when the written ledger is read back.
- **Container diagram:** the order of the steps from the normaliser to staging.
- **Runtime view, the apply section:** what happens between reading the ledger
  and recording the user's decisions.

To try it, render both diagrams with `mmdc` and read them beside the proposal.

## Root cause
The read-back message stated only the rule for automatic matches, and the
container diagram drew all of the correlator's work as one node ahead of the
classifier. The sequence diagram showed the ledger package returning data in
the middle of apply, which the apply steps did not mention.

## Fix
- `diagrams/booking-run-sequence.mermaid`: the read-back step now adds the
  conditions for a chosen match, the rule that an accepted entry's identity is
  unique in the whole ledger, and the counts used for trade-screen rows.
- `diagrams/c4-container.mermaid`: the FX-leg gate and the transfer pairing are
  nodes of their own after the classifier, each with its input from the ledger
  reader.
- `06-runtime-view.md`, §6.5: the intro gives the order up to the recording of
  decisions. Step 1 says which contracts come back and what they are used for,
  and gives examples of a whole-file refusal and of a single row held back.

The text puts the ledger-backed checks of the saved decisions after the ledger
read, because they need it. The proposal does not say where in `apply` they run.

## Verification
Paths are under `docs/design/`; "0005" is
`proposals/draft/0005-beancount-ledger.md`.

- **Claim:** a chosen match may keep other candidates, but must still pass the
  match predicate, keep its review fingerprint and be unclaimed.
  **Checked:** `architecture/diagrams/booking-run-sequence.mermaid:71` against
  0005:1560-1564, 1829-1832 and 1951-1956.
- **Claim:** the flow is match search, bill matcher, classifier, FX-leg gate,
  transfer pairing, disposition, batch gate, staging.
  **Checked:** `architecture/diagrams/c4-container.mermaid:43` for the order and
  lines 53-55 for the ledger inputs.
- **Claim:** the text and the diagram agree that the ledger read returns data
  before any decision is recorded.
  **Checked:** `architecture/06-runtime-view.md:370-375` and `390-405` against
  `architecture/diagrams/booking-run-sequence.mermaid:60` and 0005:1265-1269.
- **Test:** none, since only documentation changes. `nox -s gate` passes, and
  both diagrams render with `mmdc`.

## Not covered
- The sequence diagram still shows only the FX-leg gate between the ledger read
  and the recording of decisions. The other checks of the saved decisions that
  §6.5 now names are a follow-up there.
- Chapter 5's description of the writer does not yet say that the read hands
  data back before the batch is written.

Fixes #169
