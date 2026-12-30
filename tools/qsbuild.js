// QS Format builder (upgraded format, 23.12.2026). QSB.build(spec) -> block markup string.
window.QSB = (function () {
  const R = '<mark style="background-color:rgba(0, 0, 0, 0);color:#D92D20" class="has-inline-color"><strong>';
  const RE = '</strong></mark>';
  const red = s => R + s + RE;
  const H2 = t => `<!-- wp:heading {"className":"qs-h"} -->\n<h2 class="wp-block-heading qs-h">${t}</h2>\n<!-- /wp:heading -->\n\n`;
  const H3 = t => `<!-- wp:heading {"level":3,"className":"qs-h"} -->\n<h3 class="wp-block-heading qs-h">${t}</h3>\n<!-- /wp:heading -->\n\n`;
  const T = (cls, inner) => `<!-- wp:table {"hasFixedLayout":false,"className":"${cls}"} -->\n<figure class="wp-block-table ${cls}"><table>${inner}</table></figure>\n<!-- /wp:table -->\n\n`;
  const TXT = s => T('qs-txt', `<tbody><tr><td class="has-text-align-left" data-align="left">${s}</td></tr></tbody>`);
  const KV = (rows, head) => T('qs-kv', (head ? `<thead><tr><th>${head[0]}</th><th>${head[1]}</th></tr></thead>` : '') + '<tbody>' + rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td></tr>`).join('') + '</tbody>');
  const TB = (h, rows) => T('qs-tbl', '<thead><tr>' + h.map(x => `<th>${x}</th>`).join('') + '</tr></thead><tbody>' + rows.map(r => '<tr>' + r.map(x => `<td>${x}</td>`).join('') + '</tr>').join('') + '</tbody>');
  const P = s => `<!-- wp:paragraph -->\n<p>${s}</p>\n<!-- /wp:paragraph -->\n\n`;
  const L = (a, b, u) => u ? `<tr><td>${a}</td><td><a href="${u}" target="_blank" rel="noopener"><strong>${b}</strong></a></td></tr>` : `<tr><td>${a}</td><td><strong>${b}</strong></td></tr>`;
  const ST = a => T('qs-steps', '<tbody>' + a.map((s, i) => `<tr><td>Step ${i + 1}</td><td class="has-text-align-left" data-align="left">${s}</td></tr>`).join('') + '</tbody>');
  const JOIN = L('Join <strong>WhatsApp Channel</strong>', 'Join Now', 'https://whatsapp.com/channel/0029VaxxbrREquiPoXTWM229#qs-join') + L('Join <strong>Telegram Channel</strong>', 'Join Now', 'https://t.me/quick_sarkari#qs-join');
  const LIST = a => `<!-- wp:list -->\n<ul class="wp-block-list">` + a.map(x => `<!-- wp:list-item -->\n<li><a href="${x[0]}">${x[1]}</a></li>\n<!-- /wp:list-item -->`).join('\n') + `</ul>\n<!-- /wp:list -->\n\n`;
  // spec: {lu, k, intro, ov:[[h,v],[h,v],[h,v]], banner:[4 lines], overview:[[k,v]], dates:[[k,v]], fees:[[k,v]]|{head,rows}, feeNote,
  //  age, tables:[{title?,head,rows}], vacNote, patTitle, pattern:[{head,rows}], patNote, selTitle, sel:[[k,v]]|{head,rows}, stepsTitle, steps:[],
  //  links:[[label,btn,url]], hiH, hi, otherTitle, other:[[k,v]], related:[[url,text]], faqs:[[q,a]], source, extra:{afterSel:html}}
  function build(s) {
    let c = '';
    if (s.lu) c += TXT(`<strong>Latest Update (${s.luDate || ''}):</strong> ${s.lu}`.replace(' ():', ':'));
    c += P(`<strong><span style="text-decoration: underline;">${s.k}</span>:</strong> ${s.intro}`);
    c += `<!-- wp:group {"className":"qs-sj","layout":{"type":"default"}} -->\n<div class="wp-block-group qs-sj">`;
    c += T('qs-ov', `<tbody><tr>${s.ov.map(x => `<td>${x[0]}</td>`).join('')}</tr><tr>${s.ov.map(x => `<td>${x[1]}</td>`).join('')}</tr></tbody>`);
    c += T('qs-banner', '<tbody>' + s.banner.map(x => `<tr><td>${x}</td></tr>`).join('') + '<tr><td>WWW.QUICKSARKARI.COM</td></tr></tbody>');
    c += H2(s.k + ' Overview');
    c += KV(s.overview);
    c += H2('Important Dates');
    c += Array.isArray(s.dates) ? KV(s.dates, ['Event', 'Date']) : TB(s.dates.head, s.dates.rows);
    c += H3('Application Fees');
    c += Array.isArray(s.fees) ? KV(s.fees, ['Category', 'Fee']) : TB(s.fees.head, s.fees.rows);
    if (s.feeNote) c += TXT(s.feeNote);
    c += H3('Age Limit, Vacancy Details, and Qualification');
    c += TXT(`<strong>Age Limit</strong>: ${s.age} (Use <a href="https://quicksarkari.com/age-calculator/" target="_blank" rel="noopener">Age Calculator</a>).`);
    (s.tables || []).forEach(t => { if (t.title) c += H3(t.title); c += TB(t.head, t.rows); });
    if (s.vacNote) c += TXT(s.vacNote);
    if (s.pattern && s.pattern.length) {
      c += H3(s.patTitle || (s.short || s.k) + ' Exam Pattern');
      s.pattern.forEach(t => { c += TB(t.head, t.rows); });
      if (s.patNote) c += TXT(s.patNote);
    }
    c += H3(s.selTitle || (s.short || s.k) + ' Selection Process');
    c += Array.isArray(s.sel) ? KV(s.sel, ['Stage', 'Details']) : TB(s.sel.head, s.sel.rows);
    c += H3(s.stepsTitle);
    c += ST(s.steps);
    c += H3('Important Links');
    if (s.widget) c += s.widget; // user 29.12: search box goes between the Important Links heading and its table (below the WhatsApp follow box)
    c += T('qs-links', '<tbody>' + s.links.map(x => L(x[0], x[1], x[2])).join('') + JOIN + '</tbody>');
    c += '</div>\n<!-- /wp:group -->\n\n';
    c += H2(s.hiH);
    c += P(s.hi);
    c += H2((s.short || s.k) + ': Other Details');
    c += KV(s.other);
    if (s.related && s.related.length) c += H3('Related Updates') + LIST(s.related);
    c += H2((s.short || s.k) + ': FAQs') + T('qs-txt', '<tbody>' + s.faqs.map((q, i) => `<tr><td class="has-text-align-left" data-align="left"><strong>Q${i + 1}. ${q[0]}</strong><br>Ans. ${q[1]}</td></tr>`).join('') + '</tbody>');
    c += TXT(`<strong>Source:</strong> ${s.source} <strong>Last checked:</strong> ${s.checked || (()=>{const d=new Date(Date.now()+19800000);return String(d.getUTCDate()).padStart(2,'0')+'.'+String(d.getUTCMonth()+1).padStart(2,'0')+'.'+d.getUTCFullYear()})()}.`);
    return c.trim();
  }
  // tail only (Hindi, Other Details, Related, FAQs, Source) for posts already in the 22.12 layout
  function tail(s) {
    let c = '';
    c += H2(s.hiH); c += P(s.hi);
    c += H2((s.short || s.k) + ': Other Details'); c += KV(s.other);
    if (s.related && s.related.length) c += H3('Related Updates') + LIST(s.related);
    c += H2((s.short || s.k) + ': FAQs') + T('qs-txt', '<tbody>' + s.faqs.map((q, i) => `<tr><td class="has-text-align-left" data-align="left"><strong>Q${i + 1}. ${q[0]}</strong><br>Ans. ${q[1]}</td></tr>`).join('') + '</tbody>');
    c += TXT(`<strong>Source:</strong> ${s.source} <strong>Last checked:</strong> ${s.checked}.`);
    return c.trim();
  }
  // links of a post's raw content (for reuse)
  function hrefs(raw) { return [...new Set([...raw.matchAll(/href="([^"]+)"/g)].map(m => m[1]))].filter(u => !/whatsapp\.com|t\.me\/quick_sarkari|age-calculator/.test(u)); }
  function text(raw) { return raw.replace(/<!--[^>]*-->/g, '').replace(/<(tr)[^>]*>/g, '\n').replace(/<\/t[dh]>/g, ' | ').replace(/<a [^>]*href="([^"]+)"[^>]*>/g, '[$1] ').replace(/<[^>]+>/g, '').replace(/\n\s*\n+/g, '\n'); }
  return { build, tail, hrefs, text, red };
})();
