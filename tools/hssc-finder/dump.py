import pdfplumber,json,sys,re
def cl(x): return re.sub(r'\s+',' ',(x or '').replace('\n',' ')).strip()
p=pdfplumber.open(sys.argv[1]);out=[]
for pi,pg in enumerate(p.pages):
    try: ts=pg.extract_tables()
    except Exception as e: ts=[]
    for t in ts: out.append({'page':pi+1,'rows':[[cl(x) if x is not None else None for x in r] for r in t]})
json.dump(out,open(sys.argv[2],'w'))
print('done',sys.argv[2],len(out))
