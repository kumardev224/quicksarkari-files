"""Pick a library photo that was used least recently in a category.
Usage: python3 tools/photos/pick.py <category>   -> prints the photo path and records the use in used.json"""
import json,sys,os,time
D=os.path.dirname(os.path.abspath(__file__))
idx=json.load(open(f'{D}/index.json'))
uf=f'{D}/used.json'
used=json.load(open(uf)) if os.path.exists(uf) else {}
k=sys.argv[1]
if k not in idx: sys.exit('unknown category; have: '+', '.join(sorted(idx)))
best=min(idx[k],key=lambda f:used.get(f,0))
used[best]=time.time();json.dump(used,open(uf,'w'),indent=0)
print(f'{D}/{best}')
