import sys,re,os,subprocess,tempfile,cv2,json,difflib,collections
sys.path.insert(0,'/home/claude');from lineocr import prep
from concurrent.futures import ThreadPoolExecutor
TR=['COPA','Electrician','Fitter','Carpenter','Draughtsman (Civil)','Electronic Mechanic','Machinist','Mechanic (RAC)','Sheet Metal Worker','Stenographer (English)','Stenographer (Hindi)','Mechanic Diesel','Turner','Welder','Wireman','Painter','Plumber','Laboratory Assistant (Chemical)']
def tsv(f):
    g,_=prep(f);o=f+'.c.png';cv2.imwrite(o,g)
    t=subprocess.run(['tesseract',o,'-','--psm','6','tsv'],capture_output=True,text=True).stdout
    W=[]
    for l in t.split('\n')[1:]:
        p=l.split('\t')
        if len(p)>11 and p[0]=='5' and p[11].strip(): W.append((int(p[6]),int(p[7]),int(p[8]),int(p[9]),float(p[10]),p[11].strip()))
    return W,g.shape[1]
IDR=re.compile(r'A[PF][O0QD][0-9OSBQIl]{8,10}$')
def nid(s):
    s=s.upper().strip('_—-.|,:;');s=re.sub(r'^.*?(?=A[PF][O0QD])','',s)
    if not IDR.match(s): return None
    b=s[2:].replace('O','0').replace('Q','0').replace('D','0').replace('S','5').replace('B','8').replace('I','1').replace('L','1')
    return 'AP'+b if re.match(r'0[56]',b) else None
D=re.compile(r'((?:19|20)\d\d)-(\d\d)-(\d\d)')
def page(W,w,mode):
    ids=[(x,y+h/2,x+ww,nid(t)) for x,y,ww,h,c,t in W if nid(t)]
    if len(ids)<2: return []
    dob=[(x,y+h/2,x+ww,D.search(t).groups()) for x,y,ww,h,c,t in W if D.search(t)]
    gen=[(x,y+h/2,x+ww,re.search(r'(fe)?male',t.lower()).group()) for x,y,ww,h,c,t in W if re.search(r'(fe)?male',t.lower())]
    if not dob or not gen: return []
    med=lambda a:sorted(a)[len(a)//2]
    dx0,dx1=med([d[0] for d in dob]),med([d[2] for d in dob]);gx0=med([g[0] for g in gen]);gx1=med([g[2] for g in gen])
    ix0,ix1=med([i[0] for i in ids]),med([i[2] for i in ids])
    ids.sort(key=lambda i:i[1]);ys=[i[1] for i in ids];gap=med([b-a for a,b in zip(ys,ys[1:])])
    out=[]
    def near(L,y): 
        L=[l for l in L if abs(l[1]-y)<gap*.35];return min(L,key=lambda l:abs(l[1]-y)) if L else None
    def col(a,b,y):
        S=[(yy//14,x,t) for x,yy,ww,h,c,t in [(x,yy+h/2,ww,h,c,t) for x,yy,ww,h,c,t in W] if a<=x+ww/2<b and abs(yy-y)<gap*.48 and c>20]
        lines=[]
        for q in sorted([(yy,x,t) for x,yy,ww,h,c,t in [(x,yy+h/2,ww,h,c,t) for x,yy,ww,h,c,t in W] if a<=x+ww/2<b and abs(yy-y)<gap*.48 and c>20]):
            if lines and abs(lines[-1][0]-q[0])<14: lines[-1][1].append(q[1:])
            else: lines.append([q[0],[q[1:]]])
        return ' '.join(t for l in lines for _,t in sorted(l[1]))
    cl=lambda s:re.sub(r'\s+',' ',re.sub(r"[^A-Za-z ]+",' ',re.sub(r'(?<=[a-z]{2})(?=[A-Z])',' ',s))).strip(' .').title()
    for x,y,x2,i in ids:
        d=near(dob,y);g=near(gen,y)
        fa=cl(col(dx1+4,gx0-4,y))
        if mode==1:
            nm=cl(col(ix1+4,dx0-4,y));tr=col(0,ix0-60,y);ct=col(ix0-330,ix0-4,y)
        else:
            mid=col(ix1+4,dx0-4,y);tr=ct=mid;nm=mid
        c=re.search(r'\b(OBC|UR|SC|ST|EWS)\b',ct.upper().replace('08C','OBC'))
        rd=near([(a,b+h/2,0,t) for a,b,ww,h,cc,t in W if a>gx0 and re.search(r'\d\d-\d\d-(20)?26',t)],y)
        out.append(dict(id=i,name=nm,dob='.'.join(reversed(d[3])) if d else '',father=fa,cat=c.group() if c else '',tr=tr,rd=re.search(r'\d\d-\d\d-(20)?26',rd[3]).group() if rd else ''))
    return out
def run(pdf,mode,f=None,l=None):
    d=tempfile.mkdtemp();a=['pdftoppm','-r','200','-gray','-png']
    if f:a+=['-f',str(f),'-l',str(l)]
    subprocess.run(a+[pdf,d+'/p']);fs=sorted(d+'/'+x for x in os.listdir(d))
    with ThreadPoolExecutor(8) as ex:R=list(ex.map(tsv,fs))
    return [page(W,w,mode) for W,w in R]
if __name__=='__main__':
    P='/home/claude/pdf/';m=int(sys.argv[2])
    json.dump(run(P+sys.argv[1],m),open(P+sys.argv[3],'w'))
