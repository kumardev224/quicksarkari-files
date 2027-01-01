import json,re
def num(x):
    if x is None: return None
    x=x.strip()
    if x in ('-','–','—','.0'): return 0
    m=re.match(r'^(\d{1,5})\b',x); return int(m.group(1)) if m else None
def key(h):
    k=re.sub(r'[^A-Za-z]','',h).upper()
    return {'CATNO':'cat','DEPARTMENTNAME':'dept','NAMEOFDEPARTMENT':'dept','POSTNAME':'post','NAMEOFPOST':'post','FPL':'pay','PAYSCALE':'pay','TOTAL':'total'}.get(k,k)
def analyze(fn):
    T=json.load(open(fn));hdrs={};vac=[];qraw=[];group=None
    for t in T:
        for r in t['rows']:
            rc=[x for x in r if x is not None]
            if rc and re.match(r'^group\s*[-–]?\s*(\d+)',rc[0].strip(),re.I) and len([x for x in rc if x])<=2:
                group=int(re.match(r'^group\s*[-–]?\s*(\d+)',rc[0].strip(),re.I).group(1)); continue
            s=' '.join(rc).lower()
            if 'total' in s and ('post' in s or 'department' in s) and ('gen' in s or 'dsc' in s):
                h=list(rc)
                if h and h[-1].upper().startswith('PWD'): h=h[:-1]+['VH','HH','OH','MD']
                hdrs[len(h)]=[key(x) for x in h]; continue
            if rc and not rc[0] and all(x in ('','VH','HH','OH','MD') for x in rc): continue
            if not r or not r[0]:
                txt=' '.join(x for x in rc if x)
                if txt: qraw.append((t['page'],None,txt))
                continue
            m=re.fullmatch(r'(\d{1,3})\.*\s*(\(\s*[A-Z]\s*\))?',r[0].strip())
            if not m: qraw.append((t['page'],'X','')); continue
            cat=m.group(1)+(m.group(2).replace(' ','') if m.group(2) else '')
            nn=sum(1 for x in rc if num(x) is not None)
            if nn>=8 and hdrs.get(len(rc)):
                d=dict(zip(hdrs[len(rc)],rc)); d['cat']=cat; d['group']=group; d['page']=t['page']; vac.append(d); qraw.append((t['page'],'X','')); continue
            txt=' '.join(x for x in rc[1:] if x)
            qraw.append((t['page'],cat,txt))
    # quals
    if not vac: return vac,{}
    p0=min(v['page'] for v in vac); p1=max(v['page'] for v in vac)+6
    cats={v['cat'] for v in vac}; qual={}; cur=None
    for pg,c,txt in qraw:
        if pg<p0 or pg>p1: cur=None; continue
        if c=='X': cur=None; continue
        if c is None:
            if cur: qual[cur].append(txt)
            continue
        if c in cats and c not in qual and len(txt)>8: qual[c]=[txt]; cur=c
        else: cur=None
    return vac,{k:' '.join(v) for k,v in qual.items()}
