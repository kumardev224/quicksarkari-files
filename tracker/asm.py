import json,glob,re,base64,os,sys
pre,n,total,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
parts={}
for f in sorted(glob.glob('/tmp/claude-tool-results/*/*.txt'),key=os.path.getmtime):
  try: d=json.load(open(f))
  except: continue
  t=''.join(x.get('text','') for x in d if isinstance(x,dict))
  m=re.match(r'"'+pre+r'_(\d+):',t)
  if m: parts[int(m.group(1))]=t[m.end():t.index('"',m.end())]
b=''.join(parts[i] for i in range(n))[:total]
open(out,'wb').write(base64.b64decode(b));print(len(b))
