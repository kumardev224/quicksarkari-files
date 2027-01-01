import re
def tquals(path):
    L=open(path).read().split('\n');out={};cur=None;inq=False;rng=None
    for i,l in enumerate(L):
        if re.search(r'Essential Qualification(s)? for (the )?post',l,re.I): inq=True;cur=None;continue
        if not inq: continue
        s=l.strip()
        if re.match(r'^(GROUP\s*[-–]?\s*\d+|Group\s*[-–]\s*\d+|Abbreviations?|Cat\.?\s+Department|Cat\.?\s+Name of|CHAPTER|Appendix)',s) or re.search(r'Department\s+Post Name|Name of\s+Name of',s):
            inq=False;cur=None;continue
        if re.match(r'^No\.?$',s) or re.match(r'^\d+\s*\|\s*Page',s) or re.fullmatch(r'\d{1,3}',s) and len(l)-len(l.lstrip())>40: continue
        m=re.match(r'^\s{0,6}(\d{1,3})\.?\s*(\([A-Z]\))?\s+(\S.*)$',l)
        if m and int(m.group(1))<400:
            cur=m.group(1)+(m.group(2) or '');out.setdefault(cur,[]).append(m.group(3).strip());continue
        m=re.match(r'^\s{0,6}(\d{1,3})\.?\s*$',l)
        if m: cur=m.group(1);out.setdefault(cur,[]);continue
        if cur and s:
            if re.match(r'^to\s',s) and cur: 
                mm=re.match(r'^to\s+(\S.*)$',s); out[cur].append('__TO__'); 
                if mm and mm.group(1) not in ('Or',): out[cur].append(mm.group(1))
                elif mm: out[cur].append(mm.group(1))
                continue
            if re.match(r'^\(?[A-Z]\)\s*$',s): 
                newc=cur.split('(')[0]+'('+s.strip('()')+')'
                out[newc]=out.pop(cur);cur=newc;continue
            out[cur].append(s)
    res={}
    for k,v in out.items():
        t=' '.join(v)
        # range "40 ... to 72"
        if '__TO__' in t:
            parts=t.split('__TO__')
            m=re.match(r'^\s*(\d{1,3})\s+(.*)$',parts[1].strip())
            body=(parts[0]+' '+(m.group(2) if m else parts[1])).strip()
            end=int(m.group(1)) if m else int(k.split('(')[0])
            for c in range(int(k.split('(')[0]),end+1): res[str(c)]=re.sub(r'\s+',' ',body)
            continue
        res[k]=re.sub(r'\s+',' ',t).strip()
    return res
