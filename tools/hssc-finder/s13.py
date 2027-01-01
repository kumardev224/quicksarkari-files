import re
def parse(path):
    L=open(path).read().split('\n');cats=[];dept=None;cur=None;blk=[];start=None
    for i,l in enumerate(L):
        s=l.strip()
        m=re.match(r'^Cat\.\s*No\.?\s*(\d+)\.?\s+(\d+)\s+Posts?\s+of\s+(.+?)\.?\s*$',s)
        if m:
            cur={'cat':m.group(1),'total':int(m.group(2)),'post':m.group(3).strip(),'dept':dept,'line':i};cats.append(cur);continue
        if cur and re.match(r'^ESP/OSP\s',s):
            n=[int(x) for x in re.findall(r'\d+',s)]
            cur['c']=dict(zip(['GEN','SC','BCA','BCB','EWS'],n[:5]));continue
        if re.match(r'^(Dakshin|Uttar|Forest|Prison|Sports|Director General|.*Department, Haryana)',s) and not s.startswith('Cat') and len(s)<80 and len(l)-len(l.lstrip())<12:
            dept=s
        if re.match(r'^3\.\s+RELAXATION',s): end=i;break
    # blocks: text between cats
    for k,c in enumerate(cats):
        e=cats[k+1]['line'] if k+1<len(cats) else end
        c['block']=[x for x in L[c['line']+1:e]]
    # assign pay/age/qual: cat with no Essential inherits from next with one
    info=[]
    for c in cats:
        b='\n'.join(c['block'])
        if 'Essential Qualification' in b:
            pay=re.search(r'Pay Scale\s*:?-?\s*(.+)',b); age=re.search(r'Age\s*:?\s*-?\s*(.+)',b)
            q=b.split('Essential Qualification',1)[1]
            q=re.split(r'\n\s*(Director General|Sports & Youth|Prison Department|Forest Department|Uttar Haryana|Note 1\.)',q)[0]
            q=re.sub(r'^[:\-\s]+','',q); q=re.sub(r'\n\s*\d{1,2}\s*\n',' ',q)
            info.append((c, pay.group(1).strip() if pay else '', age.group(1).strip() if age else '', re.sub(r'\s+',' ',q).strip()))
    res=[]
    for c in cats:
        for ic,pay,age,q in info:
            if int(ic['cat'])>=int(c['cat']): c['pay'],c['age'],c['qual']=pay,age,q; break
        res.append(c)
    return res
if __name__=='__main__':
    r=parse('/tmp/h26/0c320101.txt');print(len(r),sum(x['total'] for x in r))
    for x in r:
        assert sum(x['c'].values())==x['total'],x['cat']
        print(x['cat'],x['dept'],'|',x['post'],x['total'],x['c'],x['pay'][:30],'|',x['age'][:30],'|',x['qual'][:90])
