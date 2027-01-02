#!/usr/bin/env python3
"""newsroom.py -> time, recent stories, log. newsroom.py log "text" -> add a log line (last 60 kept)."""
import sys,re,datetime as d
from pathlib import Path
R=Path(__file__).parent; L=R/'newsroom.log'; now=d.datetime.now(d.timezone(d.timedelta(hours=5,minutes=30))).replace(tzinfo=None)
o=L.read_text('utf-8').splitlines() if L.exists() else []
if sys.argv[1:2]==['log']: L.write_text('\n'.join((o+[f'{now:%Y-%m-%d %H:%M} '+' '.join(sys.argv[2:])])[-60:])+'\n','utf-8'); sys.exit()
P=lambda x:d.datetime.strptime(x.strip(),'%Y-%m-%d %H:%M')
def dl(h): return f"{(P(h['date'])-P(h['broke'])).total_seconds()/3600:.1f} h after it broke" if h.get('broke') else ''
print('IST now',f'{now:%Y-%m-%d %H:%M}'); S=[]; H=[]
for f in (R/'content').rglob('*.md'):
    h=dict(l.split(': ',1) for l in f.read_text('utf-8').split('\n---',1)[0].splitlines() if ': ' in l)
    H.append(h)
    if h['date']>=f'{now-d.timedelta(days=4):%Y-%m-%d}': S.append((h['date'],h['cat'],h.get('district','').strip(),h['title'],str(f.relative_to(R)),'TOP' if h.get('top') else '',str(len(re.sub(r'[|#*-]+',' ',f.read_text('utf-8').split('\n---\n',1)[1]).split()))+' words',dl(h)))
for s in sorted(S,reverse=True): print(' | '.join(s))
D=[(P(h['date'])-P(h['broke'])).total_seconds()/3600 for h in H if h.get('broke') and P(h['date'])>now-d.timedelta(hours=24)]
if D: print(f'DELAY last 24 h: average {sum(D)/len(D):.1f} h, {sum(x<=3 for x in D)} of {len(D)} stories within 3 h (goal: two of three)')
print('LOG'); print('\n'.join(o[-12:]))
