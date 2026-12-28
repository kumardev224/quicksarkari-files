#!/usr/bin/env python3
"""Build, pack only what changed, push. The host picks it up within 5 minutes. Usage: release.py [--no-push] [--full]"""
import json,hashlib,zipfile,subprocess,sys
from pathlib import Path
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
e={'seq':q,'urls':urls,'file':name,'sha256':hashlib.sha256((K/name).read_bytes()).hexdigest(),'del':de}
if full:
    e['full']=True
    for p in L['packs'][:-1]: (K/p['file']).unlink(missing_ok=True)   # older packs replaced by the full one
    L['packs']=[]
L['packs'].append(e); (K/'latest.json').write_text(json.dumps(L)); (K/'state.json').write_text(json.dumps({'seq':q,'files':new,'posts':md}))
print('pack',q,len(ch),'changed',len(de),'deleted')
if '--no-push' not in sys.argv:
    g=lambda *a:subprocess.run(['git',*a],cwd=R,check=True)
    g('add','.'); g('commit','-qm',f'Pradesh Agenda release {q}'); 
    for i in range(3):
        g('pull','-q','--rebase','origin','main')
        if subprocess.run(['git','push','-q','origin','HEAD:main'],cwd=R).returncode==0: print('pushed'); break
    else: sys.exit('push failed')
