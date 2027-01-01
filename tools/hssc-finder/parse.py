import re,json,sys
def ints(s): return [int(x) for x in re.findall(r'(?<![\w.-])\d+(?![\w.])',s)]
def find18(nums):
    for i in range(len(nums)-17):
        w=nums[i:i+18]
        if sum(w[:17])==w[17] and w[17]>0: return i,w
    return None
def segs(line):
    return [(m.start(),m.group().strip()) for m in re.finditer(r'\S+(?: \S+)*',line)]
def parse(path,start=0,end=None):
    L=open(path).read().split('\n')[start:end]
    rows=[]
    i=0
    while i<len(L):
        l=L[i]
        m=re.match(r'\s{0,14}(\d{1,3})\.?\s+(\S.*)$',l)
        if m:
            nums=ints(m.group(2))
            r=find18(nums)
            if r:
                k,w=r
                # text part: before first of the 18 numbers
                # locate position of the 18-window start in line
                toks=list(re.finditer(r'(?<![\w.-])\d+(?![\w.])',l))
                # tokens after cat number
                toks=toks[1:]
                pos=toks[k].start() if k<len(toks) else len(l)
                textpart=l[:pos]
                sg=[s for s in segs(textpart)][1:]  # drop cat no
                cols=[[p,[t]] for p,t in sg]
                extra_after=l[toks[k+17].end():] if k+17<len(toks) else ''
                pwd=[extra_after.strip()]
                j=i+1
                while j<len(L):
                    n=L[j]
                    if re.match(r'\s{0,14}\d{1,3}\.?\s+\S',n) and find18(ints(n)): break
                    if re.search(r'Cat\.?\s|Essential|Group\s*-|Abbreviation|Page\s*\|',n): break
                    if n.strip()=='' : j+=1; continue
                    for p,t in segs(n):
                        if p>=pos-2: pwd.append(t); continue
                        if not cols: cols=[[p,[t]]]; continue
                        best=min(cols,key=lambda c:abs(c[0]-p))
                        best[1].append(t)
                    j+=1
                rows.append({'cat':int(m.group(1)),'cols':[' '.join(c[1]) for c in cols],'n':w,'pwd':' '.join(x for x in pwd if x)})
                i=j;continue
        i+=1
    return rows
def quals(path):
    s=open(path).read().split('\n');out={};cur=None;inq=False
    for l in s:
        if re.search(r'Essential Qualification for the post',l): inq=True;cur=None;continue
        if re.search(r'Group\s*-\s*\d|^\s*Cat\.\s+Department|Abbreviations|^\s*GROUP-\d',l): inq=False;cur=None;continue
        if not inq: continue
        m=re.match(r'\s{0,6}(\d{1,3})\s+(\S.*)',l)
        if m and int(m.group(1))<300 and not re.match(r'\s{0,6}\d{1,3}\s+(years|marks)',l):
            cur=int(m.group(1));out.setdefault(cur,[]).append(m.group(2).strip());continue
        if cur and l.strip() and not re.match(r'^\s*No\.?\s*$',l): out[cur].append(l.strip())
    return {k:re.sub(r'\s+',' ',' '.join(v)).strip() for k,v in out.items()}
if __name__=='__main__':
    r=parse(sys.argv[1]);print(len(r),sum(x['n'][17] for x in r))
    for x in r[:60]: print(x['cat'],x['cols'],x['n'][17],x['pwd'][:40])
