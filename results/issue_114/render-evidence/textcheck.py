"""Scratch: criterion 1 text comparison (not committed).

Per source message/label: decode Mermaid entities (#59; -> ';', <br/> -> space), collapse
whitespace. Per rendered element: all its text content (extract.cjs), whitespace collapsed.
Every source label must equal exactly one rendered element (multiset match).
usage: textcheck.py SOURCE.mermaid RENDERED.json
"""
import json
import re
import sys
from collections import Counter


def norm(s):
    s = re.sub(r"<br\s*/?>", " ", s)
    s = s.replace("#59;", ";")
    return re.sub(r"\s+", " ", s).strip()


def source_labels(text):
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith("%%")]
    # drop a YAML front-matter block
    if lines and lines[0].strip() == "---":
        end = lines.index("---", 1) if "---" in lines[1:] else 0
        lines = lines[end + 1:]
    out = []
    if any(ln.strip() == "sequenceDiagram" for ln in lines):
        for ln in lines:
            s = ln.strip()
            if m := re.match(r"^(?:participant|actor) \w+ as (.+)$", s):
                out.append(("participant", m.group(1)))
            elif m := re.match(r"^box (.+)$", s):
                out.append(("box", m.group(1)))
            elif m := re.match(r"^Note (?:over|left of|right of) [\w,]+: (.+)$", s):
                out.append(("note", m.group(1)))
            elif m := re.match(r"^(?:alt|else|opt|loop) (.+)$", s):
                out.append(("condition", "[" + m.group(1) + "]"))
            elif m := re.match(r"^\w+ *-?-?>>[+-]? *\w+: (.+)$", s):
                out.append(("message", m.group(1)))
    else:
        body = "\n".join(lines)
        for m in re.finditer(r'subgraph \w+\["([^"]*)"\]', body):
            out.append(("subgraph", m.group(1)))
        for m in re.finditer(r'\b\w+\[\(?"([^"]*)"\)?\]', body):
            if not body[: m.start()].rstrip().endswith("subgraph"):
                out.append(("node", m.group(1)))
        for m in re.finditer(r'\|"([^"]*)"\|', body):
            out.append(("edge", m.group(1)))
    return [(k, norm(v)) for k, v in out]


def main():
    src = source_labels(open(sys.argv[1], encoding="utf-8").read())
    rendered = json.load(open(sys.argv[2], encoding="utf-8"))
    pool = Counter((r["kind"], norm(r["text"])) for r in rendered)
    hows = Counter(r["how"] for r in rendered)
    missing, midword = [], []
    for k, v in src:
        if pool[(k, v)] > 0:
            pool[(k, v)] -= 1
            continue
        # same characters, differing only in whitespace at a line join: a word the renderer
        # broke across two lines (svg-text mode wraps a word wider than its wrapping width)
        squash = re.sub(r"\s", "", v)
        hit = [t for (kk, t), n in pool.items() if kk == k and n > 0 and re.sub(r"\s", "", t) == squash]
        if hit:
            pool[(k, hit[0])] -= 1
            midword.append((k, v, hit[0]))
        else:
            missing.append((k, v))
    print(f"{sys.argv[1]}: {len(src)} source labels, {len(src) - len(missing) - len(midword)} equal, "
          f"{len(midword)} equal but a word broken across lines, "
          f"{len(missing)} missing or cut; rendered as {dict(hows)}")
    for k, v, t in midword:
        print(f"  MID-WORD BREAK {k}: rendered {t!r}")
    for k, v in missing:
        print(f"  MISSING {k}: {v!r}")
        cands = [t for (kk, t), n in pool.items() if kk == k and n > 0 and (t[:25] == v[:25] or t[-25:] == v[-25:])]
        for t in cands:
            print(f"     rendered: {t!r}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
