import json,glob,os,re,base64,sys
pre=sys.argv[1]
for f in sorted(glob.glob('/tmp/claude-tool-results/*/*.txt'),key=os.path.getmtime):
  try: d=json.load(open(f))
  except: continue
  t=''.join(x.get('text','') for x in d if isinstance(x,dict))
  m=re.match(r'"'+pre+r'_(\d+):',t)
  if not m: continue
  e=t.find('"',m.end()); b=t[m.end():e if e>0 else len(t)].rstrip('x')
  b=re.sub(r'[^A-Za-z0-9+/]','',b); b=b[:len(b)//4*4]
  open('/tmp/w/%s_%s.jpg'%(pre,m.group(1)),'wb').write(base64.b64decode(b))
  print(m.group(1),len(b),e>0)
