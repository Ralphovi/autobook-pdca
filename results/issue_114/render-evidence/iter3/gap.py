"""Scratch: per message, the gap from its last text line's y to its arrow/loop y (svg units)."""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
ys, out = [], []
for m in re.finditer(r'<text[^>]*class="messageText"[^>]*>.*?</text>|<(?:line|path)[^>]*class="messageLine[^"]*"[^>]*/?>', s):
    t = m.group(0)
    if t.startswith('<text'):
        ys.append((float(re.search(r' y="([\d.]+)"', t).group(1)), re.sub('<[^>]+>', '', t)))
        continue
    a = re.search(r'y1="([\d.]+)"', t) or re.search(r'd="M\s*[\d.]+,([\d.]+)', t)
    out.append((len(ys), float(a.group(1)) - ys[-1][0], ys[-1][1][:30]))
    ys = []
for n, g, txt in out:
    print(f"{n} lines  arrow-lastline {g:6.1f}  {txt}")
