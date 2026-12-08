// Scratch layout check for a rendered Mermaid SVG (not committed to the target).
// Loads the SVG in headless Chrome and measures, in screen coordinates, every text line box.
// DEFECTS (criterion 1, "no label overlaps another or is clipped"):
//   TEXT-OVERLAP      two labels' text boxes intersect (lines of one label excluded)
//   CLIPPED           text leaves its container: foreignObject, node shape, actor box or note box
//   OUTSIDE-FRAME     a sequence message's text leaves the innermost alt/loop frame holding its arrow
//   OUTSIDE-BOX       a message between two participants of a `box` leaves that box
//   OWN-ARROW-THROUGH-TEXT  a message's own arrow / self-loop is drawn through its text (iteration 3)
// CROSSINGS (reported, not defects): a stroke drawn through a text box, by kind.
const puppeteer = require(process.env.PUPPETEER);
const path = require('path');
(async () => {
  const file = path.resolve(process.argv[2]);
  const browser = await puppeteer.launch({executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--headless=new']});
  const page = await browser.newPage();
  await page.setViewport({width: 3000, height: 3000});
  await page.goto('file://' + file);
  const out = await page.evaluate(() => {
    const svg = document.querySelector('svg');
    const T = 1.0;
    const nameOf = (el) => (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 70);
    const rectsOf = (el) => { const r = document.createRange(); r.selectNodeContents(el);
      return [...r.getClientRects()].filter(q => q.width > 0.5 && q.height > 0.5); };
    const labels = [];
    for (const t of svg.querySelectorAll('text')) {
      if (!t.textContent.trim()) continue;
      // one multi-line label = consecutive sibling texts sharing a class and a parent
      labels.push({el: t, group: t.parentNode, kind: t.getAttribute('class') || 'text', name: nameOf(t), rects: [t.getBoundingClientRect()]});
    }
    for (const fo of svg.querySelectorAll('foreignObject')) {
      const inner = fo.querySelector('span, p, div');
      if (!inner || !fo.textContent.trim()) continue;
      const owner = fo.closest('g.node, g.edgeLabel, g.cluster');
      labels.push({el: fo, group: fo, owner, kind: 'fo', name: nameOf(fo), rects: rectsOf(inner)});
    }
    const defects = [], crossings = [];
    const inter = (a, b) => a.left + T < b.right - T && b.left + T < a.right - T && a.top + T < b.bottom - T && b.top + T < a.bottom - T;
    const outside = (r, c) => r.left < c.left - T || r.right > c.right + T || r.top < c.top - T || r.bottom > c.bottom + T;
    const outsideX = (r, c) => r.left < c.left - T || r.right > c.right + T;
    // 1. text/text
    for (let i = 0; i < labels.length; i++) for (let j = i + 1; j < labels.length; j++) {
      const A = labels[i], B = labels[j];
      if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
      const sameLabel = A.group === B.group && A.kind === B.kind;  // lines of one label / one actor name
      for (const a of A.rects) for (const b of B.rects) if (inter(a, b)) {
        const ov = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (sameLabel && ov < 6) continue;   // adjacent lines of one label: line boxes touch by design
        defects.push({type: 'TEXT-OVERLAP', a: A.name, b: B.name});
      }
    }
    // 2. clipped
    for (const L of labels) {
      let c = null, what = '';
      if (L.el.tagName === 'foreignObject') {
        c = L.el.getBoundingClientRect(); what = 'foreignObject';
        for (const r of L.rects) if (outside(r, c)) defects.push({type: 'CLIPPED', in: what, a: L.name});
        if (L.owner && L.owner.classList.contains('node')) {
          const shape = L.owner.querySelector('rect, path, polygon, circle, ellipse');
          if (shape) { const sb = shape.getBoundingClientRect();
            for (const r of L.rects) if (outside(r, sb)) defects.push({type: 'CLIPPED', in: 'node shape', a: L.name}); }
        }
        continue;
      }
      const cls = L.kind;
      if (cls.startsWith('actor')) {
        const rect = [...L.el.parentNode.querySelectorAll('rect.actor')][0];
        if (rect) { c = rect.getBoundingClientRect(); what = 'actor box'; }
      } else if (cls === 'noteText') {
        const rect = L.el.parentNode.querySelector('rect.note'); if (rect) { c = rect.getBoundingClientRect(); what = 'note'; }
      }
      if (c) for (const r of L.rects) if (outside(r, c)) defects.push({type: 'CLIPPED', in: what, a: L.name});
    }
    // 3. sequence: message → arrow, frame, box
    const msg = new Map(); let pending = [];
    for (const el of svg.querySelectorAll('text.messageText, line[class^=messageLine], path[class^=messageLine]')) {
      if (el.tagName === 'text') { pending.push(el); continue; }
      const b = el.getBoundingClientRect();
      for (const t of pending) msg.set(t, {x0: b.left, x1: b.right, y: b.top, yb: b.bottom, arrow: el});
      pending = [];
    }
    const frames = [];
    for (const g of svg.querySelectorAll('g')) {
      const ls = [...g.children].filter(c => c.matches && c.matches('line.loopLine'));
      if (ls.length >= 4) { const bs = ls.slice(0, 4).map(l => l.getBoundingClientRect());
        frames.push({left: Math.min(...bs.map(b => b.left)), right: Math.max(...bs.map(b => b.right)),
                     top: Math.min(...bs.map(b => b.top)), bottom: Math.max(...bs.map(b => b.bottom)),
                     title: nameOf(g.querySelector('text.loopText') || g)}); }
    }
    const boxes = [...svg.querySelectorAll('rect.rect')].map(r => r.getBoundingClientRect());
    const lifelines = [...svg.querySelectorAll('line[class^=actor-line]')].map(l => ({el: l, x: l.getBoundingClientRect().left}));
    for (const L of labels) {
      const m = msg.get(L.el); if (!m) continue;
      const fr = frames.filter(f => m.y >= f.top && m.yb <= f.bottom && m.x0 >= f.left - 1 && m.x1 <= f.right + 1)
                       .sort((a, b) => (a.right - a.left) - (b.right - b.left))[0];
      if (fr) for (const r of L.rects) if (outsideX(r, fr)) defects.push({type: 'OUTSIDE-FRAME', frame: fr.title, a: L.name});
      for (const bx of boxes) if (m.x0 >= bx.left && m.x1 <= bx.right)
        for (const r of L.rects) if (outsideX(r, bx)) defects.push({type: 'OUTSIDE-BOX', a: L.name});
    }
    // 4. crossings (informational), with the stroke kind
    const strokes = [...svg.querySelectorAll('line, path, rect, polygon')].filter(s => {
      const cs = getComputedStyle(s); return cs.stroke && cs.stroke !== 'none' && !s.closest('marker, defs'); });
    for (const s of strokes) {
      let len; try { len = s.getTotalLength(); } catch (e) { continue; } if (!len) continue;
      const M = s.getScreenCTM(); const pts = [];
      for (let d = 0; d <= len; d += 2) pts.push(new DOMPoint(s.getPointAtLength(d).x, s.getPointAtLength(d).y).matrixTransform(M));
      const cls = s.getAttribute('class') || s.tagName;
      for (const L of labels) {
        if (L.el.contains(s) || (L.owner && L.owner.contains(s))) continue;
        if (/^(actor|noteText|labelText|loopText)/.test(L.kind) && L.el.parentNode !== svg && L.el.parentNode.contains(s) && /actor|note|labelBox/.test(cls) && !cls.startsWith('actor-line')) continue;  // a label's own box
        if (!L.rects.some(r => pts.some(p => p.x > r.left + T && p.x < r.right - T && p.y > r.top + T && p.y < r.bottom - T))) continue;
        const m = msg.get(L.el); let kind = cls;
        // iteration 3: a message's own arrow or self-loop drawn through its own text is a defect
        // (it was skipped before, which is how the adversary's iteration-2 finding got through)
        if (m && s === m.arrow) { defects.push({type: 'OWN-ARROW-THROUGH-TEXT', a: L.name}); continue; }
        if (cls.startsWith('actor-line')) { const x = s.getBoundingClientRect().left;
          kind = m && Math.abs(m.x1 - m.x0) < 60 && Math.abs(x - m.x0) < 60 ? 'own lifeline (self message)'
               : m && x > m.x0 + 2 && x < m.x1 - 2 ? 'lifeline between the endpoints' : 'other lifeline'; }
        else if (cls === 'rect') kind = 'Autobook box border';
        else if (cls === 'loopLine') kind = 'alt frame line';
        else if (s.closest('.edgePaths')) kind = 'edge';
        if (L.el.closest && L.el.closest('g.edgeLabel') && kind === 'edge') {
          const id = L.el.closest('g.edgeLabel').querySelector('[data-id]')?.getAttribute('data-id');
          if (id && (s.id || '').endsWith(id)) continue;  // an edge under its own label
        }
        crossings.push({kind, label: L.name});
      }
    }
    return {labels: labels.length, defects, crossings};
  });
  await browser.close();
  const u = (a) => { const s = new Set(); return a.filter(f => { const k = JSON.stringify(f); if (s.has(k)) return false; s.add(k); return true; }); };
  const D = u(out.defects), C = u(out.crossings);
  console.log(`${process.argv[2]}: ${out.labels} text elements, ${D.length} layout defects, ${C.length} line crossings`);
  for (const f of D) console.log('  DEFECT ' + JSON.stringify(f));
  const byKind = {}; for (const c of C) (byKind[c.kind] = byKind[c.kind] || []).push(c.label);
  for (const [k, v] of Object.entries(byKind)) {
    console.log(`  crossing: ${k}: ${v.length}`);
    if (process.argv[3] === '-v') for (const l of v) console.log('      ' + l);
  }
})();
