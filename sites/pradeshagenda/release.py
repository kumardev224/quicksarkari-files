#!/usr/bin/env python3
"""Build, pack only what changed, push. The host picks it up within 5 minutes. Usage: release.py [--no-push] [--full]"""
import json,hashlib,zipfile,subprocess,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
R=Path(__file__).parent; K=R/'pkg'
if '--no-push' not in sys.argv: subprocess.run(['git','pull','-q','--rebase','--autostash','origin','main'],cwd=R,check=True)   # another run may have released meanwhile
subprocess.run([sys.executable,'build.py'],cwd=R,check=True)
st=json.loads((K/'state.json').read_text()) if (K/'state.json').exists() else {'seq':0,'files':{}}; L=json.loads((K/'latest.json').read_text()) if (K/'latest.json').exists() else {'packs':[]}
new={str(f.relative_to(R/'dist')):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((R/'dist').rglob('*')) if f.is_file()}
full='--full' in sys.argv or len(L['packs'])>=60 or not L['packs']
ch=[n for n in new if full or st['files'].get(n)!=new[n]]; de=[n for n in st['files'] if n not in new]
if not ch and not de: sys.exit('nothing changed')
q=st['seq']+1; name=f'p{q:05d}.zip'
with zipfile.ZipFile(K/name,'w',zipfile.ZIP_DEFLATED) as z:
    for n in ch: z.write(R/'dist'/n,n)
cat=lambda f:next(l[4:].strip() for l in f.read_text('utf-8').splitlines() if l.startswith('cat:'))
md={f"/{cat(f)}/{f.stem}/":hashlib.sha256(f.read_bytes()).hexdigest() for f in (R/'content').rglob('*.md')}; om=st.get('posts',{})
urls=[u for u in md if om.get(u)!=md[u]]+[u for u in om if u not in md]   # new, updated or removed stories: sync.php tells the search engines
if urls: urls+=['/']+sorted({'/'+u.split('/')[1]+'/' for u in urls})
# Telegram channel: a new story, or an old one whose `updated:` time changed (small corrections without a new `updated` send nothing)
def fm(f): return dict(x.split(':',1) for x in f.read_text('utf-8').split('\n---\n',1)[0].splitlines() if ':' in x)
fms={f"/{m['cat'].strip()}/{f.stem}/":{k:v.strip() for k,v in m.items()} for f in (R/'content').rglob('*.md') for m in [fm(f)]}
upd={u:m.get('updated') or m['date'] for u,m in fms.items()}; ou=st.get('upd'); now=datetime.now(timezone(timedelta(hours=5,minutes=30))).replace(tzinfo=None)
fresh=lambda u:now-datetime.strptime(upd[u],'%Y-%m-%d %H:%M')<timedelta(hours=6)
alerts=[{'u':u,'k':'new' if u not in ou else 'upd','t':fms[u]['title'],'s':fms[u]['summary'],'i':'/media/'+fms[u]['image']} for u in sorted(upd,key=upd.get) if ou.get(u)!=upd[u] and fresh(u)] if ou is not None else []
e={'seq':q,'urls':urls,'alerts':alerts,'file':name,'sha256':hashlib.sha256((K/name).read_bytes()).hexdigest(),'del':de}
if full:
    e['full']=True
    for p in L['packs'][:-1]: (K/p['file']).unlink(missing_ok=True)   # older packs replaced by the full one
    L['packs']=[]
L['packs'].append(e); (K/'latest.json').write_text(json.dumps(L)); (K/'state.json').write_text(json.dumps({'seq':q,'files':new,'posts':md,'upd':upd}))
print('pack',q,len(ch),'changed',len(de),'deleted','telegram:',[a['k']+' '+a['u'] for a in alerts])
if '--no-push' not in sys.argv:
    g=lambda *a:subprocess.run(['git',*a],cwd=R,check=True)
    g('add','.'); g('commit','-qm',f'Pradesh Agenda release {q}'); 
    for i in range(3):
        g('pull','-q','--rebase','origin','main')
        if subprocess.run(['git','push','-q','origin','HEAD:main'],cwd=R).returncode==0: print('pushed'); break
    else: sys.exit('push failed')
