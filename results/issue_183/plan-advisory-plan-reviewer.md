# Plan review: issue 183 / sepa-profile-for-separated-fields

I prototyped the brief's profile outside the target: `sepa.toml`'s two patterns with a `(?<![^\W_])` boundary, a shape rule for glued `IBAN+`/`DEBT+`, then the `default.toml` rules. The shape rule is my own reading of criterion (4), not the planner's prototype. Both findings on (4) gave the same output with that rule run first or last.

- NEEDS-HUMAN — **Criterion (4) can pass while a full IBAN leaks between two glued tags.** A mistaken mapping is exactly the glued case, and `DEBT+…IBAN+…` sit next to each other there. "Letters and digits" (brief :18) runs into the next tag's letters: `SVWZ+BEISPIELMARKTDEBT+DE77ZZZ00000004711IBAN+DE00ZZZ00000000000000` gives `BEISPIELMARKT +DE00ZZZ00000000000000`. `sepa` gives `BEISPIELMARKT`. The value match eats `…4711IBAN`, so the second tag is no longer found. The two examples in (4) each have a single tag at the end of the memo, so neither catches this. Revise (4) so the shape-matched value stops before any following tag of the full set, and add this adjacent-tags memo (and `IBAN+…` followed by a glued `BIC+`/`SVWZ+`) to the required tests.

- NEEDS-HUMAN — **The headline of (4), "leaks no account number", is false as specified.** The rule only covers a value "directly after the `+`" with an unbroken IBAN shape. Glued exports are the ones that wrap at a fixed width (`sepa.toml:12-14`: a line break may stand before the `+`, and lines are joined with a break). With the prototype under `sepa-separated`, while `sepa` gives `BEISPIELMARKT` for all of these:
  - `…MARKTIBAN+\nDE00ZZZ00000000000000` leaves the whole IBAN in the token.
  - `…MARKTIBAN+DE\n00ZZZ00000000000000` leaves the whole IBAN, split in two.
  - `…MARKTIBAN+ DE00ZZZ00000000000000` leaves the whole IBAN.
  - `…MARKTIBAN+DE00ZZZ0000\nABCD000000` leaves the tail `ABCD000000`.

  The brief allows the tag to be split (:28) but says nothing about line breaks between `+` and the value or inside it. Either require the shape rule to tolerate `[\r\n]` there, with tests, or narrow the headline, the invariant's §8.5 claim (:22) and the ch.5 limit text (:28). The limit text now names only "a glued value that is not IBAN-shaped", and these values are IBAN-shaped. The human should see this residual at sign-off, because #141's thread rejected a shape-based route for leaking (issue body, "What does not work").

- NEEDS-HUMAN — **The falsifiability claim "each new test runs and fails" (brief :21) is wrong for two of the required tests.** (5)'s new pin (`sepa`: `SVWZ+ARABIC+ KAFFEE` → `ARA`) passes on 272265e; I confirmed that output. (6), an unmapped account using `default`, also holds on base and is already covered by `test_an_unmapped_account_uses_the_default_profile`. With the production hunks reverted, both stay green unless they also map an account to `sepa-separated`. Say which tests are expected red and mark (5) and (6) as pins that stay green, so C4-verify and Do don't treat them as a failed red or contort them to make them red.

I tried to fault the rest and could not:
- **Problem statement:** it matches the issue body. `ARABIC+` → `ARA` reproduces, and the cause is the unanchored patterns in `sepa.toml`.
- **Boundary design:** the prototype turned `ARABIC+` into `ARABIC+ KAFFEE`. A separate profile per account is one of the sources of truth the issue names, and the brief records human confirmation.
- **Scope:** it is one change. No `normaliser.py` change is needed, because package profiles are picked up by directory listing (`normaliser.py:155-172`).
- **Base and dependencies:** `origin/main` is 272265e, the brief declares no `Depends on`, and the thread has no comments that could have been ignored.

I did not run the repository's test suite, and did not check the brief's prior-art PRs or its "conflicts with" ids.

<!-- pdca:leaf-complete -->
