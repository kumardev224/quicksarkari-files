import sys,cv2,numpy as np,subprocess,os,tempfile,re,json
from concurrent.futures import ThreadPoolExecutor
os.environ['OMP_THREAD_LIMIT']='1'
def prep(f):
    g=cv2.imread(f,0)
    b=cv2.threshold(cv2.GaussianBlur(g,(3,3),0),0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)[1]
    L=cv2.HoughLinesP(b,1,np.pi/1800,400,minLineLength=g.shape[1]//3,maxLineGap=20)
    a=[np.degrees(np.arctan2(y2-y1,x2-x1)) for x1,y1,x2,y2 in (L.reshape(-1,4) if L is not None else [])]
    a=[x for x in a if abs(x)<5];ang=float(np.median(a)) if a else 0
    h,w=g.shape;M=cv2.getRotationMatrix2D((w/2,h/2),ang,1);g=cv2.warpAffine(g,M,(w,h),borderValue=255)
    b=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,41,15)
    H=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((1,90),np.uint8));V=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((70,1),np.uint8))
    m=cv2.dilate(H|V,np.ones((5,5),np.uint8));g[m>0]=255
    return g,ang
def one(f):
    g,a=prep(f);o=f+'.c.png';cv2.imwrite(o,g)
    return subprocess.run(['tesseract',o,'-','--psm','6','-c','preserve_interword_spaces=1'],capture_output=True,text=True).stdout
if __name__=='__main__':
    d=tempfile.mkdtemp();a=['pdftoppm','-r','200','-gray','-png']
    if len(sys.argv)>3:a+=['-f',sys.argv[3],'-l',sys.argv[4]]
    subprocess.run(a+[sys.argv[1],d+'/p']);fs=sorted(d+'/'+x for x in os.listdir(d))
    with ThreadPoolExecutor(8) as ex:r=list(ex.map(one,fs))
    open(sys.argv[2],'w').write('\f'.join(r))
