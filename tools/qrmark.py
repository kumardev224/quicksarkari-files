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
    print('brand',brand_image(im))
    im.save(out or path,fmt,quality=q);return (x,y,s)
def qr_image(path,out=None,fmt='WEBP',q=90):
    im=Image.open(path).convert('RGB');x,y,s,inkf=find_spot(im)
    p=int(s*0.04);x+=p;y+=p;s-=2*p
    mn=max(QR_MIN,int(0.10*min(im.size)))
    if s<mn: raise ValueError(f'Auto spot gives only {s}px QR (min {mn}px) - place it by hand with qr_place over empty / unimportant area')
    q_=_qr(s);im.paste(q_,(x,y),q_)
    if not qr_ok(im,x,y,s): raise ValueError('QR does not decode at the auto spot - place by hand')
    print('brand',brand_image(im))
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
def pdf_links(src,dst,skip=(),brand=True):
    import fitz
    d=fitz.open(src)
    clean_foreign(d)
    if brand: print('brand',brand_pdf(d,skip))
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

# ---- QS Format 22 Dec 2026: write "QuickSarkari.Com" on every PDF page / image (not on offline-form pages) ----
BRAND='QuickSarkari.Com'
FORM_KEYS=('application form','application format','proforma','pro-forma','performa','format of application','affix','passport size photo','signature of the candidate','signature of candidate','आवेदन पत्र','आवेदन प्रपत्र','प्रपत्र','फोटो चिपकाएं','हस्ताक्षर','challan','undertaking','affidavit','certificate format','annexure-','appendix-')
import os
FONT_B=next((f for f in ['/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf'] if os.path.exists(f)),'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def _blank_rects(ink,w,h,n,step=None):
    """find up to n blank w*h rects in a boolean ink map, spread over the height."""
    H,W=ink.shape
    if w>=W or h>=H: return []
    ii=np.pad(ink.astype(np.int32).cumsum(0).cumsum(1),((1,0),(1,0)))
    st=step or max(2,h//3);found=[]
    zones=[(int(H*k/n),int(H*(k+1)/n)) for k in range(n)]
    for z0,z1 in zones:
        best=None
        for y in range(max(0,z0),min(H-h,z1),st):
            for x in range(0,W-w,max(2,w//8)):
                c=ii[y+h,x+w]-ii[y,x+w]-ii[y+h,x]+ii[y,x]
                if c==0:
                    # prefer spots near the right edge / centre of blank area
                    sc=abs((x+w/2)-W*0.5)
                    if best is None or sc<best[0]: best=(sc,x,y)
            if best: break
        if best: found.append((best[1],best[2]))
    return found
STRONG=('affix','paste','signature of the candidate','signature of candidate','signature of applicant','फोटो चिपकाएं','फोटो चस्पा','आवेदक के हस्ताक्षर','application form','proforma','pro-forma','performa','challan','undertaking','affidavit','declaration')
def is_form_page(pg):
    import re
    t=pg.get_text();tl=t.lower()
    blanks=len(re.findall(r'_{4,}|\.{6,}|…{2,}',t))
    top=tl[:300]
    if any(k in top for k in ('application form','proforma','pro-forma','performa','format of','annexure','appendix','आवेदन पत्र','प्रपत्र','affidavit','undertaking','challan')) and blanks>=3: return True
    return sum(k in tl for k in STRONG)>=1 and blanks>=8
def brand_pdf(d,skip=(),maxn=5):
    """QS Format 22 Dec 2026: QuickSarkari.Com once per page, at most 5 per PDF (long PDFs: 5 pages spread evenly). Form pages (and skip) left out."""
    import fitz
    ok=[i for i,pg in enumerate(d) if i not in skip and not is_form_page(pg)]
    if len(ok)>maxn: ok=sorted({ok[round(k*(len(ok)-1)/(maxn-1))] for k in range(maxn)})
    done=[]
    for i in ok:
        pg=d[i]
        sizes=[s['size'] for b in pg.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
        fs=float(np.median(sizes)) if sizes else 10.0;fs=max(8,min(14,fs))
        pix=pg.get_pixmap(dpi=72)
        a=np.frombuffer(pix.samples,np.uint8).reshape(pix.h,pix.w,pix.n)[:,:,:3].mean(2)
        from PIL import Image as _I,ImageFilter
        ink=np.asarray(_I.fromarray(((a<235)*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)))>0
        sx=pg.rect.width/pix.w;sy=pg.rect.height/pix.h
        tw=fitz.get_text_length(BRAND,'hebo',fs);w=int(tw/sx)+8;h=int(fs*1.6/sy)
        spots=_blank_rects(ink,w,h,1)
        for x,y in spots:
            pg.insert_text((x*sx+4,y*sy+fs*1.15),BRAND,fontname='hebo',fontsize=fs,color=(0.12,0.12,0.12))
        done.append((i,len(spots)))
    return done
def brand_image(im,n=None,color=None):
    """PIL image -> adds QuickSarkari.Com text in blank space; n stamps (default by height)."""
    from PIL import ImageDraw,ImageFont,ImageFilter
    W,H=im.size;g=np.asarray(im.convert('L'))
    rows=(g<140).sum(1)>max(2,W*0.004);runs=[];c=0
    for r in rows:
        if r: c+=1
        elif c: runs.append(c);c=0
    lh=float(np.median([x for x in runs if x>=6])) if any(x>=6 for x in runs) else W*0.02
    fs=max(14,min(48,int(lh*0.85)))
    f=ImageFont.truetype(FONT_B,fs);bb=f.getbbox(BRAND);tw,th=bb[2]-bb[0],bb[3]-bb[1]
    ink=np.asarray(Image.fromarray(((g<215)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0
    n=n or max(1,min(4,round(H/650)))
    spots=_blank_rects(ink,tw+16,th+14,n)
    if color is None:
        d=g<120;color=tuple(int(v) for v in np.asarray(im.convert('RGB'))[d].mean(0)) if d.any() else (30,30,30)
    dr=ImageDraw.Draw(im)
    for x,y in spots: dr.text((x+8-bb[0],y+7-bb[1]),BRAND,font=f,fill=color)
    return spots
