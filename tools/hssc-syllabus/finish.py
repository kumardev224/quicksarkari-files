import json,re
s=json.load(open('syl.json'));F=json.load(open('/home/claude/hssctool/data.json'))
Q={(p['a'],p['c']):p['q'] for p in F['posts']}
for g in s['groups']:
    ph=[c[1] for c in g['posts'] if re.search(r'Physical Standard|Walking Test|Height\s+\d|Chest',Q.get((g['a'],c[0]),''),re.I)]
    if ph and g['pk'] not in ('a09','pc','s13p'): g['phys']=ph
json.dump(s,open('syl.json','w'),ensure_ascii=False,separators=(',',':'))
t=open('tpl.html').read()
open('index.html','w').write(t.replace('/*DATA*/null',open('syl.json').read()))
