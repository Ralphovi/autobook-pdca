// Scratch: print, as JSON, the text of every rendered message / label of a Mermaid SVG,
// one entry per source element (lines of one element joined with a space).
const puppeteer = require(process.env.PUPPETEER);
const path = require('path');
(async () => {
  const browser = await puppeteer.launch({executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--headless=new']});
  const page = await browser.newPage();
  await page.goto('file://' + path.resolve(process.argv[2]));
  const items = await page.evaluate(() => {
    const svg = document.querySelector('svg');
    const out = [];
    // SVG <text>: all its <text>/<tspan> content, each leaf tspan (or the text itself) one chunk
    const svgText = (t) => { const leaves = [...t.querySelectorAll('tspan')].filter(s => !s.querySelector('tspan'));
      return (leaves.length ? leaves.map(s => s.textContent) : [t.textContent]).join(' '); };
    const labelText = (g) => {
      const fo = g.querySelector('foreignObject');
      if (fo) { const c = fo.cloneNode(true); c.querySelectorAll('br').forEach(b => b.replaceWith(' ')); return {how: 'foreignObject', text: c.textContent}; }
      return {how: 'svg-text', text: [...g.querySelectorAll('text')].map(svgText).join(' ')};
    };
    if (svg.getAttribute('aria-roledescription') === 'sequence') {
      let pending = [];
      for (const el of svg.querySelectorAll('text.messageText, line[class^=messageLine], path[class^=messageLine]')) {
        if (el.tagName === 'text') { pending.push(svgText(el)); continue; }
        out.push({kind: 'message', how: 'svg-text', text: pending.join(' ')}); pending = [];
      }
      const notes = new Map();
      for (const t of svg.querySelectorAll('text.noteText')) { const g = t.parentNode; notes.set(g, (notes.get(g) || []).concat(svgText(t))); }
      for (const v of notes.values()) out.push({kind: 'note', how: 'svg-text', text: v.join(' ')});
      for (const t of svg.querySelectorAll('text.loopText, text.sectionTitle')) out.push({kind: 'condition', how: 'svg-text', text: svgText(t)});
      const actors = new Map();
      for (const t of svg.querySelectorAll('text.actor')) { const g = t.parentNode; actors.set(g, (actors.get(g) || []).concat(svgText(t))); }
      for (const v of actors.values()) out.push({kind: 'participant', how: 'svg-text', text: v.join(' ')});
      for (const t of svg.querySelectorAll('text.text')) out.push({kind: 'box', how: 'svg-text', text: svgText(t)});
    } else {
      for (const g of svg.querySelectorAll('g.node')) out.push({kind: 'node', ...labelText(g)});
      for (const g of svg.querySelectorAll('g.edgeLabel')) { const r = labelText(g); if (r.text.trim()) out.push({kind: 'edge', ...r}); }
      for (const g of svg.querySelectorAll('g.cluster-label')) out.push({kind: 'subgraph', ...labelText(g)});
    }
    return out;
  });
  await browser.close();
  console.log(JSON.stringify(items));
})();
