#!/usr/bin/env python3
"""Pack everything waiting in out/ (post ops + their media) into one signed-by-hash pack and push.
The site's SY Sync plugin (Hostinger cron, every 5 minutes) applies it. Usage: release.py [--no-push]"""
import json, hashlib, zipfile, subprocess, sys, re, shutil
from pathlib import Path
from datetime import datetime, timedelta, timezone
R = Path(__file__).resolve().parent; K = R/'pkg'; OUT = R/'out'; K.mkdir(exist_ok=True)
push = '--no-push' not in sys.argv
g = lambda *a: subprocess.run(['git', *a], cwd=R, check=True)
if push: g('pull', '-q', '--rebase', '--autostash', 'origin', 'main')
ops = sorted(OUT.glob('*.json'))
if not ops: sys.exit('nothing in out/')
L = json.loads((K/'latest.json').read_text()) if (K/'latest.json').exists() else {'packs': []}
seq = (L['packs'][-1]['seq'] if L['packs'] else 0) + 1; name = f'p{seq:05d}.zip'
sha = lambda b: hashlib.sha256(b).hexdigest()
man = {'seq': seq, 'made': datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime('%Y-%m-%d %H:%M IST'), 'ops': [], 'files': {}}
blobs = {}
for f in ops:
    op = json.loads(f.read_text())
    assert op.get('op') == 'post' and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', op['slug']), f'bad op {f.name}'
    if 'content' in op:                                   # long content goes in its own file
        cn = f'content/{op["slug"]}.html'; blobs[cn] = op.pop('content').encode(); op['content_file'] = cn
        (R/'data/raw').mkdir(parents=True, exist_ok=True); (R/'data/raw'/f'{op["slug"]}.html').write_bytes(blobs[cn])
    for m in [op.get('image'), *op.get('media', [])]:
        if m: blobs[m] = (R/m).read_bytes()
    man['ops'].append(op)
for n, b in blobs.items(): man['files'][n] = sha(b)
with zipfile.ZipFile(K/name, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('manifest.json', json.dumps(man, ensure_ascii=False))
    for n, b in blobs.items(): z.writestr(n, b)
L['packs'].append({'seq': seq, 'file': name, 'sha256': sha((K/name).read_bytes()), 'posts': [o['slug']+':'+o.get('status', '') for o in man['ops']]})
for old in L['packs'][:-60]: (K/old['file']).unlink(missing_ok=True)   # the site only needs packs it has not applied yet
L['packs'] = L['packs'][-60:]
(K/'latest.json').write_text(json.dumps(L, ensure_ascii=False, indent=0))
done = R/'data/released'; done.mkdir(parents=True, exist_ok=True)
for f in ops: shutil.move(str(f), done/f'{seq:05d}-{f.name}')
for op in man['ops']:
    for m in [op.get('image'), *op.get('media', [])]:
        if m and (R/m).exists(): (R/m).unlink()   # media is inside the pack now
print('pack', seq, [o['slug']+' ('+o.get('status', '')+')' for o in man['ops']])
if push:
    g('add', '-A', '.'); g('commit', '-qm', f'Sabhi Yojana pack {seq}')
    for i in range(3):
        g('pull', '-q', '--rebase', 'origin', 'main')
        if subprocess.run(['git', 'push', '-q', 'origin', 'HEAD:main'], cwd=R).returncode == 0: print('pushed'); break
    else: sys.exit('push failed')
