"""QuickSarkari: WhatsApp QR on images, background channel links on PDFs."""
from PIL import Image
import numpy as np
QR='/home/claude/qr/qr.png'
WA='https://whatsapp.com/channel/0029VaxxbrREquiPoXTWM229'
TG='https://t.me/quick_sarkari'
def _qr(s): return Image.open(QR).convert('RGBA').resize((s,s),Image.LANCZOS)
def qr_featured(path,out=None,s=150,m=36):
    im=Image.open(path).convert('RGB');W,H=im.size
    im.paste(_qr(s),(W-m-s,H-m-s),_qr(s));im.save(out or path,'WEBP',quality=88);return (W-m-s,H-m-s,s)
def find_spot(im,mn=None,mx=None):
    g=np.asarray(im.convert('L'),dtype=np.float32);H,W=g.shape
    ink=g<215
    ys,xs=np.where(ink)
    x0,y0,x1,y1=(0,0,W,H) if len(xs)==0 else (xs.min(),ys.min(),xs.max(),ys.max())
    cw,ch=x1-x0,y1-y0;base=min(cw,ch)
    mn=mn or max(90,int(base*0.10));mx=mx or max(mn,int(base*0.20))
    # dilate ink a little so text edges count
    from PIL import ImageFilter
    dil=np.asarray(Image.fromarray((ink*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0
    ii=np.pad(dil.astype(np.int32).cumsum(0).cumsum(1),((1,0),(1,0)))
    def scan(s):
        best=None;st=max(3,s//12)
        for y in range(y0,max(y0+1,y1-s+1),st):
            for x in range(x0,max(x0+1,x1-s+1),st):
                c=(ii[y+s,x+s]-ii[y,x+s]-ii[y+s,x]+ii[y,x])/(s*s)
                if best is None or c<best[0]: best=(c,x,y)
        return best
    s=mx
    while s>=mn:
        b=scan(s)
        if b[0]<=0.002: return b[1],b[2],s,b[0]
        s=int(s*0.9)
    b=scan(mn);return b[1],b[2],mn,b[0]
QR_MIN=110  # QS Format 20 Dec 2026: QR must be large enough to scan (>=110 px and >=10% of the shorter side)
def qr_ok(im,x,y,s):
    from pyzbar.pyzbar import decode
    m=int(s*0.3);c=im.crop((max(0,x-m),max(0,y-m),min(im.width,x+s+m),min(im.height,y+s+m)))
    return any(b'whatsapp.com/channel' in d.data for d in decode(c))
def qr_place(path,x,y,s,out=None,fmt='WEBP',q=90):
    im=Image.open(path).convert('RGB');mn=max(QR_MIN,int(0.10*min(im.size)))
    if s<mn: raise ValueError(f'QR {s}px too small (min {mn}px) - pick a bigger empty spot')
    q_=_qr(s);im.paste(q_,(x,y),q_)
    if not qr_ok(im,x,y,s): raise ValueError('QR does not decode - move it to a clean light area')
    im.save(out or path,fmt,quality=q);return (x,y,s)
def qr_image(path,out=None,fmt='WEBP',q=90):
    im=Image.open(path).convert('RGB');x,y,s,inkf=find_spot(im)
    p=int(s*0.04);x+=p;y+=p;s-=2*p
    mn=max(QR_MIN,int(0.10*min(im.size)))
    if s<mn: raise ValueError(f'Auto spot gives only {s}px QR (min {mn}px) - place it by hand with qr_place over empty / unimportant area')
    q_=_qr(s);im.paste(q_,(x,y),q_)
    if not qr_ok(im,x,y,s): raise ValueError('QR does not decode at the auto spot - place by hand')
    im.save(out or path,fmt,quality=q);return (x,y,s,round(inkf,4))
SOCIAL=('t.me/','telegram.','whatsapp.','wa.me','chat.whatsapp','instagram.','youtube.','youtu.be','facebook.','fb.com','twitter.','x.com/','bit.ly','tinyurl')
def _foreign(l,pg):
    u=(l.get('uri') or '').lower()
    if not u: return False
    if 'quicksarkari' in u: return False
    r=l['from'];full=(r.width*r.height)>0.5*pg.rect.width*pg.rect.height
    return full or any(k in u for k in SOCIAL)
def clean_foreign(d):
    for pg in d:
        for l in list(pg.get_links()):
            if _foreign(l,pg): pg.delete_link(l)
def pdf_links(src,dst):
    import fitz
    d=fitz.open(src)
    clean_foreign(d)
    for i,u in ((0,WA),(1,TG)):
        if i>=len(d): break
        pg=d[i];old=[l for l in pg.get_links()]
        for l in old: pg.delete_link(l)
        old=[l for l in old if not _foreign(l,pg)]
        pg.insert_link({'kind':fitz.LINK_URI,'from':pg.rect,'uri':u})
        for l in old:
            l.pop('xref',None);l.pop('id',None)
            try: pg.insert_link(l)
            except Exception: pass
    d.save(dst,garbage=3,deflate=True);d.close()
