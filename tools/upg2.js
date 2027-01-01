// _up(id, s): parse an old qs-sj post, rebuild it into the full current QS Format (keeps the post's own facts/tables), add new sections. 30.12.2026
// s: {k, short, lu:[date,text], intro, ov:[[h,v]x3], banner, ovRows:{key:val|null}, ovAdd:[[k,v]], dates:[[..]], datesAdd, fees, feeNote, age, ageAdd, tables:[{title,head,rows}] (replace),
//  vac:[{title,head,rows}] (extra vacancy tables), vacNote, pat:{title,tables,note}, sel:[[a,b]], selNote, steps:[..], stepsTitle, links:[[a,b,u]] (replace), linksTop, linkFix:{'old label':[new label,btn,url]|null},
//  fix:[[a,b]], hiH, hi, other:[[k,v]], related:[[id,text]], faqs, source, drop:[/heading rx/], title, seo:[t,d,k], cats, primary, rootOk, force, offline, kind, dry}
(function () {
  const RED = s => '<mark style="background-color:rgba(0, 0, 0, 0);color:#D92D20" class="has-inline-color"><strong>' + s + '</strong></mark>';
  const H = (n, t) => n === 2 ? `<!-- wp:heading {"className":"qs-h"} -->\n<h2 class="wp-block-heading qs-h">${t}</h2>\n<!-- /wp:heading -->\n\n` : `<!-- wp:heading {"level":3,"className":"qs-h"} -->\n<h3 class="wp-block-heading qs-h">${t}</h3>\n<!-- /wp:heading -->\n\n`;
  const T = (cls, inner) => `<!-- wp:table {"hasFixedLayout":false,"className":"${cls}"} -->\n<figure class="wp-block-table ${cls}"><table>${inner}</table></figure>\n<!-- /wp:table -->\n\n`;
  const TXT = s => T('qs-txt', `<tbody><tr><td class="has-text-align-left" data-align="left">${s}</td></tr></tbody>`);
  const KV = (rows, head) => T('qs-kv', (head ? `<thead><tr><th>${head[0]}</th><th>${head[1]}</th></tr></thead>` : '') + '<tbody>' + rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('') + '</tbody>');
  const TB = (h, rows) => T('qs-tbl', '<thead><tr>' + h.map(x => `<th>${x}</th>`).join('') + '</tr></thead><tbody>' + rows.map(r => '<tr>' + r.map(x => `<td>${x}</td>`).join('') + '</tr>').join('') + '</tbody>');
  const TS = a => a.map(t => (t.title ? H(3, t.title) : '') + TB(t.head, t.rows)).join('');
  const P = s => `<!-- wp:paragraph -->\n<p>${s}</p>\n<!-- /wp:paragraph -->\n\n`;
  const plain = h => h.replace(/<br\s*\/?>/g, '\n').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/[ \t]+/g, ' ').trim();
  const M = { january: 1, february: 2, march: 3, april: 4, may: 5, june: 6, july: 7, august: 8, september: 9, october: 10, november: 11, december: 12, jan: 1, feb: 2, mar: 3, apr: 4, jun: 6, jul: 7, aug: 8, sep: 9, sept: 9, oct: 10, nov: 11, dec: 12 };
  const z = n => String(n).padStart(2, '0');
  const mk = Object.keys(M).sort((a, b) => b.length - a.length).join('|');
  const dt = s => s.replace(new RegExp('\\b(' + mk + ')\\.? (\\d{1,2})(?:st|nd|rd|th)?,? (20\\d\\d)\\b', 'gi'), (_, m, d, y) => z(d) + '.' + z(M[m.toLowerCase()]) + '.' + y)
    .replace(new RegExp('\\b(\\d{1,2})(?:st|nd|rd|th)? (' + mk + ')\\.?,? (20\\d\\d)\\b', 'gi'), (_, d, m, y) => z(d) + '.' + z(M[m.toLowerCase()]) + '.' + y);
  const onText = (h, f) => h.split(/(<!--[\s\S]*?-->|<[^>]+>)/).map((x, i) => i % 2 ? x : f(x)).join('');
  const slash = h => onText(h, x => x.replace(/\S+/g, w => /https?:|www\.|\.(in|com|org|gov|nic|edu|ac)\b|&[a-z#0-9]+;\/|N\/A|\d/i.test(w) ? w : w.replace(/([A-Za-z\).])\/(?=[A-Za-z\(])/g, '$1 / ')));
  window._slash = slash;
  function blocks(s) {
    const out = [], rx = /<!-- wp:([\w\/-]+)(?: (\{[\s\S]*?\}))? (?:\/-->|-->\s*([\s\S]*?)\s*<!-- \/wp:\1 -->)/g; let m;
    while ((m = rx.exec(s))) { const j = m[2] ? (() => { try { return JSON.parse(m[2]); } catch (e) { return {}; } })() : {}; out.push({ type: m[1], cls: j.className || '', lvl: j.level || 2, inner: m[3] || '', raw: m[0] + '\n\n' }); }
    return out;
  }
  const rowsOf = b => { const d = new DOMParser().parseFromString(b.inner, 'text/html'); return [...d.querySelectorAll('tr')].map(tr => [...tr.cells].map(c => c.innerHTML.trim())); };
  const kvLines = h => plain(h).split('\n').map(x => x.replace(/^\s*(•|●|-|\d+\.)\s*/, '').trim()).filter(Boolean).map(x => { const i = x.search(/\s:\s/) >= 0 ? x.search(/\s:\s/) + 1 : x.indexOf(':'); return i > 0 ? [x.slice(0, i).trim(), x.slice(i + 1).trim()] : ['', x]; });
  window._seo = async function (id, t, d, k) { const meta = { rank_math_title: t, rank_math_description: d }; if (k) meta.rank_math_focus_keyword = k; const r = await fetch('/wp-json/rankmath/v1/updateMeta', { method: 'POST', headers: { 'X-WP-Nonce': _n, 'Content-Type': 'application/json' }, body: JSON.stringify({ objectID: +id, objectType: 'post', meta }) }); if (!r.ok) throw new Error('seo ' + r.status); };
  window._parse = function (raw) {
    raw = raw.replace(/\r\n/g, '\n');
    const g = raw.indexOf('<!-- wp:group'); const pre = g > 0 ? raw.slice(0, g) : ''; let body = g >= 0 ? raw.slice(g) : raw;
    body = body.replace(/<!-- wp:group[\s\S]*?-->\s*<div[^>]*>/, '').replace(/<\/div>\s*<!-- \/wp:group -->/, '');
    const o = { intro: [], pretab: [], secs: [], ov: null, banner: null, join: false };
    blocks(pre).forEach(b => { if (b.type === 'paragraph') o.intro.push(b.inner.replace(/^<p[^>]*>|<\/p>$/g, '')); else o.pretab.push(b); });
    let cur = { h: '', b: [] }; o.secs.push(cur);
    blocks(body).forEach(b => {
      if (b.type === 'heading') { cur = { h: plain(b.inner), b: [] }; o.secs.push(cur); return; }
      if (b.cls === 'qs-ov') { o.ov = rowsOf(b); return; }
      if (b.cls === 'qs-banner') { o.banner = rowsOf(b).map(r => r[0]).filter(x => !/QUICKSARKARI/i.test(x)); return; }
      if (b.cls === 'qs-two') { const r = rowsOf(b); const mk = (h, x) => { const lines = kvLines(x); let last = ''; o.secs.push({ h, b: [], kv: lines.map(l => { if (l[0]) { last = l[0]; return l; } return ['Note', l[1]]; }) }); }; if (r[0] && r[1]) { mk('Important Dates', r[1][0]); mk('Application Fees', r[1][1] || ''); } else o.badtwo = r; cur = { h: '', b: [] }; o.secs.push(cur); return; }
      cur.b.push(b);
    });
    o.secs = o.secs.filter(s => s.h || s.b.length || s.kv);
    return o;
  };
  const kind = h => /overview/i.test(h) ? 'ov' : /important dates/i.test(h) ? 'dates' : /application fees?/i.test(h) ? 'fees' : /exam pattern|exam scheme|syllabus/i.test(h) ? 'pat' : /selection pro/i.test(h) ? 'sel' : /^how to|application process|how to apply/i.test(h) ? 'steps' : /important links?/i.test(h) ? 'links' : /faqs?$/i.test(h) ? 'faq' : /age limit|vacanc|qualification|eligib/i.test(h) ? 'age' : 'x';
  window._build2 = function (raw, s) {
    const o = _parse(raw), by = {}; const warn = [];
    if (o.badtwo) warn.push('bad qs-two');
    let lastK = 'top';
    o.secs.forEach(x => { let k = x.h ? kind(x.h) : (lastK === 'dates' || lastK === 'fees') ? 'x' : lastK; if (x.kv) k = kind(x.h); (by[k] = by[k] || []).push(x); if (x.h) lastK = k; });
    const k = s.k, sh = s.short || s.k; let c = '';
    if (s.lu) c += TXT(`<strong>Latest Update (${s.lu[0]}):</strong> ${s.lu[1]}`);
    let intro = s.intro || o.intro.map(x => x.replace(/<br\s*\/?>/g, ' ')).join(' ');
    if (!s.intro) intro = intro.replace(/^\s*(<[^>]+>)*[^:<]{5,120}(<[^>]+>)*\s*:\s*(<\/[^>]+>)*\s*/, '');
    c += P(`<strong><span style="text-decoration: underline;">${k}</span>:</strong> ${intro}`);
    c += `<!-- wp:group {"className":"qs-sj","layout":{"type":"default"}} -->\n<div class="wp-block-group qs-sj">`;
    let ov = s.ov; if (!ov && o.ov) ov = o.ov[0].map((h, i) => [h, dt(o.ov[1][i] || '')]);
    if (!ov) warn.push('NO ov'); else c += T('qs-ov', `<tbody><tr>${ov.map(x => `<td>${x[0]}</td>`).join('')}</tr><tr>${ov.map(x => `<td>${x[1]}</td>`).join('')}</tr></tbody>`);
    const ban = s.banner || o.banner; if (!ban) warn.push('NO banner'); else c += T('qs-banner', '<tbody>' + ban.map(x => `<tr><td>${x}</td></tr>`).join('') + '<tr><td>WWW.QUICKSARKARI.COM</td></tr></tbody>');
    // overview
    let ovr = s.overview || (by.ov || []).flatMap(x => x.b).filter(b => b.cls === 'qs-kv').flatMap(rowsOf).filter(r => r.length > 1).map(r => [plain(r[0]), dt(r[1].replace(/<\/?a\b[^>]*>/g, ''))]);
    if (s.ovRows) { ovr = ovr.map(r => r[0] in s.ovRows ? [r[0], s.ovRows[r[0]]] : r).filter(r => r[1] !== null); }
    if (s.ovAdd) { const i = ovr.findIndex(r => /official website/i.test(r[0])); ovr.splice(i < 0 ? ovr.length : i, 0, ...s.ovAdd); }
    if (!ovr.length) warn.push('NO overview'); c += H(2, k + ' Overview') + KV(ovr);
    // dates + fees
    const kvsec = (a, n) => (a || []).flatMap(x => x.kv || x.b.filter(b => b.cls === 'qs-kv').flatMap(b => rowsOf(b).filter(r => r.length === 2).map(r => [plain(r[0]), plain(r[1])]))).filter(r => !/^(event|category)$/i.test(r[0]));
    let ds = s.dates || kvsec(by.dates).map(r => [r[0], dt(r[1])]);
    if (s.datesFix) ds = ds.map(r => r[0] in s.datesFix ? [r[0], s.datesFix[r[0]]] : r).filter(r => r[1] !== null);
    if (s.datesAdd) ds = ds.concat(s.datesAdd);
    ds = ds.map(r => /to be updated|update soon/i.test(r[1]) ? [r[0], 'Notify Soon'] : r);
    ds = ds.map(r => /last date/i.test(r[0]) && !/<mark/.test(r[1]) ? [r[0], RED(r[1])] : r);
    if (!ds.length) warn.push('NO dates'); c += H(2, 'Important Dates') + KV(ds, ['Event', 'Date']);
    const fs = s.fees || kvsec(by.fees); if (!s.fees && !fs.length && by.fees) { by.fees.forEach(x => { }); }
    c += H(3, 'Application Fees') + (Array.isArray(fs) ? (fs.length ? KV(fs, ['Category', 'Fee']) : (((by.fees || []).some(x => x.b.some(b => b.cls === 'qs-tbl')) || warn.push('NO fees kv')), (by.fees || []).flatMap(x => x.b).map(b => b.raw).join(''))) : TB(fs.head, fs.rows));
    const feeTxt = (by.fees || []).filter(x => !x.kv).flatMap(x => x.b).filter(b => b.cls === 'qs-txt'); if (!s.fees && fs.length && !s.feeNote) c += feeTxt.map(b => b.raw).join('');
    if (s.feeNote) c += TXT(s.feeNote);
    // age / vacancy
    c += H(3, 'Age Limit, Vacancy Details, and Qualification');
    const AC = ' (Use <a href="https://quicksarkari.com/age-calculator/" target="_blank" rel="noopener">Age Calculator</a>).';
    const ageB = (by.age || []).flatMap((x, i) => x.b.map((b, j) => ({ b, h: j === 0 && i > 0 ? x.h : '' })));
    if (s.age) { c += TXT('<strong>Age Limit</strong>: ' + s.age + AC); if (Array.isArray(s.ageAdd) && s.ageAdd.length) c += KV(s.ageAdd, ['Category', 'Age Limit or Relaxation']); }
    ageB.forEach(({ b, h }) => {
      const isAge = b.cls === 'qs-txt' && /^\s*age limit/i.test(plain(b.inner)); if (isAge && s.age) return; if (b.cls === 'qs-tbl' && s.tables) return; if (s.noAgeTxt && b.cls === 'qs-txt' && !isAge) return;
      let r = b.raw; if (isAge && typeof s.ageAdd === 'string') r = r.replace(/<\/td><\/tr><\/tbody>/, ' ' + s.ageAdd + '</td></tr></tbody>');
      if (h && !/age limit|vacancy details|qualification|eligib/i.test(h) || (h && b.cls === 'qs-tbl' && /wise/i.test(h))) c += H(3, h); c += b.type === 'paragraph' ? TXT(b.inner.replace(/^<p[^>]*>|<\/p>$/g, '')) : r;
    });
    if (s.tables) c += TS(s.tables); if (s.vac) c += TS(s.vac); if (s.vacNote) c += TXT(s.vacNote);
    // pattern
    if (s.pat) { c += H(3, s.pat.title || sh + ' Exam Pattern') + TS(s.pat.tables) + (s.pat.note ? TXT(s.pat.note) : ''); }
    else if (by.pat) by.pat.forEach(x => { c += H(3, x.h) + x.b.map(b => b.type === 'paragraph' ? TXT(b.inner.replace(/^<p[^>]*>|<\/p>$/g, '')) : b.raw).join(''); });
    // selection
    c += H(3, sh + ' Selection Process');
    if (s.sel) c += Array.isArray(s.sel) ? KV(s.sel, ['Stage', 'Details']) : TB(s.sel.head, s.sel.rows);
    else (by.sel || []).flatMap(x => x.b).forEach(b => { if (b.cls === 'qs-txt') { const L = plain(b.inner).split('\n').filter(Boolean); const bl = L.filter(x => /^\s*(•|●|\d+\.)/.test(x)).map(x => x.replace(/^\s*(•|●|\d+\.)\s*/, '')); const rest = L.filter(x => !/^\s*(•|●|\d+\.)/.test(x) && !/:\s*$/.test(x)); if (bl.length > 1) { c += KV(bl.map((x, i) => ['Stage ' + (i + 1), x]), ['Stage', 'Details']); if (rest.length) c += TXT(rest.join('<br>')); } else c += b.raw; } else c += b.raw; });
    if (!by.sel && !s.sel) warn.push('NO sel'); if (s.selNote) c += TXT(s.selNote);
    // steps
    const stH = s.stepsTitle || (by.steps ? by.steps[0].h : 'How to Apply for ' + k); c += H(3, stH);
    let st = s.steps; if (!st) { const B = (by.steps || []).flatMap(x => x.b); st = B.filter(b => b.cls === 'qs-steps').flatMap(rowsOf).filter(r => r.length > 1).map(r => r[1]); if (!st.length) st = B.flatMap(b => plain(b.inner).split('\n')).filter(x => /^\s*(•|●|\d+\.)/.test(x)).map(x => x.replace(/^\s*(•|●|\d+\.)\s*/, '')); }
    if (!st.length) warn.push('NO steps'); c += T('qs-steps', '<tbody>' + st.map((x, i) => `<tr><td>Step ${i + 1}</td><td class="has-text-align-left" data-align="left">${x}</td></tr>`).join('') + '</tbody>');
    // links
    const L = (a, b, u) => u ? `<tr><td>${a}</td><td><a href="${u}" target="_blank" rel="noopener"><strong>${b}</strong></a></td></tr>` : `<tr><td>${a}</td><td><strong>${b}</strong></td></tr>`;
    let lk = s.links; const kws = [...new Set([k, sh, ...(o.secs.map(x => (x.h.match(/^(.*?) (?:Overview|Selection Process)$/) || [])[1]).filter(Boolean))])].sort((a, b) => b.length - a.length);
    if (!lk) { lk = (by.links || []).flatMap(x => x.b).filter(b => b.cls === 'qs-links').flatMap(rowsOf).filter(r => r.length > 1 && !/join/i.test(plain(r[0])) && !/#qs-join/.test(r[1])).map(r => { let a = plain(r[0]); if (/official website/i.test(a)) a = 'Official Website'; else for (const w of kws) { const e = w.replace(/&/g, '&amp;'); const q = [w, e].find(v => a.startsWith(v + ' ')); if (q) { a = a.slice(q.length + 1); break; } } const m = r[1].match(/href="([^"]+)"/); return [a, plain(r[1]), m && m[1]]; }); }
    if (s.linkFix) lk = lk.map(x => x[0] in s.linkFix ? s.linkFix[x[0]] : x).filter(Boolean); if (s.linksTop) lk = s.linksTop.concat(lk);
    if (s.resTab) c += s.resTab; c += H(3, 'Important Links') + (s.widget || '') + T('qs-links', '<tbody>' + lk.map(x => L(...x)).join('') + L('Join <strong>WhatsApp Channel</strong>', 'Join Now', 'https://whatsapp.com/channel/0029VaxxbrREquiPoXTWM229#qs-join') + L('Join <strong>Telegram Channel</strong>', 'Join Now', 'https://t.me/quick_sarkari#qs-join') + '</tbody>');
    c += '</div>\n<!-- /wp:group -->\n\n';
    // tail
    const xt = (by.x || []).concat(by.top || []).filter(x => !(s.drop || []).some(r => r.test(x.h)));
    c += H(2, s.hiH || k + ': हिंदी में जानकारी') + P(s.hi) + H(2, sh + ': Other Details') + KV(s.other);
    xt.forEach(x => { if (x.h) c += H(3, x.h); c += x.b.map(b => b.raw).join(''); });
    if (s.related && s.related.length) c += H(3, 'Related Updates') + '<!-- wp:list -->\n<ul class="wp-block-list">' + s.related.map(x => { const q = _all.find(a => a.id === x[0]); if (!q) throw new Error('related id not published: ' + x[0]); return `<!-- wp:list-item -->\n<li><a href="https://quicksarkari.com/${q.s}/">${x[1]}</a></li>\n<!-- /wp:list-item -->`; }).join('\n') + '</ul>\n<!-- /wp:list -->\n\n';
    c += H(2, sh + ': FAQs') + T('qs-txt', '<tbody>' + s.faqs.map((q, i) => `<tr><td class="has-text-align-left" data-align="left"><strong>Q${i + 1}. ${q[0]}</strong><br>Ans. ${q[1]}</td></tr>`).join('') + '</tbody>');
    const d = new Date(Date.now() + 19800000);
    c += TXT(`<strong>Source:</strong> ${s.source} <strong>Last checked:</strong> ${z(d.getUTCDate())}.${z(d.getUTCMonth() + 1)}.${d.getUTCFullYear()}.`);
    c = slash(c); c = c.replace(/<!-- wp:table[^>]*-->\s*<figure[^>]*>(?:(?!<\/figure>)[\s\S])*?<td[^>]*>\s*<strong>Also (?:Read|Check)(?:(?!<\/td>)[\s\S])*<\/td><\/tr><\/tbody><\/table><\/figure>\s*<!-- \/wp:table -->/g, '').replace(/(?:<br>)?\s*<strong>Also (?:Read|Check)[\s\S]*?<\/a>\s*<\/strong>/g, ''); (s.fix || []).forEach(f => { if (!(f[0] instanceof RegExp) && !c.includes(f[0])) warn.push('fix miss: ' + f[0].slice(0, 40)); c = f[0] instanceof RegExp ? c.replace(f[0], f[1]) : c.split(f[0]).join(f[1]); });
    if (xt.length) warn.push('extras kept: ' + xt.map(x => x.h || '(none)').join(', '));
    return { h: c.trim(), warn };
  };
  window._up = async function (id, s) {
    window._sp = window._sp || {}; _sp[id] = s;
    const J = u => fetch(u, { headers: { 'X-WP-Nonce': _n } }).then(r => r.json());
    const p = await J('/wp-json/wp/v2/posts/' + id + '?context=edit&_fields=id,title,content,modified,categories,link');
    if (/हिंदी/.test(p.content.raw) && /FAQs/.test(p.content.raw) && !s.redo) return id + ' SKIP already full';
    const src = s.redo ? (window._bak[id]) : p.content.raw; (window._bak = window._bak || {})[id] = src;
    const { h, warn } = _build2(s.fresh ? '' : src, s); (window._h2 = window._h2 || {})[id] = h;
    const Ti = s.title || p.title.raw, plainT = Ti.replace(/&amp;/g, '&');
    let E = QS.lint(h, plainT, { kind: s.kind || 'job', cats: s.cats || p.categories, primary: s.primary || (s.cats || p.categories)[0], rootOk: s.rootOk, offline: s.offline });
    if (!s.title) E = E.filter(e => !/^Title length/.test(e)); if (!s.widget && /<script/.test(h) && !/<script/.test(src)) E.push('script');
    if (/\bqs-two\b/.test(h)) E.push('two left');
    if (warn.some(w => /^NO|bad|fix miss/.test(w))) E.push(...warn);
    if (E.length && !s.force || s.dry) return id + ' STOP ' + JSON.stringify(E) + ' W:' + JSON.stringify(warn);
    if (s.title && !s.seo) return id + ' STOP title needs seo';
    if (s.title || s.cats) { await QS.save(id, h, { title: Ti, seo: { desc: (s.seo || [])[1] || '-', kw: (s.seo || [])[2] || '' } }); if (s.cats) await QS.setCats(id, s.cats, s.primary || s.cats[0]); } else await QS.save(id, h, { small: true });
    if (s.seo) await _seo(id, s.seo[0], s.seo[1], s.seo[2]);
    let a = await J('/wp-json/wp/v2/posts/' + id + '?_fields=modified'); if (a.modified !== p.modified) { await QS.setmod(id, p.modified.replace('T', ' ')); a = await J('/wp-json/wp/v2/posts/' + id + '?_fields=modified&x=' + Date.now()); }
    return id + ' SAVED mod ' + (a.modified === p.modified ? 'kept' : p.modified + '->' + a.modified) + (warn.length ? ' W:' + warn.join('; ') : '') + (E.length ? ' FORCED ' + E.join('|') : '');
  };
})();
