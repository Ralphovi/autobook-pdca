"""Check every `0005-beancount-ledger.md#frag` in a spec against 0005's GitHub heading slugs."""
import re, sys
spec, target = sys.argv[1], sys.argv[2]
slugs, seen = set(), {}
fence = False
for line in open(target, encoding="utf-8"):
    if line.startswith("```"): fence = not fence; continue
    m = None if fence else re.match(r"#{1,6}\s+(.*?)\s*#*\s*$", line)
    if not m: continue
    s = re.sub(r"[^\w\- ]", "", m.group(1).strip().lower()).replace(" ", "-")
    n = seen.get(s, 0); seen[s] = n + 1
    slugs.add(s if n == 0 else f"{s}-{n}")
frags = sorted(set(re.findall(r"0005-beancount-ledger\.md#([\w\-]+)", open(spec, encoding="utf-8").read())))
bad = [f for f in frags if f not in slugs]
print(f"{len(frags)} fragments, {len(bad)} unresolved"); [print("  missing:", f) for f in bad]
sys.exit(1 if bad else 0)
