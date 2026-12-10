// Step 97's page audit (docs/steps/page-restyle.md, "The rule"): run in a page once it has
// settled; it shows each tab in turn with every <details> open and writes its findings as JSON
// into a pre element with the id "audit". Each finding names the element by its text, so a failure reads plainly.
(async () => {
  const parse = (c) => {
    const m = c.match(/rgba?\(([^)]+)\)/);
    if (!m) return [0, 0, 0, 0];
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
  };
  const over = (top, under) => {
    const a = top[3] + under[3] * (1 - top[3]);
    if (a === 0) return [0, 0, 0, 0];
    return [0, 1, 2].map((i) => (top[i] * top[3] + under[i] * under[3] * (1 - top[3])) / a).concat(a);
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const page = parse(getComputedStyle(document.body).backgroundColor);
  const base = page[3] ? page : over(page, [255, 255, 255, 1]);
  const background = (el) => {
    const layers = [];
    let images = [];
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none') images.push(e.tagName + '.' + e.className);
      const c = parse(s.backgroundColor);
      if (c[3] > 0) layers.push(c);
      if (c[3] === 1) break;
    }
    let bg = [255, 255, 255, 1];
    if (!layers.length || layers[layers.length - 1][3] < 1) bg = base;
    for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg);
    return { bg, images };
  };
  const opacity = (el) => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= Number(getComputedStyle(e).opacity); return o; };
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && el.checkVisibility({ visibilityProperty: true }); };
  const name = (el) => (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 50);
  const cjk = /^(zh|ja)/.test(document.documentElement.lang);
  const out = { contrast: [], small: [], line: [], wide: [], images: [], seen: 0 };
  const seen = new Set();
  const audit = () => {
    document.querySelectorAll('details').forEach((d) => { d.open = true; });
    for (const el of document.querySelectorAll('body *')) {
      if (['SCRIPT', 'STYLE', 'TITLE', 'NOSCRIPT'].includes(el.tagName)) continue;
      const own = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      if (!own || !visible(el)) continue;
      const s = getComputedStyle(el);
      const svg = el instanceof SVGElement;
      const key = name(el) + '|' + el.tagName;
      const size = parseFloat(s.fontSize);
      const bold = Number(s.fontWeight) >= 700;
      const { bg, images } = background(el);
      const ink = parse(svg ? s.fill : s.color);
      const fg = over([ink[0], ink[1], ink[2], ink[3] * opacity(el)], bg);
      const r = ratio(fg, bg);
      const large = size >= 24 || (size >= 19 && bold);
      const need = svg || large ? 4.5 : 7;
      if (seen.has(key)) continue;
      seen.add(key);
      out.seen += 1;
      if (r < need) out.contrast.push({ text: name(el), tag: el.tagName, ratio: Math.round(r * 100) / 100, need });
      if (images.length) out.images.push({ text: name(el), under: images });
      if (!svg && size < 15) out.small.push({ text: name(el), tag: el.tagName, size });
      if (!svg && el.tagName === 'P') {
        const lh = s.lineHeight === 'normal' ? 1.2 * size : parseFloat(s.lineHeight);
        if (lh / size < 1.5) out.line.push({ text: name(el), size, height: Math.round((lh / size) * 100) / 100 });
        if (!cjk) {
          const probe = document.createElement('span');
          probe.textContent = '0';
          probe.style.cssText = 'position:absolute;visibility:hidden;font:inherit';
          el.appendChild(probe);
          const ch = probe.getBoundingClientRect().width;
          probe.remove();
          const w = el.getBoundingClientRect().width - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
          if (ch && w / ch > 75.5) out.wide.push({ text: name(el), ch: Math.round(w / ch) });
        }
      }
    }
  };
  const tabs = [...document.querySelectorAll('.tabs button')];
  if (tabs.length) {
    for (const t of tabs) { t.click(); await new Promise((r) => setTimeout(r, 300)); audit(); }
  } else audit();
  await document.fonts.ready;
  out.fonts = [...document.fonts].map((f) => f.family.replace(/"/g, '') + ':' + f.status);
  const pick = (sel) => document.querySelector(sel);
  out.rendered = {};
  for (const sel of ['h1', '.market', '.tabs button', 'body']) {
    const el = pick(sel);
    if (!el) continue;
    const s = getComputedStyle(el);
    const fam = s.fontFamily.split(',')[0].replace(/"/g, '').trim();
    out.rendered[sel] = fam + ':' + document.fonts.check(`${s.fontWeight} ${s.fontSize} "${fam}"`, el.textContent.trim() || 'a');
  }
  out.body = { size: parseFloat(getComputedStyle(document.body).fontSize), height: parseFloat(getComputedStyle(document.body).lineHeight) / parseFloat(getComputedStyle(document.body).fontSize) };
  out.hosts = [...new Set(performance.getEntriesByType('resource').map((e) => new URL(e.name).host))].filter((h) => h !== location.host);
  const pre = document.createElement('pre');
  pre.id = 'audit';
  pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
