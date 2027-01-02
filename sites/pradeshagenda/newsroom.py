#!/usr/bin/env python3
"""newsroom.py -> time, recent stories, log. newsroom.py log "text" -> add a log line (last 60 kept). newsroom.py desk [hours] -> fresh headlines collected on our own hosting. newsroom.py read <address> [links] -> text (or headline links) of one page, without a permission popup."""
import sys,re,datetime as d
from pathlib import Path
R=Path(__file__).parent; L=R/'newsroom.log'; now=d.datetime.now(d.timezone(d.timedelta(hours=5,minutes=30))).replace(tzinfo=None)
o=L.read_text('utf-8').splitlines() if L.exists() else []
if sys.argv[1:2]==['log']: L.write_text('\n'.join((o+[f'{now:%Y-%m-%d %H:%M} '+' '.join(sys.argv[2:])])[-60:])+'\n','utf-8'); sys.exit()
P=lambda x:d.datetime.strptime(x.strip(),'%Y-%m-%d %H:%M')
def dl(h): return f"{(P(h['date'])-P(h['broke'])).total_seconds()/3600:.1f} h after it broke" if h.get('broke') else ''
if sys.argv[1:2]==['read']:
    import subprocess,re,html,json,urllib.robotparser as rp
    from urllib.parse import urlsplit,urljoin
    u=sys.argv[2]; UA='PradeshAgendaReader/1.0 (+https://pradeshagenda.com/)'; b=urlsplit(u)
    if re.search(r'(^|\.)(ndtv\.com|livehindustan\.com|thehindu\.com|indianexpress\.com|indiatvnews\.com|indiatv\.in|jagran\.com|bhaskar\.com|abplive\.com|indiatimes\.com|theprint\.in|aninews\.in|ani\.in|cnn\.com|nbcnews\.com|thestatesman\.com)$',b.netloc): sys.exit('NOT READABLE: this site does not allow Claude to read it. Use WebSearch; do not try another way.')
    def get(x):
        r=subprocess.run(['curl','-sSL','--compressed','-m','40','-A',UA,'-w','\n%{http_code}',x],capture_output=True); t=r.stdout.decode('utf-8','replace'); return t.rpartition('\n')[0],t.rpartition('\n')[2],r.stderr.decode()
    t,c,e=get(f'{b.scheme}://{b.netloc}/robots.txt')
    if 'CONNECT' in e or c=='000': sys.exit(f'NOT READABLE: {b.netloc} is not in the allowed domains. Use WebSearch for this story; do not use WebFetch.')
    q=rp.RobotFileParser(); q.parse(t.splitlines() if c=='200' else [])
    if c[:1]=='5' or not q.can_fetch(UA,u): sys.exit('NOT READABLE: the site does not allow automated reading. Use WebSearch; do not try another way.')
    t,c,e=get(u)
    if c!='200': sys.exit(f'NOT READABLE: the site answered {c}. Use WebSearch; do not retry.')
    cl=lambda x:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip()
    dates=sorted(set(re.findall(r'"date(?:Published|Modified)"\s*:\s*"([^"]+)"',t))); t=re.sub(r'(?is)<(script|style|noscript|svg|nav|footer|form)\b.*?</\1>',' ',t) if sys.argv[3:]!=['links'] else t
    print(cl((re.search(r'(?is)<title[^>]*>(.*?)</title>',t) or ['',''])[1]),'|',dates)
    if sys.argv[3:]==['links']:
        seen=set()
        for h,x in re.findall(r'(?is)<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>',t):
            x=cl(x); h=urljoin(u,html.unescape(h)).split('#')[0]
            if len(x)>=35 and h not in seen: seen.add(h); print('-',x[:200],'|',h)
            if len(seen)>=45: break
    else:
        P=[x for x in (cl(x) for x in re.findall(r'(?is)<(?:p|li|h[1-4]|td)\b[^>]*>(.*?)</(?:p|li|h[1-4]|td)>',t)) if len(x)>25]; P=list(dict.fromkeys(P)); o='\n'.join(P)
        print(o[:9000] if len(o)>200 else cl(t)[:9000])
    sys.exit()
if sys.argv[1:2]==['desk']:
    import json,subprocess,time
    u='https://pradeshagenda.com/desk.json?t='+str(int(time.time())); j=json.loads(subprocess.run(['curl','-sS','-m','30',u],capture_output=True,text=True).stdout)
    h=float(sys.argv[2]) if len(sys.argv)>2 else 3; c=f'{now-d.timedelta(hours=h):%Y-%m-%d %H:%M}'; I=[i for i in j['items'] if i['seen']>=c]
    print('IST now',f'{now:%H:%M}','| list updated',j['updated'],'|',len(I),f'headlines of the last {h:g} h (time first seen | source | title | link)')
    for i in I: print(i['seen'][11:],'|',i['src'],'|',i['title'],'|',i['link'])
    print('Feeds not answering:',[k for k,v in j['feeds'].items() if v[0]!=200 or not v[1]] or 'none'); sys.exit()
print('IST now',f'{now:%Y-%m-%d %H:%M}'); S=[]; H=[]
for f in (R/'content').rglob('*.md'):
    h=dict(l.split(': ',1) for l in f.read_text('utf-8').split('\n---',1)[0].splitlines() if ': ' in l)
    H.append(h)
    if h['date']>=f'{now-d.timedelta(days=4):%Y-%m-%d}': S.append((h['date'],h['cat'],h.get('district','').strip(),h['title'],str(f.relative_to(R)),'TOP' if h.get('top') else '',str(len(re.sub(r'[|#*-]+',' ',f.read_text('utf-8').split('\n---\n',1)[1]).split()))+' words',dl(h)))
for s in sorted(S,reverse=True): print(' | '.join(s))
D=[(P(h['date'])-P(h['broke'])).total_seconds()/3600 for h in H if h.get('broke') and P(h['date'])>now-d.timedelta(hours=24)]
if D: print(f'DELAY last 24 h: average {sum(D)/len(D):.1f} h, {sum(x<=3 for x in D)} of {len(D)} stories within 3 h (goal: two of three)')
print('LOG'); print('\n'.join(o[-12:]))
