#!/usr/bin/env python3
"""Pradesh Agenda static builder: python3 build.py  -> dist/"""
import re,json,hashlib,shutil,html,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
from email.utils import format_datetime
import markdown
from jinja2 import Environment,FileSystemLoader
from PIL import Image
import config as C
R=Path(__file__).parent; OUT=R/'dist'; IST=timezone(timedelta(hours=5,minutes=30))
CONTENT=Path(sys.argv[1]) if len(sys.argv)>1 else R/'content'
MON=['जनवरी','फरवरी','मार्च','अप्रैल','मई','जून','जुलाई','अगस्त','सितंबर','अक्टूबर','नवंबर','दिसंबर']
CATD=dict(C.CATS); DISTD=dict(C.DIST); PER=20
def human(d): return f"{d.day} {MON[d.month-1]} {d.year}, {d.strftime('%I:%M %p').lstrip('0')}"
def dt(s): return datetime.strptime(s.strip(),'%Y-%m-%d %H:%M').replace(tzinfo=IST)
class P(dict): __getattr__=dict.get
def load(f):
    raw=f.read_text('utf-8'); head,body=raw.split('\n---\n',1); m={}
    for l in head.strip().splitlines():
        k,v=l.split(':',1); m[k.strip()]=v.strip()
    for k in ('title','summary','cat','date','image','image_alt','credit','sources'):
        if not m.get(k): sys.exit(f'{f}: "{k}" missing')
    if m['cat'] not in CATD: sys.exit(f'{f}: bad cat')
    if m['date']>='2027-01-02 10:00' and not m.get('broke'): sys.exit(f'{f}: "broke" missing (when the news happened or was first reported, YYYY-MM-DD HH:MM)')
    if m.get('district') and m['district'] not in DISTD: sys.exit(f'{f}: bad district')
    slug=f.stem
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*',slug) or slug in DISTD or slug=='page': sys.exit(f'{f}: bad slug')
    d=dt(m['date']); u=dt(m.get('updated',m['date'])); p=P(m)
    im=R/'media'/m['image']; w,h=Image.open(im).size
    if (w,h)!=(1280,720): sys.exit(f'{im}: must be 1280x720, is {w}x{h}')
    (OUT/'media').mkdir(parents=True,exist_ok=True); s=im.stem; out6=OUT/'media'/f'{s}-640.webp'
    shutil.copy2(im,OUT/'media'/im.name); Image.open(im).convert('RGB').resize((640,360),Image.LANCZOS).save(out6,quality=74,method=6)
    p.update(slug=slug,url=f"/{m['cat']}/{slug}/",d=d,u=u,iso=d.isoformat(),uiso=u.isoformat(),dhuman=human(d),uhuman=human(u),dshort=f"{d.day} {MON[d.month-1]}",
      label=DISTD.get(m.get('district')) or CATD[m['cat']],img=f'/media/{im.name}',img640=f'/media/{s}-640.webp',author=m.get('author','desk'),
      tags=[x.strip() for x in m.get('tags','').split(',') if x.strip()],html=markdown.markdown(body,extensions=['tables','sane_lists','md_in_html']),
      sources=[(x.split('|')+[''])[:2] for x in m['sources'].split(';;')])
    p['share']=p.img
    if m.get('photo'):
        ph=R/'media'/m['photo']
        if Image.open(ph).size!=(1280,720): sys.exit(f'{ph}: must be 1280x720')
        shutil.copy2(ph,OUT/'media'/ph.name); p['share']=f'/media/{ph.name}'
    p['words']=len(re.sub('<[^>]+>',' ',p.html).split()); tl=[]
    if p.district: tl.append((p.label,f'/haryana/{p.district}/'))
    tl.append((CATD[p.cat],f'/{p.cat}/')); p['taglinks']=tl
    return p
def main():
    if 'QS Push' not in (R/'static/site.js').read_text('utf-8'): sys.exit('static/site.js: the "QS Push" line is missing. It shows the notification subscribe box; put it back (see README).')
    shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(R/'static',OUT); 
    for f in (R/'server').iterdir(): shutil.copy2(f,OUT/f.name)
    V=hashlib.md5((R/'static/style.css').read_bytes()+(R/'static/site.js').read_bytes()).hexdigest()[:8]
    posts=sorted((load(f) for f in CONTENT.rglob('*.md') if not f.name.startswith('_')),key=lambda p:p.d,reverse=True)
    if len({p.slug for p in posts})!=len(posts): sys.exit('duplicate slug')
    live={p.district for p in posts if p.district}; used={p.cat for p in posts}
    from pages import PAGES
    env=Environment(loader=FileSystemLoader(R/'templates'),autoescape=True)
    env.globals.update(C=C,V=V,nav=C.CATS,live=live,year=datetime.now(IST).year,pagenav=[(s,n) for s,n,*_ in PAGES])
    org={"@type":"NewsMediaOrganization","@id":C.SITE+"/#org","name":C.NAME,"alternateName":C.NAME_EN,"url":C.SITE+"/","logo":{"@type":"ImageObject","url":C.SITE+"/img/logo.png","width":600,"height":120},"email":C.MAIL,"founder":{"@type":"Person","name":C.AUTHORS['devender-malik']['name'],"url":C.SITE+"/lekhak/devender-malik/"},"areaServed":"IN","address":{"@type":"PostalAddress","addressLocality":"Sonipat","addressRegion":"Haryana","addressCountry":"IN"},"publishingPrinciples":C.SITE+"/sampadkiya-niti/","correctionsPolicy":C.SITE+"/sudhar-niti/","ownershipFundingInfo":C.SITE+"/swamitva/","sameAs":[u for _,u in C.SOCIAL]}
    J=lambda o:json.dumps({"@context":"https://schema.org",**o},ensure_ascii=False).replace('</','<\\/')
    def bc(cr): return J({"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":C.SITE+u} for i,(n,u) in enumerate(cr)]})
    urls=[]
    def write(path,tpl,**k):
        k.setdefault('schema',[]); f=OUT/path.strip('/')/'index.html' if path!='/404' else OUT/'404.html'; f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text(env.get_template(tpl).render(path=path,**k),'utf-8')
        if not k.get('noindex') and tpl!='post.html': urls.append((path,k.get('mod')))
    def listing(base,h1,title,desc,ps,crumbs=None,**k):
        n=max(1,-(-len(ps)//PER))
        for i in range(1,n+1):
            pl=sorted({1,n,*range(max(1,i-2),min(n,i+2)+1)}); path=base if i==1 else f'{base}page/{i}/'
            write(path,'list.html',h1=h1,title=title+(f' - पेज {i}' if i>1 else ''),desc=desc,posts=ps[(i-1)*PER:i*PER],page=i,pages=n,pagelist=pl,base=base,crumbs=crumbs,empty=True,noindex=not ps or k.get('ni'),mod=ps[0].uiso if ps else None,schema=[bc([(a,b or base) for a,b in crumbs])] if crumbs else [],**{a:b for a,b in k.items() if a!='ni'})
    # posts
    for i,p in enumerate(posts):
        old=posts[i+1:]; rel=[q for q in old if p.district and q.district==p.district][:4]; rel+=[q for q in old if q.cat==p.cat and q not in rel][:4]; rel+=[q for q in old if q not in rel][:4]; rel=rel[:4]
        A=C.AUTHORS[p.author]; cr=[('होम','/'),(CATD[p.cat],f'/{p.cat}/')]
        if p.cat=='haryana' and p.district: cr.append((p.label,f'/haryana/{p.district}/'))
        art=J({"@type":"NewsArticle","mainEntityOfPage":C.SITE+p.url,"headline":p.title[:110],"description":p.summary,"image":[C.SITE+p.share],"datePublished":p.iso,"dateModified":p.uiso,"inLanguage":"hi","articleSection":CATD[p.cat],"keywords":p.tags,"wordCount":p.words,"isAccessibleForFree":True,"author":{"@type":"Person" if p.author!='desk' else "Organization","name":A['name'],"url":f"{C.SITE}/lekhak/{p.author}/"},"publisher":org})
        hx=f'<meta property="article:published_time" content="{p.iso}"><meta property="article:modified_time" content="{p.uiso}"><meta property="article:section" content="{CATD[p.cat]}">'
        write(p.url,'post.html',p=p,A=A,title=(p.seo_title or p.title),ogtitle=p.title,desc=p.summary,ogtype='article',ogimg=p.share,headx=hx,crumbs=cr,related=rel,side=old[:6],schema=[art,bc(cr+[(p.title,p.url)])])
    # home
    now=datetime.now(IST).replace(tzinfo=None); at=lambda p:(p.d if p.top=='1' else dt(p.top)).replace(tzinfo=None)   # `top: YYYY-MM-DD HH:MM` = lead of the homepage from that time, for 6 hours only
    top=sorted((p for p in posts if p.top and 0<=(now-at(p)).total_seconds()<6*3600),key=at,reverse=True); lead=(top or posts or [None])[0]; rest=[p for p in posts if p is not lead]; ag=rest[:6]; lat=rest[6:14]
    blocks=[(s,n,[p for p in posts if p.cat==s and p is not lead][:4]) for s,n in C.CATS]; blocks=[b for b in blocks if b[2]] if len(posts)>14 else []
    write('/','home.html',title=f'{C.NAME}: हरियाणा और देश की ताज़ा खबरें हिंदी में',desc=C.DESC,posts=posts,lead=lead,agenda=ag,latest=lat,blocks=blocks,mod=posts[0].uiso if posts else None,schema=[J(org),J({"@type":"WebSite","name":C.NAME,"alternateName":[C.NAME_EN,"pradeshagenda.com"],"url":C.SITE+"/","inLanguage":"hi","publisher":{"@id":C.SITE+"/#org"}})])
    for s,n in C.CATS: listing(f'/{s}/',f'{n} की खबरें',f'{n} की ताज़ा खबरें हिंदी में | {C.NAME}',C.CAT_DESC[s],[p for p in posts if p.cat==s or (s=='haryana' and p.district)],[('होम','/'),(n,None)],showdist=s=='haryana')
    for s,n in C.DIST: listing(f'/haryana/{s}/',f'{n} की खबरें',f'{n} की ताज़ा खबरें हिंदी में | {C.NAME}',f'{n} ज़िले की ताज़ा खबरें हिंदी में: प्रशासन, पुलिस, सड़क, बिजली, पानी, शिक्षा और लोगों से जुड़ी जानकारी।',[p for p in posts if p.district==s],[('होम','/'),('हरियाणा','/haryana/'),(n,None)])
    listing('/taza-khabar/','ताज़ा खबरें',f'आज की ताज़ा खबरें हिंदी में | {C.NAME}','हरियाणा और देश की आज की सभी ताज़ा खबरें एक जगह, हिंदी में।',posts,[('होम','/'),('ताज़ा खबरें',None)])
    write('/zile/','list.html',h1='हरियाणा के ज़िले',title=f'हरियाणा के सभी 23 ज़िलों की खबरें | {C.NAME}',desc='हरियाणा के सभी 23 ज़िलों की खबरें हिंदी में। अपना ज़िला चुनें और वहां की ताज़ा खबरें पढ़ें।',posts=[],pages=1,crumbs=[('होम','/'),('ज़िले',None)],intro='',showdist=True,noindex=not live)
    for s,a in C.AUTHORS.items():
        listing(f'/lekhak/{s}/',a['name'],f"{a['name']}, {a['role']} | {C.NAME}",a['bio'][:155],[p for p in posts if p.author==s],[('होम','/'),(a['name'],None)],intro=f"<strong>{a['role']}</strong><br>{a['bio']}",ni=False)
    for s,n,desc,body in PAGES: write(f'/{s}/','page.html',h1=n,title=f'{n} | {C.NAME}',desc=desc,html=markdown.markdown(body,extensions=['tables','sane_lists']))
    write('/search/','page.html',h1='खबर खोजें',title=f'खबर खोजें | {C.NAME}',desc='प्रदेश एजेंडा की खबरें खोजें।',noindex=True,html='<form class="srch" action="/search/"><input type="search" name="q" aria-label="खोज शब्द" placeholder="जैसे: सोनीपत, गेहूं, स्कूल"><button>खोजें</button></form><p id="sr"></p>')
    write('/404','page.html',h1='यह पेज नहीं मिला',title=f'पेज नहीं मिला | {C.NAME}',desc='यह पेज नहीं मिला।',noindex=True,html='<p>लिंक गलत हो सकता है या पेज हट चुका है।</p><p><a href="/">मुखपृष्ठ पर जाएं</a> या <a href="/search/">खबर खोजें</a></p>')
    # data + feeds
    dump=lambda n,o:(OUT/n).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')),'utf-8')
    dump('latest.json',[{'t':p.title,'u':p.url} for p in posts[:12]]); dump('search.json',[{'t':p.title,'u':p.url,'s':p.summary,'k':' '.join([p.label,CATD[p.cat],p.slug.replace('-',' '),*p.tags])} for p in posts[:4000]])
    nx=[p for p in posts if (now-p.d.replace(tzinfo=None)).days<3]; dump('next.json',[{'u':p.url,'c':p.cat,'d':p.district or ''} for p in (nx if len(nx)>=12 else posts[:12])][:150])   # site.js: next stories under a story
    dump('news.json',[{'u':C.SITE+p.url,'t':p.title,'d':p.iso,'s':int(p.d.timestamp())} for p in posts[:1000]])
    X=lambda s:html.escape(str(s))
    def feed(path,title,ps,hub=''):
        ps=sorted(ps,key=lambda p:p.u,reverse=True)
        it=''.join(f'<item><title>{X(p.title)}</title><link>{C.SITE+p.url}</link><guid isPermaLink="true">{C.SITE+p.url}</guid><pubDate>{format_datetime(p.d)}</pubDate><atom:updated>{p.uiso}</atom:updated><category>{CATD[p.cat]}</category><description>{X(p.summary)}</description><enclosure url="{C.SITE+p.img}" type="image/webp" length="{(OUT/p.img[1:]).stat().st_size}"/></item>' for p in ps[:30])
        f=OUT/path; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{title}</title><link>{C.SITE}/</link><description>{X(C.DESC)}</description><language>hi</language><atom:link href="{C.SITE}/{path}" rel="self" type="application/rss+xml"/>{hub}{it}</channel></rss>','utf-8')
    feed('feed.xml',C.NAME,posts,'<atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>')
    for s in used: feed(f'{s}/feed.xml',f'{CATD[s]} | {C.NAME}',[p for p in posts if p.cat==s])
    def sm(n,rows): (OUT/n).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+''.join(rows)+'</urlset>','utf-8')
    lm=lambda m:f'<lastmod>{m}</lastmod>' if m else ''
    sm('sitemap-pages.xml',[f'<url><loc>{C.SITE+u}</loc>{lm(m)}</url>' for u,m in urls]); names=[('sitemap-pages.xml','')]; months={}
    for p in posts: months.setdefault(p.d.strftime('%Y-%m'),[]).append(p)
    for mth,ps in months.items():
        n=f'sitemap-{mth}.xml'; names.append((n,max(p.u for p in ps).isoformat())); sm(n,[f'<url><loc>{C.SITE+p.url}</loc><lastmod>{p.uiso}</lastmod><image:image><image:loc>{C.SITE+p.img}</image:loc></image:image></url>' for p in ps])
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<sitemap><loc>{C.SITE}/{n}</loc>{lm(m)}</sitemap>' for n,m in names)+'</sitemapindex>','utf-8')
    (OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /search/?\n\nSitemap: {C.SITE}/sitemap.xml\nSitemap: {C.SITE}/news-sitemap.xml\n'); (OUT/f'{C.INDEXNOW}.txt').write_text(C.INDEXNOW)
    print(len(posts),'posts;',sum(1 for f in OUT.rglob('*') if f.is_file()),'files')
main()
