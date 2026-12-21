// QuickSarkari event list from the cached /upcoming-events/ page (LiteSpeed-cached: no database load).
// Run in any quicksarkari.com tab. Returns today's (and optionally next days') events:
// date | type | name | detail | post URL
// Usage: await (0,eval)(src)  -> text;  window.QSEV = array of objects
(async (days = 1) => {
  const h = await fetch('/upcoming-events/', { credentials: 'omit' }).then(r => r.text());
  const doc = new DOMParser().parseFromString(h, 'text/html');
  const ist = new Date(Date.now() + 5.5 * 3600e3).toISOString().slice(0, 10);
  const lim = new Date(Date.parse(ist) + (days - 1) * 864e5).toISOString().slice(0, 10);
  const out = [];
  for (const sec of doc.querySelectorAll('section.qsaj-g[data-d]')) {
    const d = sec.dataset.d;
    if (d < ist || d > lim) continue;
    for (const li of sec.querySelectorAll('li.qsaj-it')) {
      const a = li.querySelector('a');
      const m = [...li.querySelectorAll('.qsaj-m')].map(x => x.textContent.trim());
      out.push({ d, t: li.dataset.t, name: li.querySelector('.qsaj-name')?.textContent.trim(), meta: m.join(' / '), url: a?.href || '' });
    }
  }
  window.QSEV = out;
  return out.length + ' events\n' + out.map(e => [e.d, e.t, e.name, e.meta, e.url].join(' | ')).join('\n');
})(window.QSEV_DAYS || 1)
