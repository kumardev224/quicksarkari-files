#!/usr/bin/env python3
"""sabhiyojana.com cloud toolkit (no browser, no PC needed). Same post format as the site toolkit (page 1015).

  from sy import *
  dup('slug', 'search words')            -> existing posts with that slug / similar title (public REST)
  lib('farmer_man')                      -> unused Pexels ids of a photo category
  show(ids)                              -> contact sheet PNG of photos (look at it with Read)
  poster(P, 'slug')                      -> media/slug-poster.webp (Style A), checks repeated photos; look at it with Read
  new_post(slug, cats, O, status='draft', tg=None, last_date=None)  -> writes out/<slug>.json (+ poster)
  update_post(slug, content=..., title=..., seo=..., tg=..., last_date=...)  -> partial update of an existing post
  then: python3 release.py   (packs everything in out/, pushes; the site applies it within 5 minutes)

O fields (as before): t, kw, fk, seo (<=57 chars), d (~150), P {k,t,sub,p:[[l,v]x3],px:[id,fx,fy,zoom]},
intro, ov [[k,v]], s [[type,value(,head)]] type h/3/p/u/o/t, ln [[label,url,text]], q [[q,a]], r [[slug,text]].
Links: [[slug|text]] or [[https://..|text]] in text; **bold**.
"""
import json, re, base64, hashlib, subprocess, sys, urllib.request, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parent
OUT, MEDIA, DATA = R/'out', R/'media', R/'data'
SITE = 'https://sabhiyojana.com'
CATS = ['rajasthan-yojana','haryana-yojana','central-govt-yojana','other-state-yojana','kisan-yojana','mahila-yojana','student-yojana','pension-yojana','online-services']
for d in (OUT, MEDIA): d.mkdir(exist_ok=True)

# ---------- blocks (identical markup to SY.p/h/h3/l/t/a/img) ----------
def p(t): return '<!-- wp:paragraph -->\n<p>'+t+'</p>\n<!-- /wp:paragraph -->\n\n'
def h(t): return '<!-- wp:heading -->\n<h2 class="wp-block-heading">'+t+'</h2>\n<!-- /wp:heading -->\n\n'
def h3(t): return '<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">'+t+'</h3>\n<!-- /wp:heading -->\n\n'
def l(a, o=False):
    g = 'ol' if o else 'ul'
    return '<!-- wp:list'+(' {"ordered":true}' if o else '')+' -->\n<'+g+' class="wp-block-list">'+'\n\n'.join('<!-- wp:list-item -->\n<li>'+x+'</li>\n<!-- /wp:list-item -->' for x in a)+'</'+g+'>\n<!-- /wp:list -->\n\n'
def t(rows, head=None):
    row = lambda c, g: '<tr>'+''.join('<'+g+'>'+x+'</'+g+'>' for x in c)+'</tr>'
    return '<!-- wp:table {"hasFixedLayout":false} -->\n<figure class="wp-block-table"><table>'+('<thead>'+row(head,'th')+'</thead>' if head else '')+'<tbody>'+''.join(row(x,'td') for x in rows)+'</tbody></table></figure>\n<!-- /wp:table -->\n\n'
def a(u, txt): return '<strong><a href="'+u+'"'+('' if 'sabhiyojana.com' in u else ' target="_blank" rel="noopener"')+'>'+txt+'</a></strong>'
def L(u): u = u.strip(); return u if re.match(r'^https?:', u) else SITE+'/'+u+'/'
def fx(s): return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', re.sub(r'\[\[([^|\]]+)\|([^\]]+)\]\]', lambda m: a(L(m[1]), m[2]), str(s)))

def build(o):
    """Post HTML like MK(). {{img}} is replaced on the site by the uploaded poster block."""
    c = p(fx(o['intro'])) + '{{img}}\n\n' + h(o['kw']+' Overview') + t([[fx(x) for x in r] for r in o['ov']])
    for s in o['s']:
        k, v = s[0], s[1]; w = s[2] if len(s) > 2 else None
        if isinstance(v, str) and k in 'uot': v = v.split('|') if k in 'uo' else [r.split('|') for r in v.split('\n')]
        c += {'h': lambda: h(v), '3': lambda: h3(v), 'p': lambda: p(fx(v)), 'u': lambda: l([fx(x) for x in v]), 'o': lambda: l([fx(x) for x in v], True),
              't': lambda: t([[fx(x) for x in r] for r in v], [fx(x) for x in w] if w else None)}[k]()
    c += h('Important Links') + t([[r[0], a(L(r[1]), r[2])] for r in o['ln']])
    if o.get('q'):
        c += h('अक्सर पूछे जाने वाले सवाल') + ''.join(h3(q)+p(fx(x)) for q, x in o['q'])
    c += h('इन्हें भी देखें') + l([a(L(s), txt) for s, txt in o['r']])
    return c

def check(o, slug):
    """Format rules that the site toolkit enforced or the owner asked for."""
    e = []
    if re.search(r'(19|20)\d\d', slug): e.append('slug has a year')
    if len(o['seo']) > 57: e.append('seo title > 57 chars')
    if not 120 <= len(o['d']) <= 165: e.append('description should be about 150 chars (now %d)' % len(o['d']))
    if '---' in json.dumps(o, ensure_ascii=False): e.append('separator line found')
    for s in o['s']:
        if s[0] in 'uo' and any('[[' in x and '|' in x for x in (s[1] if isinstance(s[1], list) else [])): e.append('[[link]] inside a list item (use <a href> or a p section)')
    for r_ in o['r']:
        if re.search(r'(19|20)\d\d', r_[0]): e.append('related slug with year: '+r_[0])
    words = len(re.sub(r'<[^>]+>', ' ', build(o)).split())
    if words < 500: e.append('only %d words; write a full guide' % words)
    return e

# ---------- public checks (no login) ----------
def _get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'sy-cloud'}), timeout=30).read())
def dup(slug, words=''):
    """Existing published posts: exact slug, then title search. Drafts are not visible publicly: also check out/ and data/posts.json."""
    f = '_fields=id,slug,title,link'
    hit = _get(f'{SITE}/wp-json/wp/v2/posts?slug={slug}&{f}')
    res = [(x['id'], x['slug'], x['title']['rendered']) for x in hit]
    for w in [x for x in [words, slug.replace('-', ' ')] if x]:
        for x in _get(f'{SITE}/wp-json/wp/v2/posts?search={urllib.parse.quote(w)}&per_page=10&{f}'): res.append((x['id'], x['slug'], x['title']['rendered']))
    if (OUT/f'{slug}.json').exists(): res.append(('queued', slug, 'waiting in out/'))
    return list(dict.fromkeys(res))
def post_exists(slug): return bool(_get(f'{SITE}/wp-json/wp/v2/posts?slug={slug}&_fields=id'))

# ---------- photos ----------
def photolib(): return json.loads((DATA/'photolib.json').read_text())
def lib(cat=None):
    L = photolib(); used = L['used']
    if not cat: return {k: len([x for x in v if str(x) not in used]) for k, v in L['lib'].items()}
    return [x for x in L['lib'].get(cat, []) if str(x) not in used]
def _px(pid, w=1600):
    f = R/'tmpdata'/f'px{pid}-{w}.jpg'; f.parent.mkdir(exist_ok=True)
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read())
    return f
def show(ids, out='/tmp/sheet.png'):
    """Contact sheet with the Pexels id on each photo. Look at it with Read before choosing."""
    from PIL import Image, ImageDraw
    ims = [(i, Image.open(_px(i, 400)).convert('RGB')) for i in ids]; cw = 320
    rows = [ims[k:k+4] for k in range(0, len(ims), 4)]; H = [max(int(im.height*cw/im.width) for _, im in r) for r in rows]
    S = Image.new('RGB', (cw*4+12, sum(H)+4*len(rows)), 'white'); y = 0
    for r, hh in zip(rows, H):
        for k, (i, im) in enumerate(r):
            im = im.resize((cw, int(im.height*cw/im.width))); S.paste(im, (k*(cw+4), y)); d = ImageDraw.Draw(S); d.rectangle([k*(cw+4), y, k*(cw+4)+110, y+24], fill='yellow'); d.text((k*(cw+4)+4, y+4), str(i), fill='black')
        y += hh+4
    S.save(out); return out
def _ham(a_, b_): return sum(bin(int(x, 16) ^ int(y, 16)).count('1') for x, y in zip(a_, b_))

def poster(P, slug, allow_dup=False):
    """Style A poster -> media/<slug>-poster.webp. Refuses a Pexels id used on another post or a look-alike photo."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    import io, glob, shutil
    pid = str(P['px'][0]); L_ = photolib()
    if not allow_dup and L_['used'].get(pid) not in (None, slug): raise SystemExit(f'DUP_PHOTO pexels {pid} already used in post {L_["used"][pid]}')
    D = R/'tools/poster'; photo = 'data:image/jpeg;base64,'+base64.b64encode(_px(pid).read_bytes()).decode(); logo = 'data:image/webp;base64,'+base64.b64encode((D/'logo.webp').read_bytes()).decode()
    chrome = next((c for c in [*glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome'), shutil.which('google-chrome'), shutil.which('chromium')] if c), None)
    (D/'page.html').write_text('<meta charset=utf-8><body><script src="poster.js"></script>', 'utf-8')
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome, args=['--allow-file-access-from-files']); g = b.new_page()
        g.goto((D/'page.html').as_uri()); r = g.evaluate('([o,p,l])=>render(o,p,l)', [P, photo, logo]); b.close()
    ph = r['ph']
    if not allow_dup:
        for k, v in L_.get('ph', {}).items():
            if k != slug and v and _ham(ph, v) < 14: raise SystemExit(f'DUP_IMAGE looks like post {k}')
    out = MEDIA/f'{slug}-poster.webp'
    Image.open(io.BytesIO(base64.b64decode(r['png'].split(',', 1)[1]))).convert('RGB').save(out, 'WEBP', quality=88, method=6)
    (MEDIA/f'{slug}-poster.json').write_text(json.dumps({'pid': pid, 'ph': ph, 'P': P}, ensure_ascii=False))
    return out

def _record_photo(slug):
    m = MEDIA/f'{slug}-poster.json'
    if not m.exists(): return
    x = json.loads(m.read_text()); L_ = photolib()
    for k in [k for k, v in L_['used'].items() if v == slug]: del L_['used'][k]
    L_['used'][x['pid']] = slug; L_.setdefault('ph', {})[slug] = x['ph']; L_.setdefault('pp', {})[slug] = x['P']
    (DATA/'photolib.json').write_text(json.dumps(L_, ensure_ascii=False))

# ---------- queue ----------
def _tg_ok(tg):
    lines = tg.strip().split('\n')
    if '<b>' in tg: raise SystemExit('telegram: no HTML tags')
    if not lines[-1].startswith('🔗 '): raise SystemExit('telegram: last line must be "🔗 {{url}}"')
    for x in lines[:-1]:
        if x.strip() and not (x.startswith('*') and x.endswith('*')): raise SystemExit('telegram: every line except the link must be *bold*: '+x)
def new_post(slug, cats, O, status='draft', tg=None, last_date=None, force=False):
    if not force:
        if post_exists(slug): raise SystemExit('EXISTS: a published post already has this slug; update it instead')
        errs = check(O, slug)
        if errs: raise SystemExit('FORMAT: '+'; '.join(errs))
    bad = [c for c in cats if c not in CATS]
    if bad: raise SystemExit('unknown category '+str(bad))
    img = MEDIA/f'{slug}-poster.webp'
    if not img.exists(): raise SystemExit('make the poster first: poster(O["P"], slug)')
    if tg: _tg_ok(tg)
    alt = O.get('alt') or (O['P'].get('t', '') + (' - '+O['P']['sub'] if O['P'].get('sub') else ''))
    op = {'op': 'post', 'slug': slug, 'status': status, 'title': O['t'], 'content': build(O), 'excerpt': O['d'], 'cats': cats,
          'seo': {'title': O['seo'], 'desc': O['d'], 'focus': O.get('fk') or O['kw']}, 'image': f'media/{slug}-poster.webp', 'image_alt': alt}
    if tg: op['tg'] = tg
    if last_date: op['last_date'] = last_date
    (OUT/f'{slug}.json').write_text(json.dumps(op, ensure_ascii=False, indent=0)); _record_photo(slug)
    return OUT/f'{slug}.json'
def update_post(slug, **kw):
    """Partial update of an existing post (content/title/excerpt/cats/seo/tg/last_date/status='publish')."""
    allowed = {'edits', 'content', 'title', 'excerpt', 'cats', 'seo', 'tg', 'last_date', 'status', 'image', 'image_alt', 'replace_image'}
    bad = set(kw) - allowed
    if bad: raise SystemExit('not allowed: '+str(bad))
    if 'tg' in kw: _tg_ok(kw['tg'])
    f = OUT/f'{slug}.json'; op = json.loads(f.read_text()) if f.exists() else {'op': 'post', 'slug': slug}
    op.update(kw); op.setdefault('status', 'publish'); f.write_text(json.dumps(op, ensure_ascii=False, indent=0)); return f
def status():
    """Site side: {'seq': last pack applied, 'telegram': True once telegram.txt is set, 'tg_waiting': n}."""
    return _get(f'{SITE}/wp-json/sy-sync/v1/status')
def live(slug):
    """Live post as stored on the site (block markup, title, excerpt, cats, SEO) via the plugin's read-only endpoint."""
    return _get(f'{SITE}/wp-json/sy-sync/v1/raw?slug={slug}')
def edit_post(slug, edits, **kw):
    """Exact small edits applied on the site to the LIVE content: edits=[(old_text, new_text), ...].
    Every old_text must occur exactly once in live(slug)['content'] (checked here and again on the site)."""
    c = live(slug)['content']
    for o_, n_ in edits:
        if c.count(o_) != 1: raise SystemExit('edit text found %d times: %s' % (c.count(o_), o_[:80]))
        c = c.replace(o_, n_)
    return update_post(slug, edits=[list(e) for e in edits], **kw)

# ---------- tracker (data/tracker.json, was page 1016) ----------
def tracker(): return json.loads((DATA/'tracker.json').read_text())
def save_tracker(T): (DATA/'tracker.json').write_text(json.dumps(T, ensure_ascii=False, indent=0))
def pending(item, T=None):
    """Work that needs the owner's PC (Search Console indexing, an official site that did not open): tracker['pcPending']."""
    own = T is None; T = T or tracker(); T.setdefault('pcPending', []).append(item)
    if own: save_tracker(T)
    return T

if __name__ == '__main__':
    print(__doc__)
