import re,sys
sys.path.insert(0,'/home/claude/hsyl')
from kruti import conv
KW=['kk','ks','kj','dk','/k','fd','½','¼','kh','gS','esa','ds ','dh ','vkSj','fy,',';k','k]','kCn','vk']
def is_kruti(p):
    w=p.split()
    if not w: return False
    hits=sum(1 for x in w if any(k in x for k in KW) or re.search(r"[\]¼½]",x))
    # english words ratio
    eng=sum(1 for x in w if re.fullmatch(r"[A-Za-z][a-z]+[,.;:]?",x) and not any(k in x for k in KW))
    return hits/len(w)>0.35 and eng/len(w)<0.5
def kline(l):
    t=re.sub(r'[^A-Za-z]','',l)
    if re.search(r'\b(the|of|and|with|for|in|to|from|is|are|on|by)\b',l) and len(re.findall(r'\b(the|of|and|with|for|in|to|from|is|are|on|by)\b',l))>=2: return False
    if len(t)<3: return bool(re.search(r'[\]¼½]',l))
    k=l.count('k')
    return (k>=2 and k/len(t)>0.08) or bool(re.search(r'[\]¼½]',l)) or (k>=1 and len(t)<14 and bool(re.search(r"[;'=/’‘]",l)))
_F={};_N={}
from wordfreq import zipf_frequency as _z
def tokk(w,ctx=False):
    t=re.sub(r'[^A-Za-z]','',w)
    if re.search(r'[`=\]¼½{]',w): return True
    if len(t)<2: return False
    if t.isupper() or re.fullmatch(r'[A-Z][a-z]+',t) and 'k' not in t: return False
    return _z(t.lower(),'en')<1.0 and (ctx or bool(re.search(r"k|[;/'’‘\"”.]|[a-z][A-Z]",w)))
def mixed(l,ctx):
    toks=re.split(r'(\s+)',l); idx=[i for i,x in enumerate(toks) if x.strip()]
    fl={i:tokk(toks[i],ctx) for i in idx}
    n=sum(fl.values())
    if not (n>=1 and (ctx or (n>=3 and n/len(idx)>0.5))): return l
    # extend to short neighbours
    for k,i in enumerate(idx):
        if not fl[i] and len(re.sub(r'[^A-Za-z]','',toks[i]))<=3 and re.search('[A-Za-z]',toks[i]):
            if (k>0 and fl[idx[k-1]]) or (k+1<len(idx) and fl[idx[k+1]]): fl[i]='s'
    for i in idx:
        if fl[i]: toks[i]=fix(toks[i],True)
    return ''.join(toks)
def fixl(l):
    if _F.get(l,kline(l)): return fix(l,True)
    if _N.get(l): return mixed(l,True)
    return mixed(l,False)
def fix(p,force=False):
    p=re.sub(r'[\u0600-\u06ff\ufb50-\ufdff\ufe70-\ufeff\u200f\u202a-\u202e]+','',p)
    if force:
        p=re.sub(r'[”“](?=[’‘\s]|$)',' ',p)
        p=p.replace('”','"').replace('“','"')
        p=conv(p).replace('़ज्ञ','ज्ञ').replace('ुु','ु')
    return re.sub(r'\s+',' ',re.sub(r'[\ue000-\uf8ff]','',p)).strip()
JUNK=re.compile(r'^\s*(Join Telegram Channel.*|Page\s*\|\s*\d+|\d{1,3}\s*\|\s*Page|\d{1,3})\s*$')
def smooth(lines):
    f=[kline(l) if l.strip() else None for l in lines]
    idx=[i for i,l in enumerate(lines) if l.strip()]
    for n,i in enumerate(idx):
        if f[i]: continue
        p=f[idx[n-1]] if n>0 else False; q=f[idx[n+1]] if n+1<len(idx) else False
        l=lines[i]
        stop=len(re.findall(r'\b(the|of|and|with|for|in|to|from|is|are|on|by|Part|Section)\b',l))
        if (p and q) or ((p or q) and re.search(r'[`=\[{}]|\b[a-zA-Z]{1,4}[k;/]\b',l)):
            if stop<2 and not re.search(r'[A-Z][a-z]{4,}\s+[A-Z][a-z]{3,}',l): f[i]=True
    return f
def paras(lines):
    FL=smooth(lines);LN=_F;LN.clear();_N.clear()
    nz=[i for i,l in enumerate(lines) if l.strip()]
    for n,i in enumerate(nz):
        if not FL[i] and ((n>0 and FL[nz[n-1]]) or (n+1<len(nz) and FL[nz[n+1]])): _N[lines[i]]=True
    out=[];cur=[]
    for li,l in enumerate(lines):
        LN[l]=FL[li]
        if JUNK.match(l) and (len(l)-len(l.lstrip())>30 or l.strip().isdigit() or 'Telegram' in l or 'Page' in l):
            continue
        if re.match(r'^\s*[-_=]{10,}\s*$',l): 
            if cur: out.append(cur);cur=[]
            continue
        if not l.strip():
            if cur: out.append(cur);cur=[]
            continue
        st=l.strip()
        if re.search(r'Weightage\s*[-–:]?\s*\d+\s*%',st):
            if re.fullmatch(r'\(?\s*Weightage\s*[-–:]?\s*\d+\s*%\s*\)?',st) and cur and len(cur)<=2:
                cur.append(fixl(l.rstrip())); out.append(['##']+cur); cur=[]; continue
            if cur: out.append(cur)
            out.append(['##',fixl(l.rstrip())]); cur=[]; continue
        if cur and (re.match(r'^[A-Z]\)\s+\S',st) or re.match(r'^[A-Z]\.\s+[A-Z]',st) or (st.isupper() and len(st)<70 and len(st.split())<=8)):
            out.append(cur);cur=[]
        cur.append(fixl(l.rstrip()))
    if cur: out.append(cur)
    res=[]
    for p in out:
        if p[0]=='##':
            res.append(('h',fix(' '.join(x.strip() for x in p[1:])))); continue
        first=p[0].strip()
        # heading line?
        if len(p)>1 and len(first)<75 and not re.search(r'[.;,]$',first) and (re.match(r'^([A-Z]\.|[A-Z]\)|[IVX]+\.|\(\w\))\s',first) or first.isupper() or first.endswith(':') or len(first.split())<=7):
            res.append(('h',fix(first)));res.append(('p',fix(' '.join(x.strip() for x in p[1:]))))
        elif len(p)==1 and len(first)<75 and not re.search(r'[.;]$',first) and (first.isupper() or re.match(r'^([A-Z]\.|\d+\.)\s',first) or first.endswith(':')):
            res.append(('h',fix(first)))
        else:
            res.append(('p',fix(' '.join(x.strip() for x in p))))
    # merge heading followed by heading? keep
    return [r for r in res if r[1]]
def groups(path,start=0):
    L=open(path).read().split('\n')
    hdr=re.compile(r'^\s{8,}GROUP\s*[-–]?\s*0?(\d+)\b(.*)$',re.I)
    first=next((i for i,l in enumerate(L) if i>=start and re.match(r'^\s*1\)\s*General awareness',l)),None)
    if first is None: return []
    st=max(0,first-8)
    idx=[i for i,l in enumerate(L) if i>=st and hdr.match(l)]
    res=[]
    for n,i in enumerate(idx):
        end=idx[n+1] if n+1<len(idx) else len(L)
        for j in range(i+1,end):
            if 'Important Note: The Weightage' in L[j] or re.match(r'^\s*(APPENDIX|Appendix\s*[-–]|CET EXAMINATION|\d+\.\s+CET EXAMINATION)',L[j].strip()): end=j;break
        m=hdr.match(L[i]); g=int(m.group(1)); extra=m.group(2).strip()
        body=L[i+1:end]
        # level / title lines before "1)"
        k=0;pre=[]
        while k<len(body) and not re.match(r'^\s*1\)',body[k]):
            if body[k].strip(): pre.append(body[k].strip())
            k+=1
            if k>6: k=0;pre=[];break
        # parts until dashed line
        parts=[];j=k;cur=''
        while j<len(body) and not re.match(r'^\s*[-_]{10,}',body[j]):
            s=body[j].strip()
            if re.match(r'^[1-9]\)',s):
                if cur: parts.append(cur)
                cur=s
            elif s: cur+=' '+s
            j+=1
            if cur.startswith('3)') and 'eightag' in cur: break
            if j-k>25: break
        if cur: parts.append(cur)
        if j<len(body) and re.match(r'^\s*[-_]{10,}',body[j]): j+=1
        P=[]
        for p in parts:
            w=re.search(r'\(?\s*Weightag[e]?\s*(\d+)\s*%\s*\)?',p)
            t=re.sub(r'\(?\s*Weightag[e]?\s*\d+\s*%\s*\)?','',p); t=re.sub(r'^[1-9]\)\s*','',t).strip(' -–:')
            P.append([re.sub(r'\s+',' ',t),int(w.group(1)) if w else None])
        secs=paras(body[j:])
        cats=None
        mm=re.search(r'Cat(?:egory|\.)?\s*No\.?\s*(\d+)\s*(?:to|-|&)\s*(\d+)',extra+' '+' '.join(pre))
        mm1=re.search(r'Cat(?:egory|\.)?\s*No\.?\s*(\d+)\)',extra)
        if mm: cats=(int(mm.group(1)),int(mm.group(2)))
        elif mm1: cats=(int(mm1.group(1)),int(mm1.group(1)))
        res.append(dict(g=g,extra=extra,pre=pre,parts=P,secs=secs,cats=cats,line=i))
    return res
if __name__=='__main__':
    for x in groups(sys.argv[1]):
        print(x['g'],x['extra'][:40],x['pre'][:2],x['cats'],[(p[0][:30],p[1]) for p in x['parts']],len(x['secs']))
