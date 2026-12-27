#!/usr/bin/env python3
"""newsroom.py -> time, recent stories, log. newsroom.py log "text" -> add a log line (last 60 kept)."""
import sys,re,datetime as d
from pathlib import Path
R=Path(__file__).parent; L=R/'newsroom.log'; now=d.datetime.now(d.timezone(d.timedelta(hours=5,minutes=30))).replace(tzinfo=None)
o=L.read_text('utf-8').splitlines() if L.exists() else []
if sys.argv[1:2]==['log']: L.write_text('\n'.join((o+[f'{now:%Y-%m-%d %H:%M} '+' '.join(sys.argv[2:])])[-60:])+'\n','utf-8'); sys.exit()
print('IST now',f'{now:%Y-%m-%d %H:%M}'); S=[]
for f in (R/'content').rglob('*.md'):
    h=dict(l.split(': ',1) for l in f.read_text('utf-8').split('\n---',1)[0].splitlines() if ': ' in l)
    if h['date']>=f'{now-d.timedelta(days=4):%Y-%m-%d}': S.append((h['date'],h['cat'],h.get('district','').strip(),h['title'],str(f.relative_to(R)),'TOP' if h.get('top') else '',str(len(re.sub(r'[|#*-]+',' ',f.read_text('utf-8').split('\n---\n',1)[1]).split()))+' words'))
for s in sorted(S,reverse=True): print(' | '.join(s))
print('LOG'); print('\n'.join(o[-12:]))
