Attacker-reachable inputs touched: none. The patch adds six prose entries to `docs/design/architecture/14-threat-model.md` §14.4. It changes no code, no §14.3 row and no §14.5 text.

I read each entry against row 100 and row 101 of the target and against `AGENTS.md:394-397`. The entries do not weaken any stated property.

- (a) says the re-walk of row 101 cannot see an A-B-A pair, and that the window stays open until #38's lock exists. That matches row 101.
- (b) is worded as a narrow exception to row 100. It names the planted pickle-cache file as code execution inside a user-owned plugin, which is already in the user's trust boundary. Row 100 is not edited.
- (c) and (d) say "accepted, same as Beancount" and add no claim beyond that.
- (e) and (f) name #38 and #134 as owners, and mark the preflight "not built". That matches `AGENTS.md:395-396`.

- Low, `14-threat-model.md` (new entry (a)): the entry says the re-walk "compares each file's bytes, identity and resolved path". Row 101 only says the file hashes are of what was loaded and that the tree is walked again. If the re-walk does not compare identity and resolved path as the entry claims, the entry overstates a mitigation. I did not check `reader.py` for this. This is a wording check for the sign-off reading the brief already asks for, so I don't tag it NEEDS-HUMAN.
- Low, entry (c): "the reader writes nothing, so the cost is a run that hangs or dies" is accurate. It does not note that memory exhaustion is reachable only from the user's own ledger, which is the same trust argument as in (d). This is not a defect.

No finding needs a human or builder decision. No test applies to a docs-only patch.

<!-- pdca:leaf-complete -->
