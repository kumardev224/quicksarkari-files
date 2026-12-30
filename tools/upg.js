// QS Format upgrade helpers (rewritten 29.12.2026)
window._pp = async function (id) {
  const p = await fetch('/wp-json/wp/v2/posts/' + id + '?context=edit&_fields=id,title,content,modified,date,categories,link,featured_media,slug', { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
  window._cur = p;
  return p.id + ' | ' + p.slug + ' | cats ' + p.categories + ' | mod ' + p.modified + ' | date ' + p.date + '\nTITLE: ' + p.title.raw + '\n' + QSB.text(p.content.raw).slice(0, 7000) + '\nLINKS: ' + QSB.hrefs(p.content.raw).join(' ');
};
// _go(id, spec, {title, kind, cats, primary, rootOk, offline, seo:[t,d,k], cut:[fees,age,sel]})
window._go = async function (id, spec, o = {}) {
  window._s = spec;
  const p = window._cur && window._cur.id === id ? window._cur : await fetch('/wp-json/wp/v2/posts/' + id + '?context=edit&_fields=id,title,modified,categories', { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
  const mod = p.modified;
  let h = QSB.build(spec);
  if (o.post) h = o.post(h);
  const T = o.title || p.title.raw;
  const L = QS.lint(h, T, { kind: o.kind || 'job', cats: o.cats || p.categories, primary: o.primary || (o.cats || p.categories)[0], rootOk: o.rootOk, offline: o.offline });
  if (L.length && !o.force) return 'STOP lint: ' + JSON.stringify(L);
  let r;
  if (o.title && o.title !== p.title.raw && !o.seo) return 'STOP: title changes need o.seo [title, desc, kw] (user 29.12.2026)';
  if (o.title && o.title !== p.title.raw || o.cats) {
    r = await QS.save(id, h, o.title ? { title: o.title, seo: { desc: o.seo[1], kw: o.seo[2] } } : { title: p.title.raw, seo: { desc: (o.seo || [])[1] || '-', kw: '' } });
    if (o.cats) await QS.setCats(id, o.cats, o.primary || o.cats[0]);
    await QS.setmod(id, mod.replace('T', ' '));
  } else {
    r = await QS.save(id, h, { small: true });
  }
  if (o.seo) await _seo(id, o.seo[0] || T, o.seo[1], o.seo[2]);
  const after = await fetch('/wp-json/wp/v2/posts/' + id + '?_fields=modified,link', { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
  return 'SAVED ' + id + ' ' + after.link + ' mod ' + mod + ' -> ' + after.modified + (L.length ? ' (forced, lint: ' + JSON.stringify(L) + ')' : '');
};

// _tail(id, t, o): append Hindi/Other/FAQ/Source tail to a 22.12-layout post, keep modified date
window._tail = async function (id, t, o = {}) {
  const p = window._cur && window._cur.id === id ? window._cur : await fetch('/wp-json/wp/v2/posts/' + id + '?context=edit&_fields=id,title,content,modified,categories', { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
  let raw = p.content.raw.trim();
  if (/हिंदी/.test(raw) && /FAQ/.test(raw)) return 'SKIP already has tail';
  t.checked = t.checked || '30.12.2026';
  let h = raw + '\n\n' + QSB.tail(t);
  if (o.post) h = o.post(h);
  const L = QS.lint(h, p.title.raw, { kind: o.kind || 'job', cats: p.categories, primary: p.categories[0], rootOk: o.rootOk, offline: o.offline });
  if (L.length && !o.force) { window._th = h; return 'STOP lint: ' + JSON.stringify(L); }
  await QS.save(id, h, { small: true });
  const a = await fetch('/wp-json/wp/v2/posts/' + id + '?_fields=modified', { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
  return 'SAVED ' + id + ' mod ' + p.modified + ' -> ' + a.modified + (L.length ? ' forced ' + JSON.stringify(L) : '');
};
