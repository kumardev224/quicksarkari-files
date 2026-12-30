// QuickSarkari post helper — load in the quicksarkari.com wp-admin tab:
//   eval(await fetch('https://raw.githubusercontent.com/kumardev224/quicksarkari-files/main/tools/qs.js?'+Date.now()).then(r=>r.text()))
// Gives window.QS with: lint(content,title,opts), save(id,content,{small}), tg(text), paras(keyword)
// Every rule here comes from DK Malik's standing instructions. Run lint before EVERY save, tg check before EVERY alert.
(function () {
  const N = () => ({ 'X-WP-Nonce': window._n });
  const strip = s => s.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
  const QS = {};

  // ---------- content rules ----------
  QS.lint = function (c, title, o = {}) {
    // o.kind: 'new-job' | 'update' | 'result' | 'admit' ; o.cats: [ids]
    const E = [];
    // Full check is mandatory: title + kind + cats must always be passed (20 Dec 2026 — rules were being skipped when lint ran on content only)
    if (!title) E.push('LINT CALLED WITHOUT TITLE — pass the title so title rules are checked.');
    if (!o.kind) E.push('LINT CALLED WITHOUT o.kind — pass new-job / update / admit / result.');
    if (!o.cats) E.push('LINT CALLED WITHOUT o.cats — pass the category ids so category rules are checked.');
    // short notice: details must be filled from previous notifications, never placeholders (rule 14 Dec 2026)
    const ph = (strip(c).match(/As per (the )?detailed notification|Check Notification|To be updated|Will be updated/gi) || []);
    if (ph.length && !/previous/i.test(strip(c))) E.push('Placeholder text found (' + ph[0] + ') — fill fees / age / qualification / selection from the previous notification of the same organisation and say so.');
    if (/As per detailed notification<\/td>|<td>As per detailed notification/i.test(c)) E.push('A table cell only says "As per detailed notification" — fill it from the previous notification.');
    // "Available Soon" must link to WhatsApp / Telegram channel, never bare text
    (c.match(/<td>(?:<strong>)?Available Soon(?:<\/strong>)?<\/td>/gi) || []).forEach(() => E.push('"Available Soon" without a link — link it to the WhatsApp / Telegram channel.'));
    // categories: direct new jobs must have Latest Jobs (3) unless deputation/contract/walk-in/apprentice/offline-only
    // apprentice / contract / walk-in posts with 50+ vacancies also go in Latest Jobs (3) so they show on the home page (rule 20 Dec 2026)
    if (o.cats && o.cats.length && o.primary === undefined) E.push('Pass o.primary (Rank Math primary category) — it must be set with every category change.');
    if (/Also\s*(Read|Check)/i.test(c||'')) E.push('Remove all "Also Read / Also Check" links (user rule — never keep them when updating).');
    const d = new DOMParser().parseFromString(c, 'text/html');
    const grp = c.indexOf('<!-- wp:group');
    const before = grp > 0 ? c.slice(0, grp) : '';
    const paras = (before.match(/<p[\s>]/g) || []).length;
    if (paras !== 1) E.push('Intro must be ONE paragraph before the qs-sj group (found ' + paras + ').');
    if (!/qs-sj/.test(c)) E.push('Post is not in the qs-sj group layout.');
    if (!/className":"qs-ov"/.test(c)) E.push('Top summary table (qs-ov) missing.');
    if (!/className":"qs-banner"/.test(c)) E.push('Banner (qs-banner) missing.');
    if (/className":"qs-two"/.test(c)) E.push('Old qs-two date/fee box still present — convert to Event/Date + Category/Fee tables.');
    if (/^\s*-{3,}\s*$/m.test(strip(c)) || /<hr/i.test(c)) E.push('Separator line (---/<hr>) not allowed.');
    if (/Also Read/i.test(c)) E.push('"Also Read" links must be removed.');
    // overview official website plain text
    d.querySelectorAll('figure.qs-kv tr').forEach(tr => {
      const t = tr.cells[0] && strip(tr.cells[0].innerHTML);
      if (t === 'Official Website' && tr.cells[1] && tr.cells[1].querySelector('a')) E.push('Overview "Official Website" must be plain text, not a link.');
    });
    // important dates: no notice-release rows
    const dt = [...d.querySelectorAll('figure.qs-kv')].find(f => /Event/.test(f.querySelector('thead') ? f.querySelector('thead').textContent : ''));
    if (dt) dt.querySelectorAll('tbody tr').forEach(tr => {
      const ev = strip(tr.cells[0].innerHTML);
      if (/(notice|press note|corrigendum|schedule released|released\b|extension notice|court order|circular)/i.test(ev) && !/admit|result|answer key|exam city|apply/i.test(ev.replace(/notice/i,'')))
        E.push('Important Dates row "' + ev + '" is a notice-release date — remove it (only real events).');
      if (/\(Out\)/i.test(ev)) E.push('Important Dates row "' + ev + '" — per-paper "(Out)" rows go only in Important Links.');
      const v = tr.cells[1] ? strip(tr.cells[1].innerHTML) : '';
      if (/^(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}$/i.test(v)) E.push('Vague date "' + v + '" — use an exact date.');
    });
    // vacancy section must exist (never delete) and Post Name cells clean
    if (!/Age Limit, Vacancy Details, and Qualification/.test(c) && /(new-job|update)/.test(o.kind||'')) E.push('Vacancy section "Age Limit, Vacancy Details, and Qualification" missing — never delete it.');
    const vt = [...d.querySelectorAll('figure.qs-tbl')].find(f => /Post Name/.test(f.textContent.slice(0, 60)));
    if (vt) {
      const rows = [...vt.querySelectorAll('tbody tr')];
      rows.forEach(tr => {
        const pn = strip(tr.cells[0].innerHTML);
        if (pn !== 'Total' && /(level\s*\d|post code|\(\d{3,}|advt|\bpay\b|\(\s*\d{5}\s*\))/i.test(pn)) E.push('Post Name cell has extras: "' + pn + '" — name only.');
        const vc = tr.cells[1] ? strip(tr.cells[1].innerHTML) : '';
        if (/[A-Za-z]/.test(vc) && !/^(various|-|notify later)$/i.test(vc)) E.push('Vacancy cell must be a number only: "' + vc + '".');
      });
      const real = rows.filter(tr => strip(tr.cells[0].innerHTML) !== 'Total');
      if (real.length === 1 && rows.length > 1) E.push('Single post — remove the Total row.');
    }
    // important links
    const lk = d.querySelector('figure.qs-links');
    if (!lk) E.push('Important Links table missing.');
    else {
      const rows = [...lk.querySelectorAll('tr')].map(tr => strip(tr.innerHTML));
      const n = rows.length;
      if (!(/WhatsApp/i.test(rows[n - 2] || '') && /Telegram/i.test(rows[n - 1] || ''))) E.push('Important Links must END with WhatsApp then Telegram join rows.');
      if (/answer key/i.test(title || '') && !/rank-calculator/.test(c) && !(o && o.offline)) E.push('Answer key post (online CBT with response sheet link): add the Marks Calculator row (https://quicksarkari.com/rank-calculator/). Offline/OMR exams with a PDF key: pass {offline:true} and add NO calculator.');
      if (lk.querySelector('thead')) E.push('Important Links must have no header row.');
      lk.querySelectorAll('a').forEach(a => { if (/^(download|click here)$/i.test(a.textContent.trim())) E.push('Link text "' + a.textContent.trim() + '" — use Notification / organisation name etc.'); });
      const ia = rows.findIndex(r => /apply online/i.test(r));
      if (ia === 0) E.push('Apply Online must not be the first row — notice / notification first, then the apply link.');
    }
    // spaces around slash in visible text
    const vis = strip(c.replace(/<a [^>]*>[\s\S]*?<\/a>/g, ' ').replace(/https?:\/\/\S+/g, ' '));
    const sl = (vis.match(/\S*[A-Za-z\)]\/[A-Za-z\(]\S*/g) || []).filter(w => !/\d/.test(w) && !/^(N\/A|n\/a)$/.test(w));
    if (sl && sl.length) E.push('Put spaces around "/" (found ' + sl.slice(0, 5).join(' ') + ').');
    // title
    if (title) {
      const L = title.length;
      if (L < 80 || L > 102) E.push('Title length ' + L + ' (aim 85–100).');
      if (o.kind === 'new-job') {
        if (!/Notification Out/i.test(title)) E.push('New job title must say "Notification Out".');
        if (!/Apply (Online|Offline)|Walk-?in/i.test(title)) E.push('New job title must include "Apply Online" (or "Apply Offline" / "Walk-in").');
      }
    }
    if (o.cats) {
      if (o.cats.includes(15)) E.push('Trending News (15) is excluded from Daily Updates — do not use it for update posts.');
      // 20 Dec 2026: EVERY job post (incl. deputation / contract / walk-in / apprentice / offline) also goes in Latest Jobs (3); own category stays primary
      if (o.kind === 'new-job' && !o.cats.includes(3)) E.push('Every job post must also be in Latest Jobs (3) so it shows on the home page (own category stays primary).');
      // 20 Dec 2026 (QS Format update): exam city intimation / city slip updates also go in Admit Card (4), Admit Card primary
      if (/exam city|city (intimation|slip)/i.test(title || '') && (!o.cats.includes(4) || o.primary !== 4)) E.push('Exam city / city slip update: add Admit Card (4) and make it the Rank Math primary so it shows on the home page.');
    }
    // user rule 23.12.2026: Official Website / Apply rows must open the org's vacancy / recruitment / result page, not the bare homepage
    (c.match(/<tr><td>[\s\S]*?<\/td><td>[\s\S]*?<\/td><\/tr>/g) || []).forEach(row => {
      const lab = (row.match(/<tr><td>([\s\S]*?)<\/td>/) || [])[1].replace(/<[^>]+>/g, '').trim();
      const h = (row.match(/href="(https?:\/\/[^"]+)"/) || [])[1];
      if (h && /Official Website|Apply Online|Apply Link/i.test(lab) && /^https?:\/\/[^\/]+\/?$/.test(h) && !(o.rootOk || []).some(d => h.includes(d)))
        E.push('"' + lab + '" links to the bare homepage ' + h + ' — use the vacancy / recruitment / result page (or pass rootOk:["domain"] if the homepage IS the portal).');
    });
    return E;
  };

  // ---------- saving ----------
  // small:true  -> date-preserving save (snippet 36 qs_conv), for link fill-ins / typo / format fixes
  // small:false -> normal REST save (changes "Updated" time) — only for real updates (new stage, new result, date change)
  QS.save = async function (id, content, { small = false, title, extra, seo } = {}) {
    // user 29.12.2026: a title change must ALWAYS update the Rank Math meta title + description too
    if (title && !(seo && seo.desc)) throw new Error('Title change needs {seo:{desc, kw}} — update the meta title and description in the same save.');
    if (small) {
      if (title || extra) throw new Error('Small save cannot change title/categories (would bump date). Use REST for real updates.');
      const cur = (await fetch('/wp-json/wp/v2/posts/' + id + '?context=edit&_fields=content', { headers: N() }).then(r => r.json())).content.raw;
      const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(cur));
      const sha = [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
      const r = await fetch('/wp-admin/admin-ajax.php', { method: 'POST', body: new URLSearchParams({ action: 'qs_conv', op: 'save', id, content, sha, _n: window._n }) }).then(r => r.json());
      if (!r.success) throw new Error('qs_conv save failed: ' + JSON.stringify(r));
    } else {
      const body = Object.assign({ content }, title ? { title } : {}, extra || {});
      const r = await fetch('/wp-json/wp/v2/posts/' + id, { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, N()), body: JSON.stringify(body) }).then(r => r.json());
      if (!r.id) throw new Error('REST save failed: ' + JSON.stringify(r).slice(0, 300));
    }
    const link = (await fetch('/wp-json/wp/v2/posts/' + id + '?_fields=link,modified', { headers: N() }).then(r => r.json()));
    if (title && seo) await window._seo(id, title, seo.desc, seo.kw || '');
    // user 29.12.2026: clear the page cache after each update (LiteSpeed Toolbox > Purge by URL: post + home + daily updates)
    try { link.purged = await QS.purge([link.link, location.origin + '/', location.origin + '/daily-govt-job-updates/']); } catch (e) { link.purged = 'FAILED ' + e.message; }
    return link;
  };
  // LiteSpeed purge by URL list (works on quicksarkari.com wp-admin tab); returns HTTP status
  QS.purge = async function (urls) {
    urls = [].concat(urls);
    // user check 30.12.2026: always purge the home page and the Daily Updates page with any post purge
    for (const u of ['/', '/daily-govt-job-updates/']) if (!urls.some(x => x.replace(/^https?:\/\/[^/]+/, '') === u)) urls.push(location.origin + u);
    const t = await fetch('/wp-admin/admin.php?page=litespeed-toolbox', { credentials: 'include' }).then(r => r.text());
    const f = [...new DOMParser().parseFromString(t, 'text/html').querySelectorAll('form')].find(f => f.querySelector('input[name=LSCWP_CTRL][value=PURGE_BY]'));
    if (!f) throw new Error('LiteSpeed purge form not found');
    const fd = new FormData();
    fd.append('LSCWP_CTRL', 'PURGE_BY'); fd.append('LSCWP_NONCE', f.querySelector('input[name=LSCWP_NONCE]').value);
    fd.append('_wp_http_referer', '/wp-admin/admin.php?page=litespeed-toolbox'); fd.append('purgeby', '3');
    fd.append('purgebylist', urls.map(u => u.replace(/^https?:\/\/[^/]+/, '')).join('\n'));
    return (await fetch('/wp-admin/admin.php?page=litespeed-toolbox', { method: 'POST', body: fd, credentials: 'include' })).status;
  };

  // restore "Updated" time (local Y-m-d H:i:s) without touching anything else
  QS.setmod = async function (id, m) {
    const r = await fetch('/wp-admin/admin-ajax.php', { method: 'POST', body: new URLSearchParams({ action: 'qs_conv', op: 'setmod', id, modified: m, _n: window._n }) }).then(r => r.json());
    if (!r.success) throw new Error('setmod failed ' + JSON.stringify(r));
    return r.data;
  };
  // after a REAL update: confirm the Updated time actually moved (some posts don't bump on REST save)
  QS.ensureBumped = async function (id) {
    const p = await fetch('/wp-json/wp/v2/posts/' + id + '?_fields=modified', { headers: N() }).then(r => r.json());
    const now = new Date(Date.now() + 5.5 * 3600e3).toISOString().slice(0, 19).replace('T', ' ');
    if ((Date.now() + 5.5 * 3600e3) - Date.parse(p.modified + 'Z') > 10 * 60e3) return QS.setmod(id, now);
    return { modified: p.modified };
  };

  // ---------- Paras exam page lookup ----------
  // parasmocktest.com/exams pages (checked 16 Dec 2026 — re-check the /exams page when a new exam may have been added)
  // ---------- Hub-and-spoke exam tags (18 Dec 2026) ----------
  // Every post published/updated must be tagged: QS.autoTag(id, title). Tags never change the modified date.
  QS.examRx = [["ssc-cgl", "\\bSSC CGL\\b|Combined Graduate Level", ""], ["ssc-chsl", "\\bSSC CHSL\\b|Combined Higher Secondary", ""], ["ssc-gd", "\\bSSC GD\\b|GD Constable", "Delhi Police"], ["ssc-mts", "\\bSSC MTS\\b|SSC.{0,20}Havaldar", "UPSSSC"], ["ssc-cpo", "\\bSSC CPO\\b|Delhi Police (SI|Sub Inspector)", ""], ["ssc-je", "\\bSSC JE\\b|SSC Junior Engineer", ""], ["ssc-stenographer", "\\bSSC Steno", ""], ["ssc-selection-post", "SSC Selection Post|SSC Phase[- ]", ""], ["ssc-jht", "\\bSSC (JHT|CHT)\\b|SSC.*Hindi Translator", ""], ["delhi-police-constable", "Delhi Police (Constable|Head Constable|HC|Driver|MTS)", ""], ["rrb-ntpc", "\\bRRB NTPC\\b", ""], ["rrb-group-d", "\\b(RRB|RRC|Railway) Group[- ]D\\b", ""], ["rrb-alp", "\\bRRB ALP\\b|Assistant Loco Pilot", ""], ["rrb-je", "\\bRRB JE\\b|RRB Junior Engineer", ""], ["rrb-technician", "\\bRRB Technician", ""], ["rrb-section-controller", "RRB Section Controller", ""], ["rrb-station-master", "RRB Station Master", ""], ["rrb-paramedical", "RRB Paramedical", ""], ["rrb-ministerial", "RRB Ministerial|Isolated Categor", ""], ["rpf-constable", "\\bRPF\\b", ""], ["upsc-cse", "UPSC (CSE|Civil Services|IAS)|UPSC Prelims|IAS (Prelims|Mains)", "NHAI|Forest"], ["upsc-nda", "\\bNDA\\b", ""], ["upsc-cds", "\\bCDS\\b", ""], ["upsc-capf", "UPSC CAPF|CAPF AC|CAPF Assistant Commandant", ""], ["upsc-ese", "UPSC ESE|Engineering Services|\\bIES\\b", ""], ["upsc-cms", "UPSC CMS|Combined Medical Services", ""], ["upsc-epfo", "UPSC EPFO|EPFO (APFC|EO|AO|Personal Assistant)|APFC", ""], ["upsssc-pet", "\\bUP ?PET\\b|UPSSSC PET", ""], ["up-lekhpal", "Lekhpal", "UKSSSC|Uttarakhand"], ["upsssc-junior-assistant", "UPSSSC Junior Assistant", ""], ["hssc-cet", "\\bHSSC CET\\b|Haryana CET\\b|CET Group[- ](C|D)", "Mock"], ["haryana-police", "Haryana Police|HSSC (Police|Constable)", ""], ["htet", "\\bHTET\\b", ""], ["ctet", "\\bCTET\\b", ""], ["uptet", "\\bUPTET\\b|UP TET\\b", ""], ["reet", "\\bREET\\b", ""], ["kvs-nvs", "KVS NVS|NVS Non-Teaching|KVS.{0,30}(PGT|TGT|PRT|Tier)", "Admission|Contract|Lottery|Balvatika|JNVST"], ["up-police-constable", "UP Police Constable", ""], ["up-police-si", "UP Police (SI|Sub Inspector)", ""], ["punjab-police-constable", "Punjab Police Constable", ""], ["ibps-po", "IBPS PO\\b", ""], ["ibps-clerk", "IBPS Clerk", ""], ["ibps-rrb", "IBPS RRB", ""], ["ibps-so", "IBPS SO\\b|IBPS Specialist", ""], ["sbi-po", "SBI PO\\b|SBI Probationary", ""], ["sbi-clerk", "SBI Clerk|SBI Junior Associate", ""], ["rbi-grade-b", "RBI Grade[- ]B", ""], ["rbi-assistant", "RBI Assistant", ""], ["ugc-net", "UGC NET", "CSIR"], ["rajasthan-cet", "Rajasthan CET|RSSB CET|RSMSSB CET", ""], ["rajasthan-police-constable", "Rajasthan Police Constable", ""], ["bihar-police-constable", "Bihar Police Constable|CSBC", ""], ["agniveer", "Agniveer|Agnipath", "Navy|Air Force|Vayu|IAF"], ["afcat", "\\bAFCAT\\b", ""], ["india-post-gds", "\\bGDS\\b|Gramin Dak", ""], ["cuet-ug", "CUET UG|CUET \\(UG\\)", ""], ["neet-ug", "NEET UG|NEET \\(UG\\)|NEET 20\\d\\d\\b", "AFMS"], ["jee-main", "JEE Main", "Scribe|TES Scheme"]];
  QS.boardRx = {"ssc": "\\bSSC\\b", "rrb": "\\bRRB\\b|\\bRPF\\b", "upsc": "\\bUPSC\\b", "upsssc": "\\bUPSSSC\\b|\\bUP ?PET\\b|\\bUP Lekhpal", "hssc": "\\bHSSC\\b|Haryana Police", "ibps": "\\bIBPS\\b", "sbi": "\\bSBI\\b", "dsssb": "\\bDSSSB\\b", "psssb": "\\bPSSSB\\b", "rssb": "\\bRSSB\\b|\\bRSMSSB\\b|Rajasthan CET|Rajasthan Patwari"};
  QS.examTagsFor = function (title) {
    const t = title.replace(/<[^>]+>/g, ' ');
    const ex = QS.examRx.filter(([s, inc, exc]) => new RegExp(inc, 'i').test(t) && !(exc && new RegExp(exc, 'i').test(t))).map(x => x[0]);
    const bx = { rrb: 'IBPS', upsssc: 'UKSSSC|Uttarakhand', upsc: 'NHAI' };
    const bd = Object.entries(QS.boardRx).filter(([g, rx]) => new RegExp(rx).test(t) && !(bx[g] && new RegExp(bx[g]).test(t))).map(([g]) => g + '-board');
    return ex.concat(bd);
  };
  QS.autoTag = async function (id, title, extra = []) {
    const slugs = [...new Set(QS.examTagsFor(title).concat(extra))];
    if (!slugs.length) return { id, tags: [], note: 'No exam/board tag matched - create one if this is a recurring exam.' };
    const tags = await fetch('/wp-json/wp/v2/tags?per_page=100&slug=' + slugs.join(','), { headers: N() }).then(r => r.json());
    const ids = tags.map(t => t.id);
    const r = await fetch('/wp-json/qs/v1/exam-tag', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, N()), body: JSON.stringify({ ids: [id], add: ids }) }).then(r => r.json());
    return { id, tags: r[id] || r };
  };

  // Paras exam pages (from parasmocktest.com/exams, 23.12.2026) → label used in the Telegram line "✅ <Exam> Mock Tests 👇"
  QS.parasNames = {'hssc':'HSSC','allahabad-high-court':'Allahabad High Court','bhel':'BHEL','bsf-constable-tradesman':'BSF Constable Tradesman','cat':'CAT','cisf':'CISF','computer':'Computer','concor':'CONCOR','ctet':'CTET','current-affairs':'Current Affairs','dsssb':'DSSSB','gims-greater-noida':'GIMS Greater Noida','hartron-deo':'HARTRON DEO','haryana-gk':'Haryana GK','htet':'HTET','indian-coast-guard-cgept':'Indian Coast Guard','isro':'ISRO','krcl':'KRCL','mp-high-court-assistant-grade-iii':'MP High Court Assistant','ncl':'NCL','ncrtc':'NCRTC','punjab-haryana-high-court-clerk':'Punjab & Haryana High Court Clerk','rrb-ntpc-graduate':'RRB NTPC Graduate','rrb-ntpc-undergraduate':'RRB NTPC Undergraduate','rrb-station-master':'RRB Station Master','rrb-group-d':'RRB Group D','rpsc-ras':'RPSC RAS','rrb-je':'RRB JE','rrb-paramedical':'RRB Paramedical','rrb-technician':'RRB Technician','rssb':'RSSB','skau-kurukshetra':'SKAU Kurukshetra','ssc-chsl':'SSC CHSL','ssc-cpo':'SSC CPO','ssc-gd':'SSC GD','ssc-je':'SSC JE','ssc-mts':'SSC MTS','supreme-court-of-india':'Supreme Court','typing-test':'Typing','up-police':'UP Police','upessc-prt':'UPESSC PRT','uppsc-pcs':'UPPSC PCS','upsc-epfo':'UPSC EPFO','upsssc':'UPSSSC','bel':'BEL','rrb-ministerial-isolated':'RRB Ministerial & Isolated','ssc-cgl':'SSC CGL','ugc-net':'UGC NET','english':'English','maths':'Maths','reasoning':'Reasoning','general-awareness':'General Awareness','general-science':'General Science','hindi':'Hindi'};
  // subject-only pages are never auto-matched from a post
  QS.parasSlugs = Object.keys(QS.parasNames).filter(s => !['computer','current-affairs','haryana-gk','typing-test','english','maths','reasoning','general-awareness','general-science','hindi'].includes(s));
  // Relevance map (user rule 24.12.2026): pick the most relevant Paras exam for every update — by exam, board,
  // state, centre/state level, profession or eligibility. NEVER the home page (user rule 25.12.2026): fallback is /exams/current-affairs.
  // Order matters: most specific first. Each entry: [regex on " teaser + post url " (lowercase, words), slug].
  QS.parasRel = [
    [/ coast guard | cgept | navik | yantrik /, 'indian-coast-guard-cgept'],
    [/ supreme court /, 'supreme-court-of-india'],
    [/ allahabad high court | allahabad hc | up hjs /, 'allahabad-high-court'],
    [/ mp high court | madhya pradesh high court /, 'mp-high-court-assistant-grade-iii'],
    [/ (punjab (and |& )?haryana|p h|phhc) high court | sssc |(punjab|haryana).{0,40}(district|subordinate|sessions) court|(district|subordinate) courts?.{0,40}(punjab|haryana)/, 'punjab-haryana-high-court-clerk'],
    [/ skau | shri krishna ayush /, 'skau-kurukshetra'],
    [/ hartron /, 'hartron-deo'],
    [/ gims /, 'gims-greater-noida'],
    [/ isro | vssc | sdsc | ursc | lpsc | iprc /, 'isro'],
    [/ bhel /, 'bhel'],
    [/ bel | bharat electronics /, 'bel'],
    [/ ugc net | csir net | net jrf | ugc csir /, 'ugc-net'],
    [/ concor /, 'concor'],
    [/ ncrtc | namo bharat | rrts | metro rail /, 'ncrtc'],
    [/ konkan railway | krcl /, 'krcl'],
    [/ ncl | northern coalfields | coal india | coalfields | secl | wcl | mcl | bccl | ccl | ecl | nmdc | moil /, 'ncl'],
    [/ cisf /, 'cisf'],
    [/ ibps | sbi | rbi | nabard | sidbi | bank | insurance | lic | uiic | niacl | nicl | oicl | gic /, 'rrb-ntpc-graduate'],
    [/ (bsf|crpf|itbp|ssb|cisf|assam rifles) .{0,40}(tradesman|tradesmen) /, 'bsf-constable-tradesman'],
    [/ epfo | esic .{0,20}(udc|ssa|steno)/, 'upsc-epfo'],
    [/ ctet /, 'ctet'],
    [/ htet | (haryana|hpsc|hssc).{0,40}(teacher|pgt|tgt|prt|jbt|lecturer) /, 'htet'],
    [/ upessc | uptet | up tet | (up|uttar pradesh).{0,30}(prt|tgt|pgt|assistant teacher|shikshak) /, 'upessc-prt'],
    [/ rpsc ras | ras pre | ras mains | rpsc /, 'rpsc-ras'],
    [/ rssb | rsmssb | rajasthan (cet|patwari|police|staff|vdo|ldc|jen) | rajasthan .{0,30}(recruitment|bharti) /, 'rssb'],
    // user 29.12.2026: PCS page ONLY for state civil services / PCS-type exams — never just because the board is a PSC (WBPSC Clerkship got PCS)
    [/ pcs | cce | combined (state|competitive) | state (civil )?services? (exam|examination|pre|prelims|mains)| civil services | wbcs | ras /, 'uppsc-pcs'],
    [/ up police | uppbpb | uttar pradesh police /, 'up-police'],
    [/ upsssc | up pet | uppet | lekhpal | uttar pradesh .{0,30}(subordinate|vdo|gram vikas)/, 'upsssc'],
    [/ dsssb | dda | delhi development | delhi (govt|government|subordinate) | ndmc | mcd /, 'dsssb'],
    [/ hssc | haryana (cet|police|gram sachiv|patwari|clerk|staff)| hpsc | haryana .{0,30}(recruitment|bharti|vacancy) /, 'hssc'],
    [/ rrb ntpc .{0,20}(undergraduate|ug)| ntpc ug | ntpc undergraduate | cen 0?6 2024 /, 'rrb-ntpc-undergraduate'],
    [/ ministerial | isolated /, 'rrb-ministerial-isolated'],
    [/ rrb ntpc | ntpc graduate | section controller /, 'rrb-ntpc-graduate'],
    [/ station master /, 'rrb-station-master'],
    [/ rrb je | railway (je|junior engineer)| depot material superintendent | chemical .{0,10}metallurgical assistant /, 'rrb-je'],
    [/ rrb (technician|alp)| assistant loco pilot | rrb .{0,20}technician /, 'rrb-technician'],
    [/ rrb paramedical | railway paramedical /, 'rrb-paramedical'],
    [/ rrb group d | group d | level 1 | rrc .{0,40}(group d|level 1|apprentice)| railway apprentice | (nr|cr|wr|er|sr|ner|ecr|nfr|swr|secr|scr|wcr|ncr|ser|nwr|ecor) apprentice | rrc /, 'rrb-group-d'],
    [/ ssc gd | gd constable | general duty constable | assam rifles | (bsf|crpf|itbp|ssb|capf) .{0,20}constable | agniveer | delhi police (constable|head constable|driver)/, 'ssc-gd'],
    [/ ssc cpo | delhi police (si|sub inspector)| capf (si|sub inspector)| (police|sub) inspector | police si /, 'ssc-cpo'],
    [/ ssc je | junior engineer | (je|jen) (civil|electrical|mechanical)| sub engineer /, 'ssc-je'],
    [/ ssc mts | multi tasking | havaldar | mts /, 'ssc-mts'],
    [/ ssc cgl | cgl /, 'ssc-cgl'],
    [/ ssc chsl | ssc (steno|stenographer|selection post|jht)| ldc | udc | junior assistant | lower division (clerk|assistant) | upper division clerk | clerk | clerks | clerkship | lda /, 'ssc-chsl'],
    // user 29.12.2026: any other railway update gets a railway page, never Current Affairs
    [/ rrb | rrc | railway | railways /, 'rrb-ntpc-graduate'],
    [/ cat | iim cat /, 'cat'],
    [/ npcil | nuclear power | barc | stipendiary trainee /, 'rrb-technician'],
    [/ deled | d el ed | b ed | bed admission /, 'ctet'],
    [/ (nurse|nursing|pharmacist|lab (technician|assistant)|radiographer|x ray|paramedical|ecg|dialysis|ot technician|optometrist|physiotherapist)/, 'rrb-paramedical'],
    [/ (constable|warder|jail prahari|fireman|home guard)/, 'ssc-gd'],
    [/ (apprentice|iti|trade apprentice|technician|operator trainee|fitter|electrician|machinist|welder)/, 'rrb-technician'],
    [/ (engineer|diploma|graduate engineer|executive trainee|je )/, 'ssc-je'],
    [/ (stenographer|steno|typist|data entry|deo|computer operator)/, 'typing-test'],
    [/ (court|high court|judicial|judiciary)/, 'supreme-court-of-india'],
    [/ (teacher|tgt|pgt|prt|lecturer|tet |tre |shikshak|adhyapak)/, 'ctet'],
    // level-based fallbacks (user 29.12.2026: match the job level — a 10th level job must get a 10th level exam)
    [/ (10th|matric|matriculation|peon|chowkidar|orderly|sweeper|safaiwala|mali|gardener|attendant|helper|khalasi|class iv|group c staff|cook|driver|watchman|multi tasking)/, 'ssc-mts'],
    [/ (accountant|auditor|assistant section officer|aso|tax assistant|inspector|graduate level|assistant manager|office assistant|assistant)/, 'ssc-cgl'],
    [/ (12th|10 2|intermediate|higher secondary)/, 'ssc-chsl']
  ];
  QS.paras = function (kw) {
    const k = ' ' + kw.toLowerCase().replace(/https?:\/\/quicksarkari\.com\//g, ' ').replace(/[^a-z0-9]+/g, ' ') + ' ';
    for (const [rx, sl] of QS.parasRel) if (rx.test(k)) return 'https://parasmocktest.com/exams/' + sl;
    // whole-word match: every word of the slug must appear as a word ("cat" must not match "certificate")
    const hit = QS.parasSlugs.filter(s => s.split('-').every(w => k.includes(' ' + w + ' ')));
    hit.sort((a, b) => b.length - a.length);
    // user rule 25.12.2026: NEVER the home page — fall back to the general Current Affairs page
    return 'https://parasmocktest.com/exams/' + (hit.length ? hit[0] : 'current-affairs');
  };
  QS.parasLabel = function (url) {
    const m = /\/exams\/([a-z0-9-]+)/.exec(url || '');
    return m && QS.parasNames[m[1]] ? QS.parasNames[m[1]] + ' Mock Tests' : 'All Exams Mock Tests';
  };

  // Find existing posts by TITLE (WP search ranks content matches first — always use this before writing a new post)
  QS.find = async function (q) {
    if (!window._qsIdx) {
      const all = [];
      for (let pg = 1; pg < 60; pg++) {
        const r = await fetch('/wp-json/wp/v2/posts?per_page=100&page=' + pg + '&status=publish,draft,future,private&context=edit&_fields=id,title,link,date,status', { headers: N() });
        if (!r.ok) break; const j = await r.json(); if (!j.length) break; all.push(...j);
        if (j.length < 100) break;
      }
      window._qsIdx = all;
    }
    const w = q.toLowerCase().split(/\s+/).filter(Boolean);
    return window._qsIdx.filter(p => w.every(x => (p.title.raw + ' ' + p.link).toLowerCase().includes(x))).map(p => p.id + ' ' + p.status + ' ' + p.date.slice(0, 10) + ' ' + p.title.raw + ' ' + p.link);
  };

  // ---------- Telegram alert ----------
  QS.tgCheck = function (text, opts) {
    const E = [];
    if (/<[a-z\/][^>]*>/i.test(text)) E.push('Plain text only (no HTML tags).');
    const first = text.split('\n')[0];
    if (!/^✅ .+ 👇$/.test(first)) E.push('First line must be a "✅ … 👇" teaser.');
    if (/\d{1,2}(\.|\/|-)\d{1,2}(\.|\/|-)\d{2,4}|\b\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)/i.test(first)) E.push('Teaser must not give dates.');
    if (/\b\d{2,}\b/.test(first.replace(/\b\d{1,4}\/\d{2,4}\b/g, '').replace(/\b10\s*\+\s*2\b/g, '').replace(/\b\d[\d,]* (Posts?|Vacanc(y|ies)|Seats?|पद)\b/gi, '').replace(/\b(19|20)\d{2}\b/g, ''))) E.push('Teaser should not reveal numbers other than "N Posts" (post count is wanted when vacancies are about 50 or more).');
    text.split('\n').forEach(l => { if (/^✅ /.test(l) && /Check Now 👇$/i.test(l)) E.push('Do not end teasers with the static "Check Now 👇" — use a context ending: "Download Link Here 👇", "Download PDF 👇", "Apply Link Here 👇", "Result Link Here 👇", etc. (user rule 17 Dec).'); });
    if (!/🔗 https:\/\/quicksarkari\.com\//.test(text)) E.push('Post link (🔗 https://quicksarkari.com/…) missing.');
    if ((text.match(/🔗 https:\/\/quicksarkari\.com\//g) || []).length > 1 && !(opts && opts.combined)) E.push('One post per Telegram message — send a separate alert for each post (combined only when the user asks).');
    if (!/parasmocktest\.com/.test(text)) E.push('Paras link missing (exam page if one exists, else app link).');
    if (/🔗 https:\/\/parasmocktest\.com\/?\s*$/m.test(text)) E.push('Never the Paras HOME page (user rule 25.12.2026) — use the closest exam page, or /exams/current-affairs when nothing fits.');
    if (/utm_/i.test(text)) E.push('No UTM tags.');
    if (/✅ Free Mock Tests 👇/.test(text)) E.push('Use "✅ All Exams Mock Tests 👇" instead of "Free Mock Tests" (user rule 19 Dec).');
    if (!text.split('\n').some(l => /^✅ .*Mock Tests 👇$/.test(l))) E.push('Paras line must read "✅ <Exam> Mock Tests 👇" or "✅ All Exams Mock Tests 👇" (19 Dec user rule).');
    // user rule 23.12.2026: never forget the matching exam page; label must match the link
    const pu = (text.match(/🔗 (https:\/\/parasmocktest\.com\/\S*)/) || [])[1] || '';
    const want = QS.paras(text.split('\n')[0] + ' ' + ((text.match(/🔗 (https:\/\/quicksarkari\.com\/\S*)/) || [])[1] || ''));
    if (/\/exams\//.test(want) && !/\/exams\//.test(pu) && !(opts && opts.noExam)) E.push('This exam has a Paras page (' + want + ') — use it instead of the root link (or pass {noExam:true} if it is really a different exam).');
    if (pu && !text.includes('✅ ' + QS.parasLabel(pu) + ' 👇')) E.push('Paras label must match the link: "✅ ' + QS.parasLabel(pu) + ' 👇".');
    const L = text.split('\n');
    if (!(L[1] === '' && /^🔗 https:\/\//.test(L[2] || ''))) E.push('Fixed layout: line 1 teaser, line 2 EMPTY, line 3 "🔗 <post link>", then empty line, "✅ <Exam> Mock Tests 👇", "🔗 <paras link>". Use QS.tgMsg().');
    return E;
  };
  // Fixed alert layout (user rule 17 Dec): teaser, blank line, post link, blank line, paras label, paras link.
  // Paras link + label are found automatically from the teaser + post URL when not given (user rule 23.12.2026).
  QS.tgMsg = function (teaser, postUrl, parasLabel, parasUrl) {
    const pu = parasUrl || QS.paras(teaser + ' ' + postUrl);
    return teaser + '\n\n🔗 ' + postUrl + '\n\n✅ ' + (parasLabel || QS.parasLabel(pu)) + ' 👇\n🔗 ' + pu;
  };
  QS.tg = async function (text, opts) {
    const E = QS.tgCheck(text, opts);
    if (E.length) throw new Error('TG check failed: ' + E.join(' | '));
    // Every quicksarkari.com link in the alert must open (user rule 19 Dec: a wrong KVS link went out 3 times).
    for (const u of (text.match(/https:\/\/quicksarkari\.com\/[^\s]*/g) || [])) {
      const r = await fetch(u.replace('https://quicksarkari.com', ''), { credentials: 'omit', redirect: 'follow' });
      if (r.status !== 200) throw new Error('TG link check failed (' + r.status + '): ' + u);
    }
    return fetch('/wp-json/qs/v1/tg-notify', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, N()), body: JSON.stringify({ text }) }).then(r => r.json());
  };


  // Category change = ALWAYS set Rank Math primary category too (Daily Updates page badge uses it). User rule 17 Dec.
  QS.setCats = async function (id, cats) {
    const H = Object.assign({ 'Content-Type': 'application/json' }, N());
    await fetch('/wp-json/wp/v2/posts/' + id, { method: 'POST', headers: H, body: JSON.stringify({ categories: cats }) });
    const r = await fetch('/wp-json/rankmath/v1/updateMeta', { method: 'POST', headers: H, body: JSON.stringify({ objectID: +id, objectType: 'post', meta: { rank_math_primary_category: cats[0] } }) });
    if (!r.ok) throw new Error('primary category not set for ' + id);
    return cats[0];
  };
  // Auto-guard: any REST post save that sends "categories" also sets the primary category (first in list).
  if (!window._qsFetchWrapped) {
    const of = window.fetch.bind(window);
    window.fetch = async function (u, o) {
      // HARD BLOCK (user rule, repeated many times): no "Also Read / Also Check" links in any post we save.
      try {
        if (/\/wp-json\/wp\/v2\/posts/.test(String(u)) && o && o.method === 'POST' && typeof o.body === 'string' && /Also\s*(Read|Check)/i.test(o.body)) throw new Error('BLOCKED: remove "Also Read / Also Check" links before saving (user rule).');
        if (/admin-ajax\.php/.test(String(u)) && o && o.body && /Also(\s|\+|%20)*(Read|Check)/i.test(String(o.body))) throw new Error('BLOCKED: remove "Also Read / Also Check" links before saving (user rule).');
      } catch (e) { if (/BLOCKED/.test(e.message)) throw e; }
      const res = await of(u, o);
      try {
        const m = String(u).match(/\/wp-json\/wp\/v2\/posts(?:\/(\d+))?\/?$/);
        if (m && o && o.method === 'POST' && o.body && typeof o.body === 'string' && res.ok) {
          const b = JSON.parse(o.body);
          if (Array.isArray(b.categories) && b.categories.length) {
            const j = await res.clone().json();
            await of('/wp-json/rankmath/v1/updateMeta', { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json' }, N()), body: JSON.stringify({ objectID: j.id, objectType: 'post', meta: { rank_math_primary_category: b.categories[0] } }) });
          }
        }
      } catch (e) { console.warn('primary-cat guard', e); }
      return res;
    };
    window._qsFetchWrapped = true;
  }

  window.QS = QS;
  return 'QS loaded';
})();
