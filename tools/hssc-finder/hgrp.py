import re
def groups(path):
    L=open(path).read().split('\n');g=None;m={}
    for l in L:
        mm=re.match(r'^\s{15,}Group\s*[-–]?\s*(\d+)\s*$',l)
        if mm: g=int(mm.group(1)); continue
        if re.match(r'^\s*GROUP-0?\d',l.strip()) and len(l)-len(l.lstrip())>10: break
        if g is None: continue
        r=re.match(r'^\s{0,6}(\d{1,3})\.?\s+\S.*\bF[PL]{2}',l)
        if r: m.setdefault(r.group(1),g)
    return m
