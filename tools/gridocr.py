"""Cell-by-cell OCR of a ruled table in a scanned PDF. usage: python3 gridocr.py in.pdf out.json [dpi] ; output = list of rows per page (list of cell texts)"""
import sys,json,subprocess,tempfile,os
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
os.environ['OMP_THREAD_LIMIT']='1'
def cells(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);b=cv2.threshold(g,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
    h,w=b.shape
    H=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,w//30),np.uint8));V=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((h//60,1),np.uint8))
    H=cv2.dilate(H,np.ones((3,15),np.uint8));V=cv2.dilate(V,np.ones((15,3),np.uint8))
    n,_,st,_=cv2.connectedComponentsWithStats(255-cv2.bitwise_or(H,V))
    out=[s[:4] for s in st[1:] if 0.0004*h*w<s[4]<0.05*h*w and s[2]>w*0.03 and s[3]>h*0.012]
    out.sort(key=lambda s:(s[1]+s[3]/2));rows=[]
    for s in out:
        c=s[1]+s[3]/2
        if rows and abs(rows[-1][0]-c)<h*0.008: rows[-1][1].append(s)
        else: rows.append([c,[s]])
    return [sorted(r[1],key=lambda s:s[0]) for r in rows]
def ocr(im):
    im=cv2.copyMakeBorder(im,20,20,20,20,cv2.BORDER_CONSTANT,value=(255,255,255))
    f=tempfile.mktemp('.png');cv2.imwrite(f,im)
    t=subprocess.run(['tesseract',f,'-','--psm','6'],capture_output=True,text=True).stdout;os.remove(f)
    return ' '.join(t.split())
if __name__=='__main__':
    dpi=sys.argv[3] if len(sys.argv)>3 else '200'
    d=tempfile.mkdtemp();subprocess.run(['pdftoppm','-r',dpi,'-png',sys.argv[1],d+'/p'])
    res=[]
    with ThreadPoolExecutor(8) as ex:
        for f in sorted(os.listdir(d)):
            img=cv2.imread(d+'/'+f);R=cells(img)
            fl=[(i,s) for i,r in enumerate(R) for s in r]
            T=list(ex.map(lambda a:ocr(img[a[1][1]+3:a[1][1]+a[1][3]-3,a[1][0]+3:a[1][0]+a[1][2]-3]),fl))
            pg=[[] for _ in R]
            for (i,s),t in zip(fl,T):pg[i].append(t)
            res.append(pg)
    json.dump(res,open(sys.argv[2],'w'),ensure_ascii=False)
